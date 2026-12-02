// 独立复核 2026-12：pcm-stream-player.ts（服务端 TTS 渐进播放的 Web Audio 设备）
// 行为测试。只锚定可实证的行为——stub window.AudioContext（可控时钟、记录每个
// source 的 start(when)/stop）与 ReadableStream（手动推块/结束/出错），实证：
// - 抖动缓冲：攒够 2 s 才起播，流先结束则立即起播；
// - 采样精确排期：各块 start(when) 首尾相接，走 currentTime + 固定提前量；迟到块排「现在」；
// - 完整性：结束标记不被当作音频排期；流没有以标记收尾 = 截断（出声前可回落 / 出声后如实失败）；
// - 真实完成语义：末尾标记的 onended 才 resolve；
// - 自动播放策略：resume 挂起时有界等待，超时按「未能开始」回落（不永久卡在准备中）；
// - stop()：停掉全部 source、中断读取、关 AudioContext，done 永不结算；
// - PCM16 → Float32 转换与奇数字节跨块拼接。
import { afterEach, describe, expect, it, vi } from "vitest";

import {
  DEFAULT_PRIME_SECONDS,
  DEFAULT_RESUME_TIMEOUT_SECONDS,
  DEFAULT_START_LEAD_SECONDS,
  pcm16ToAudioBuffer,
  playPcmStream,
  StreamNotStartedError,
} from "./pcm-stream-player";

const RATE = 24000; // 生产 bridge 的采样率
const NOW = 100;
const END = new TextEncoder().encode("AIOS_TTS_END"); // 与 API 的 TTS_STREAM_END_MARKER 一致

type StubBuffer = {
  length: number;
  sampleRate: number;
  duration: number;
  data: Float32Array;
  getChannelData: () => Float32Array;
};

type StubSource = {
  buffer: StubBuffer | null;
  onended: (() => void) | null;
  startedAt: number | null;
  connect: (destination: object) => void;
  start: (when?: number) => void;
  stop: () => void;
  disconnect: () => void;
};

type StubContext = {
  currentTime: number;
  state: "suspended" | "running";
  destination: object;
  sources: StubSource[];
  buffers: StubBuffer[];
  resume: ReturnType<typeof vi.fn>;
  close: ReturnType<typeof vi.fn>;
  createBuffer: (channels: number, length: number, sampleRate: number) => StubBuffer;
  createBufferSource: () => StubSource;
};

function stubWebAudio(
  options: { state?: "suspended" | "running"; resumeTo?: "suspended" | "running"; resumePending?: boolean } = {},
): StubContext[] {
  const contexts: StubContext[] = [];
  class FakeContext {
    currentTime = NOW;
    state: "suspended" | "running" = options.state ?? "running";
    destination: object = {};
    sources: StubSource[] = [];
    buffers: StubBuffer[] = [];
    // resumePending：模拟自动播放策略——resume 的 promise 挂起到用户手势为止
    resume = vi.fn((): Promise<void> => {
      if (options.resumePending) return new Promise<void>(() => undefined);
      return (async () => {
        if (options.resumeTo) this.state = options.resumeTo;
      })();
    });
    close = vi.fn(async () => undefined);
    createBuffer(channels: number, length: number, sampleRate: number): StubBuffer {
      expect(channels).toBe(1);
      const data = new Float32Array(length);
      const buffer: StubBuffer = { length, sampleRate, duration: length / sampleRate, data, getChannelData: () => data };
      this.buffers.push(buffer);
      return buffer;
    }
    createBufferSource(): StubSource {
      const context = this as unknown as StubContext;
      const source: StubSource = {
        buffer: null,
        onended: null,
        startedAt: null,
        connect() {},
        start(when?: number) {
          source.startedAt = when ?? context.currentTime;
        },
        stop() {},
        disconnect() {},
      };
      context.sources.push(source);
      return source;
    }
  }
  // 构造函数桩：每次 new 都登记到 contexts 供断言（vi.fn 不可 new，须用普通函数）
  function AudioContextCtor(): StubContext {
    const instance = new FakeContext() as unknown as StubContext;
    contexts.push(instance);
    return instance;
  }
  const current = (globalThis as unknown as { window?: Record<string, unknown> }).window ?? {};
  vi.stubGlobal("window", { ...current, AudioContext: AudioContextCtor });
  return contexts;
}

function secondsOfAudio(seconds: number, fill = 0): Uint8Array {
  return new Uint8Array(Math.round(seconds * RATE) * 2).fill(fill);
}

function concat(...parts: Uint8Array[]): Uint8Array {
  const merged = new Uint8Array(parts.reduce((sum, part) => sum + part.byteLength, 0));
  let offset = 0;
  for (const part of parts) {
    merged.set(part, offset);
    offset += part.byteLength;
  }
  return merged;
}

type ControlledStream = {
  response: Response;
  push: (bytes: Uint8Array) => void;
  /** 不带结束标记就结束 = 截断（服务端流开始后失败 / 代理把中断转成干净结束） */
  close: () => void;
  /** 正常收尾：推入结束标记后结束 */
  end: () => void;
  fail: (error: Error) => void;
  cancelled: ReturnType<typeof vi.fn>;
};

function controlledStream(): ControlledStream {
  let controller: ReadableStreamDefaultController<Uint8Array> | null = null;
  const cancelled = vi.fn();
  const body = new ReadableStream<Uint8Array>({
    start(streamController) {
      controller = streamController;
    },
    cancel: cancelled,
  });
  return {
    response: new Response(body, { status: 200 }),
    push: (bytes) => controller?.enqueue(bytes),
    close: () => controller?.close(),
    end: () => {
      controller?.enqueue(END);
      controller?.close();
    },
    fail: (error) => controller?.error(error),
    cancelled,
  };
}

const play = (stream: ControlledStream, startLeadSeconds?: number) =>
  playPcmStream(stream.response, RATE, { endMarker: END, startLeadSeconds });

const settle = () => new Promise<void>((resolve) => setTimeout(resolve, 0));

function settledState(promise: Promise<void>): Promise<"pending" | "resolved" | "rejected"> {
  return Promise.race([
    promise.then(
      () => "resolved" as const,
      () => "rejected" as const,
    ),
    settle().then(() => "pending" as const),
  ]);
}

afterEach(() => {
  vi.unstubAllGlobals();
});

// --- PCM16 → AudioBuffer ---

describe("pcm16ToAudioBuffer", () => {
  it("PCM16 → Float32（/32768）：−32768 → −1、32767 → 0.99997、0 → 0；单声道、采样率原样", () => {
    const contexts = stubWebAudio();
    const context = new ((window as unknown as { AudioContext: new () => StubContext }).AudioContext)();
    expect(contexts).toHaveLength(1);
    const bytes = new Uint8Array([0x00, 0x80, 0xff, 0x7f, 0x00, 0x00]);
    const buffer = pcm16ToAudioBuffer(context as unknown as AudioContext, bytes, RATE);
    expect(buffer.sampleRate).toBe(RATE);
    expect(buffer.length).toBe(3);
    expect(Array.from(buffer.getChannelData(0))).toEqual([-1, 32767 / 32768, 0]);
  });

  it("奇数 byteOffset 的视图也能转换（Int16Array 要求偶数偏移）", () => {
    stubWebAudio();
    const context = new ((window as unknown as { AudioContext: new () => StubContext }).AudioContext)();
    const backing = new Uint8Array([0xaa, 0x01, 0x02, 0x03, 0x04]);
    const view = backing.subarray(1); // byteOffset = 1
    const buffer = pcm16ToAudioBuffer(context as unknown as AudioContext, view, RATE);
    expect(Array.from(buffer.getChannelData(0))).toEqual([0x0201 / 32768, 0x0403 / 32768]);
  });
});

// --- 抖动缓冲与排期 ---

describe("playPcmStream：抖动缓冲与采样精确排期", () => {
  it("攒够 2 s 才起播：首块 1 s 不排期；第二块到达后两块首尾相接（currentTime + 提前量起）", async () => {
    const contexts = stubWebAudio();
    const stream = controlledStream();
    const player = play(stream);
    stream.push(secondsOfAudio(1));
    await settle();
    expect(contexts[0].sources).toHaveLength(0); // 未达阈值：一个 source 都没建
    stream.push(secondsOfAudio(1));
    await settle();
    const startedAt = contexts[0].sources.map((source) => source.startedAt);
    // 每次读的末 12 字节先暂存（可能是结束标记），所以首块比 1 s 少 6 个样本
    expect(startedAt[0]).toBe(NOW + DEFAULT_PRIME_SECONDS);
    expect(startedAt[1]).toBeCloseTo(NOW + DEFAULT_PRIME_SECONDS + 1 - 6 / RATE, 8); // 首尾相接（样本精确）
    expect(contexts[0].sources[0].buffer?.length).toBe(RATE - 6);
    stream.end();
    await settle();
    const sources = contexts[0].sources;
    const tail = sources[sources.length - 1]; // 末尾「播完」标记恒是最后一个 source
    expect(contexts[0].sources.slice(0, -1).reduce((sum, source) => sum + (source.buffer?.length ?? 0), 0)).toBe(RATE * 2);
    expect(tail.startedAt).toBeCloseTo(NOW + DEFAULT_PRIME_SECONDS + 2, 4); // 排在全部音频的结束点
    expect(await settledState(player.done)).toBe("pending"); // 标记未结束：不算播完
    tail.onended?.();
    await expect(player.done).resolves.toBeUndefined();
    expect(contexts[0].close).toHaveBeenCalledTimes(1); // 播完释放 AudioContext
  });

  it("流先结束且未达阈值 → 立即起播（短句不等缓冲）", async () => {
    const contexts = stubWebAudio();
    const stream = controlledStream();
    const player = play(stream);
    stream.push(secondsOfAudio(0.5));
    stream.end();
    await settle();
    expect(contexts[0].sources[0].startedAt).toBe(NOW + DEFAULT_PRIME_SECONDS);
    contexts[0].sources.at(-1)?.onended?.();
    await expect(player.done).resolves.toBeUndefined();
  });

  it("起播阈值可配：startLeadSeconds=1 时首块即起播；缺省阈值为 2 s", async () => {
    const contexts = stubWebAudio();
    const stream = controlledStream();
    void play(stream, 1);
    stream.push(secondsOfAudio(1));
    await settle();
    expect(contexts[0].sources).toHaveLength(1);
    expect(DEFAULT_START_LEAD_SECONDS).toBe(2);
  });

  it("迟到的块排在「现在」而不是过去（播放期限已过 → 不重叠、不倒退）", async () => {
    const contexts = stubWebAudio();
    const stream = controlledStream();
    const player = play(stream);
    stream.push(secondsOfAudio(2));
    await settle();
    contexts[0].currentTime = NOW + 30; // 下游卡了 30 s 才送来下一块
    stream.push(secondsOfAudio(1));
    await settle();
    expect(contexts[0].sources[1].startedAt).toBeCloseTo(NOW + 30 + 0.005, 6);
    stream.end();
    await settle();
    contexts[0].sources.at(-1)?.onended?.();
    await expect(player.done).resolves.toBeUndefined();
  });

  it("奇数字节跨块拼接：3 字节 + 1 字节 → 恰 2 个样本（不丢不重）", async () => {
    const contexts = stubWebAudio();
    const stream = controlledStream();
    const player = play(stream, 0.0001);
    stream.push(new Uint8Array([0x01, 0x02, 0x03]));
    stream.push(new Uint8Array([0x04]));
    stream.end();
    await settle();
    // 两次读都短于结束标记，尾部暂存把它们并成一个 2 样本的 buffer；第 2 个 buffer 是末尾 1 帧「播完」标记
    expect(contexts[0].buffers.map((buffer) => buffer.length)).toEqual([2, 1]);
    expect(Array.from(contexts[0].buffers[0].data)).toEqual([
      0x0201 / 32768,
      0x0403 / 32768, // 跨块的半个样本并入下一块：不丢不重
    ]);
    contexts[0].sources.at(-1)?.onended?.();
    await player.done;
  });
});

// --- 完整性：结束标记 ---

describe("playPcmStream：结束标记（播完的唯一凭据）", () => {
  it("结束标记不是音频：与音频同一次读到达也只排期音频本身", async () => {
    const contexts = stubWebAudio();
    const stream = controlledStream();
    const player = play(stream);
    stream.push(concat(secondsOfAudio(2), END));
    stream.close();
    await settle();
    expect(contexts[0].buffers.map((buffer) => buffer.length)).toEqual([RATE * 2, 1]); // 2 s 音频 + 末尾 1 帧标记
    contexts[0].sources.at(-1)?.onended?.();
    await expect(player.done).resolves.toBeUndefined();
  });

  it("结束标记跨两次读到达（先音频 + 前半个标记，再后半个标记）→ 仍识别为完整", async () => {
    const contexts = stubWebAudio();
    const stream = controlledStream();
    const player = play(stream);
    stream.push(concat(secondsOfAudio(2), END.subarray(0, 6)));
    await settle();
    stream.push(END.subarray(6));
    stream.close(); // 标记已在上一步推完，这里只是关闭流
    await settle();
    const audioSamples = contexts[0].buffers.slice(0, -1).reduce((sum, buffer) => sum + buffer.length, 0);
    expect(audioSamples).toBe(RATE * 2); // 暂存的音频尾（标记前缀之前的那 6 字节）单独成块，样本一个不少
    expect(contexts[0].buffers.at(-1)?.length).toBe(1);
    contexts[0].sources.at(-1)?.onended?.();
    await expect(player.done).resolves.toBeUndefined();
  });

  it("音频后跟一个「像标记但不是」的尾巴 → 截断（不把残缺音频当作完整播报）", async () => {
    stubWebAudio();
    const stream = controlledStream();
    const player = play(stream);
    stream.push(concat(secondsOfAudio(2), new Uint8Array(END.length).fill(0x41)));
    stream.close();
    await expect(player.done).rejects.toThrow("语音流中断");
  });

  it("流在没有结束标记的情况下结束：出声后 → 如实失败；出声前 → StreamNotStartedError", async () => {
    const contexts = stubWebAudio();
    const stream = controlledStream();
    const player = play(stream);
    stream.push(secondsOfAudio(2));
    await settle();
    stream.close();
    await expect(player.done).rejects.toThrow("语音流中断");
    expect(contexts[0].close).toHaveBeenCalledTimes(1);

    const early = controlledStream();
    const earlyPlayer = play(early);
    early.push(secondsOfAudio(1));
    early.close();
    await expect(earlyPlayer.done).rejects.toBeInstanceOf(StreamNotStartedError);
  });

  it("只有结束标记、没有音频 → 空流（StreamNotStartedError）", async () => {
    stubWebAudio();
    const stream = controlledStream();
    const player = play(stream);
    stream.end();
    await expect(player.done).rejects.toThrow("空");
  });

  it("带结束标记但总字节数为奇数（残缺样本）→ 不算完整", async () => {
    stubWebAudio();
    const stream = controlledStream();
    const player = play(stream, 0.0001);
    stream.push(concat(secondsOfAudio(0.01), new Uint8Array([0x01]), END));
    stream.close();
    await expect(player.done).rejects.toThrow("语音流中断");
  });
});

// --- 失败语义 ---

describe("playPcmStream：失败语义", () => {
  it("空流（零字节）→ StreamNotStartedError（出声前，可回落），AudioContext 已关", async () => {
    const contexts = stubWebAudio();
    const stream = controlledStream();
    const player = play(stream);
    stream.close();
    await expect(player.done).rejects.toBeInstanceOf(StreamNotStartedError);
    expect(contexts[0].close).toHaveBeenCalledTimes(1);
  });

  it("出声前读流出错 → StreamNotStartedError", async () => {
    stubWebAudio();
    const stream = controlledStream();
    const player = play(stream);
    stream.fail(new TypeError("network error"));
    await expect(player.done).rejects.toBeInstanceOf(StreamNotStartedError);
  });

  it("出声后读流中断（连接被切断）→ 如实失败（不谎报完成）", async () => {
    stubWebAudio();
    const stream = controlledStream();
    const player = play(stream);
    stream.push(secondsOfAudio(2));
    await settle();
    stream.fail(new TypeError("network error"));
    await expect(player.done).rejects.toThrow("语音流中断");
  });

  it("无 window（SSR）或无 body → StreamNotStartedError，不触碰全局", async () => {
    const player = playPcmStream(new Response(null, { status: 200 }), RATE, { endMarker: END });
    await expect(player.done).rejects.toBeInstanceOf(StreamNotStartedError);
  });

  it("AudioContext 被浏览器挂起且 resume 无效 → StreamNotStartedError（回落整段由 <audio> 给出权威错误）", async () => {
    stubWebAudio({ state: "suspended", resumeTo: "suspended" });
    const stream = controlledStream();
    const player = play(stream);
    stream.push(secondsOfAudio(2));
    await expect(player.done).rejects.toThrow("音频输出被浏览器暂停");
  });

  it("AudioContext 挂起但 resume 成功 → 正常播放", async () => {
    const contexts = stubWebAudio({ state: "suspended", resumeTo: "running" });
    const stream = controlledStream();
    const player = play(stream);
    stream.push(secondsOfAudio(2));
    stream.end();
    await settle();
    expect(contexts[0].resume).toHaveBeenCalledTimes(1);
    expect(contexts[0].sources[0].startedAt).toBe(NOW + DEFAULT_PRIME_SECONDS);
    contexts[0].sources.at(-1)?.onended?.();
    await expect(player.done).resolves.toBeUndefined();
  });

  it("自动播放策略：resume 的 promise 一直挂起（无用户手势的页面）→ 有界等待后 StreamNotStartedError，AudioContext 已关", async () => {
    const contexts = stubWebAudio({ state: "suspended", resumePending: true });
    const stream = controlledStream();
    const onStarted = vi.fn();
    const player = playPcmStream(stream.response, RATE, { endMarker: END, onStarted, resumeTimeoutSeconds: 0.01 });
    await expect(player.done).rejects.toThrow("音频输出被浏览器暂停");
    await expect(player.done).rejects.toBeInstanceOf(StreamNotStartedError); // 可回落整段，不永久卡在「准备中」
    expect(contexts[0].resume).toHaveBeenCalledTimes(1);
    expect(contexts[0].sources).toHaveLength(0);
    expect(contexts[0].close).toHaveBeenCalledTimes(1);
    expect(onStarted).not.toHaveBeenCalled();
  });

  it("缺省的 resume 等待上限 1.5 s：短于任何一段朗读，长于正常的 resume", () => {
    expect(DEFAULT_RESUME_TIMEOUT_SECONDS).toBe(1.5);
  });

  it("等待 resume 期间被 stop() → 放弃：done 不结算、不再抛错", async () => {
    stubWebAudio({ state: "suspended", resumePending: true });
    const stream = controlledStream();
    const player = playPcmStream(stream.response, RATE, { endMarker: END, resumeTimeoutSeconds: 0.01 });
    player.stop();
    await new Promise<void>((resolve) => setTimeout(resolve, 30));
    expect(await settledState(player.done)).toBe("pending");
  });
});

// --- stop() ---

describe("playPcmStream：stop()", () => {
  it("停掉全部已排期 source、中断读取、关 AudioContext；done 永不结算", async () => {
    const contexts = stubWebAudio();
    const stream = controlledStream();
    const player = play(stream);
    stream.push(secondsOfAudio(2));
    await settle();
    const stops = vi.spyOn(contexts[0].sources[0], "stop");
    player.stop();
    expect(stops).toHaveBeenCalledTimes(1);
    expect(contexts[0].close).toHaveBeenCalledTimes(1);
    await settle();
    expect(stream.cancelled).toHaveBeenCalledTimes(1); // 连接被释放，不再占用
    expect(await settledState(player.done)).toBe("pending");
    player.stop(); // 幂等
    expect(contexts[0].close).toHaveBeenCalledTimes(1);
  });
});

// --- onStarted（UI「正在准备语音」→「朗读中」的唯一依据）---

describe("playPcmStream：onStarted", () => {
  it("音频首次排期时调用恰一次：攒缓冲期间不调，后续块与播完都不重复", async () => {
    const contexts = stubWebAudio();
    const stream = controlledStream();
    const onStarted = vi.fn();
    const player = playPcmStream(stream.response, RATE, { endMarker: END, onStarted });
    stream.push(secondsOfAudio(1));
    await settle();
    expect(onStarted).not.toHaveBeenCalled(); // 未达 2 s 阈值：扬声器还没出声
    stream.push(secondsOfAudio(1));
    await settle();
    expect(onStarted).toHaveBeenCalledTimes(1);
    stream.push(secondsOfAudio(1));
    stream.end();
    await settle();
    expect(onStarted).toHaveBeenCalledTimes(1); // 后续块不是「开始」
    contexts[0].sources.at(-1)?.onended?.(); // 末尾「播完」标记
    await expect(player.done).resolves.toBeUndefined();
    expect(onStarted).toHaveBeenCalledTimes(1); // 播完也不是「开始」
  });

  it("流先结束立即起播（短句不等缓冲）同样通知一次", async () => {
    const contexts = stubWebAudio();
    const stream = controlledStream();
    const onStarted = vi.fn();
    const player = playPcmStream(stream.response, RATE, { endMarker: END, onStarted });
    stream.push(secondsOfAudio(0.5));
    stream.end();
    await settle();
    expect(onStarted).toHaveBeenCalledTimes(1);
    contexts[0].sources.at(-1)?.onended?.();
    await expect(player.done).resolves.toBeUndefined();
  });

  it("出声前失败（空流 / 无结束标记的截断）→ 从未调用：UI 不得谎称已开始朗读", async () => {
    stubWebAudio();
    const empty = controlledStream();
    const onEmpty = vi.fn();
    const emptyPlayer = playPcmStream(empty.response, RATE, { endMarker: END, onStarted: onEmpty });
    empty.end(); // 只有结束标记、没有音频
    await expect(emptyPlayer.done).rejects.toBeInstanceOf(StreamNotStartedError);
    expect(onEmpty).not.toHaveBeenCalled();

    const truncated = controlledStream();
    const onTruncated = vi.fn();
    const truncatedPlayer = playPcmStream(truncated.response, RATE, { endMarker: END, onStarted: onTruncated });
    truncated.push(secondsOfAudio(0.5));
    truncated.close(); // 没有结束标记
    await expect(truncatedPlayer.done).rejects.toBeInstanceOf(StreamNotStartedError);
    expect(onTruncated).not.toHaveBeenCalled();
  });

  it("被 stop() 放弃（尚未出声）→ 从未调用，done 不结算", async () => {
    stubWebAudio();
    const stream = controlledStream();
    const onStarted = vi.fn();
    const player = playPcmStream(stream.response, RATE, { endMarker: END, onStarted });
    stream.push(secondsOfAudio(1));
    await settle();
    player.stop();
    await settle();
    expect(onStarted).not.toHaveBeenCalled();
    expect(await settledState(player.done)).toBe("pending");
  });
});
