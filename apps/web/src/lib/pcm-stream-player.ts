// 独立复核 2026-12：服务端 TTS 渐进播放的 Web Audio 设备（M14-250 朗读链的
// 流式播放分支）。与 server-tts.ts 同一条纪律：纯播放，不解析文本、不判定语音
// 质量、不发任何埋点；绝不把未完成的播报假装成功。
//
// 输入是 fetch Response：响应体为裸 PCM16/mono 块序列，最后一个块是调用方给定的
// 结束标记（不是音频；线格式由调用方按响应头校验，这里只收采样率）。本模块做四件事：
// 1. 抖动缓冲：收到的音频 ≥ startLead 秒才起播（流先结束则立即起播）。桥接的音频
//    成爆发到达（每块 2 s，1.1–1.6 s 产出一块），到一块播一块在小块长下会欠载
//    断续；攒够 2 s 再播，之后每块的到达都领先其播放期限（见
//    docs/evidence/voice-upgrade-2026-12/）。
// 2. 采样精确排期：每块一个 AudioBufferSourceNode，start(when) 首尾相接，走音频
//    时钟（后台标签页的定时器节流不影响）；迟到的块排在「现在」而不是过去。
// 3. 完整性：尾部始终暂存「可能是结束标记」的最后一小段，只有流以结束标记收尾才
//    算播完。服务端在流开始后失败时不写标记；连接被中间件/代理转成干净结束也一样
//    被识别为截断——不依赖「连接中断」这种传输层信号。
// 4. 真实完成才 resolve：末尾挂 1 帧静音 source，它的 onended = 整段真正播完。
//
// 失败语义：
// - 出声前失败（空流 / 读流出错 / 无结束标记 / AudioContext 起不来）→ reject
//   StreamNotStartedError：扬声器还没出声，调用方据此回落整段 WAV，无副作用；
// - 出声后中断 → reject 普通 Error：已经读了一半，不重播、不谎报完成；
// - stop()：中断读取、停掉全部已排期 source、关 AudioContext；done 永不结算
//   （调用方正离场，与 playWavAudio 被切断的旧 promise 同语义）。

/** 流式播放未能开始（扬声器未出声）——调用方回落整段通道的信号。 */
export class StreamNotStartedError extends Error {
  constructor(message: string) {
    super(message);
    this.name = "StreamNotStartedError";
  }
}

/** 起播阈值（秒）：缓冲的音频时长达到即起播。桥接首块 2.36 s 即满足——首声 ≈2 s
 *  （整段 WAV 通道要等合成完 3.4–9.7 s）；更小的块（如旧块长 1.36 s）会攒到第二块。 */
export const DEFAULT_START_LEAD_SECONDS = 2;
/** 起播排期提前量（秒）：给音频线程留出的调度余量，直接计入首声延迟。 */
export const DEFAULT_PRIME_SECONDS = 0.08;
/** 自动播放策略下 AudioContext.resume() 的有界等待（秒）：无用户手势的页面（直接刷新 /
 *  外链进入）里 Chrome 让 resume 的 promise 挂起到用户点击为止——不设上限就会永久停在
 *  「正在准备」。超时按「未能开始」回落整段，由 <audio> 的 play() 拒绝给出权威错误。 */
export const DEFAULT_RESUME_TIMEOUT_SECONDS = 1.5;
/** 迟到块 / 末尾标记的最早排期点相对「现在」的余量（秒）。 */
const LATE_EPSILON_SECONDS = 0.005;
/** 末尾「播完」标记的帧数（静音，不可闻）。 */
const TAIL_FRAMES = 1;
const EMPTY: Uint8Array = new Uint8Array(0);

export type PcmStreamPlayer = {
  /** 整段真正播完（且流以结束标记收尾）才 resolve；被 stop() 放弃后永不结算。 */
  done: Promise<void>;
  /** 放弃本次播放：中断读取、停掉已排期音频、关闭 AudioContext。幂等。 */
  stop: () => void;
};

export type PcmStreamOptions = {
  /** 流的结束标记（响应体最后一段字节，不是音频）。必填：没有它就无法区分「播完」与「截断」。 */
  endMarker: Uint8Array;
  startLeadSeconds?: number;
  /** 音频首次排期（扬声器即将出声）时调用一次：UI 据此把「正在准备语音」切到「朗读中」。 */
  onStarted?: () => void;
  resumeTimeoutSeconds?: number;
};

function resolveAudioContextCtor(): typeof AudioContext | undefined {
  if (typeof window === "undefined") return undefined;
  const scope = window as unknown as { AudioContext?: typeof AudioContext; webkitAudioContext?: typeof AudioContext };
  return scope.AudioContext ?? scope.webkitAudioContext;
}

/** PCM16 little-endian 字节 → 单声道 AudioBuffer（样本 / 32768）。 */
export function pcm16ToAudioBuffer(context: AudioContext, bytes: Uint8Array, sampleRate: number): AudioBuffer {
  // Int16Array 要求偶数 byteOffset；fetch 的读块通常满足，不满足时复制一份
  const aligned = bytes.byteOffset % 2 === 0 ? bytes : bytes.slice();
  const pcm = new Int16Array(aligned.buffer, aligned.byteOffset, aligned.byteLength >> 1);
  const buffer = context.createBuffer(1, pcm.length, sampleRate);
  const channel = buffer.getChannelData(0);
  for (let index = 0; index < pcm.length; index += 1) {
    channel[index] = pcm[index] / 32768;
  }
  return buffer;
}

function concatBytes(head: Uint8Array, tail: Uint8Array): Uint8Array {
  const merged = new Uint8Array(head.byteLength + tail.byteLength);
  merged.set(head, 0);
  merged.set(tail, head.byteLength);
  return merged;
}

function isEndMarker(bytes: Uint8Array, endMarker: Uint8Array): boolean {
  if (bytes.byteLength !== endMarker.byteLength) return false;
  for (let index = 0; index < bytes.byteLength; index += 1) {
    if (bytes[index] !== endMarker[index]) return false;
  }
  return true;
}

/** 播放一段 PCM16/mono 流。调用方须保证 response.ok 且 body 可读。 */
export function playPcmStream(response: Response, sampleRate: number, options: PcmStreamOptions): PcmStreamPlayer {
  const { endMarker } = options;
  const startLeadSamples = Math.round((options.startLeadSeconds ?? DEFAULT_START_LEAD_SECONDS) * sampleRate);
  const AudioContextCtor = resolveAudioContextCtor();
  if (!AudioContextCtor || response.body === null) {
    return {
      done: Promise.reject(new StreamNotStartedError("当前环境不支持流式音频播放")),
      stop: () => {},
    };
  }

  const context = new AudioContextCtor();
  const reader = response.body.getReader();
  let settled = false;
  let stopped = false;
  let started = false;
  let receivedBytes = 0; // 收到的全部字节（含暂存尾部）：起播阈值按它算
  let queuedSamples = 0; // 已可排期的样本：空流判定按它算
  let nextStart = 0;
  let resolveDone: () => void = () => undefined;
  let rejectDone: (error: Error) => void = () => undefined;
  const done = new Promise<void>((resolve, reject) => {
    resolveDone = resolve;
    rejectDone = reject;
  });
  const scheduled: AudioBufferSourceNode[] = [];
  const queued: AudioBuffer[] = [];

  const teardown = () => {
    void reader.cancel().catch(() => undefined); // 释放连接（幂等：已结束/已出错时为 no-op）
    for (const source of scheduled) {
      source.onended = null;
      try {
        source.stop();
      } catch {
        // 尚未 start 的 source 不能 stop——忽略
      }
      source.disconnect();
    }
    void context.close().catch(() => undefined);
  };

  const settle = (error?: Error) => {
    if (settled || stopped) return;
    settled = true;
    void context.close().catch(() => undefined);
    if (error) rejectDone(error);
    else resolveDone();
  };

  const stop = () => {
    if (stopped) return;
    stopped = true;
    teardown();
  };

  const schedule = (buffer: AudioBuffer, when: number) => {
    const source = context.createBufferSource();
    source.buffer = buffer;
    source.connect(context.destination);
    source.start(when);
    scheduled.push(source);
    return when + buffer.duration;
  };

  /** 起播：把攒下的块首尾相接排期。 */
  const flush = () => {
    if (!started) {
      started = true;
      nextStart = context.currentTime + DEFAULT_PRIME_SECONDS;
      options.onStarted?.();
    }
    while (queued.length > 0) {
      const buffer = queued.shift();
      if (buffer === undefined) break;
      // 迟到（播放期限已过）：排在「现在」，不排到过去
      nextStart = schedule(buffer, Math.max(nextStart, context.currentTime + LATE_EPSILON_SECONDS));
    }
  };

  const run = async () => {
    if (context.state === "suspended") {
      const timeoutMs = (options.resumeTimeoutSeconds ?? DEFAULT_RESUME_TIMEOUT_SECONDS) * 1000;
      await Promise.race([
        context.resume().catch(() => undefined),
        new Promise<void>((resolve) => setTimeout(resolve, timeoutMs)),
      ]);
    }
    if (stopped) return;
    if (context.state !== "running") throw new StreamNotStartedError("音频输出被浏览器暂停");
    let carry: Uint8Array | null = null; // 跨块的半个样本（奇数字节）
    let held: Uint8Array = EMPTY; // 尾部暂存：可能是结束标记（或其前缀）的最后一小段
    const accept = (incoming: Uint8Array) => {
      receivedBytes += incoming.byteLength;
      const data = held.byteLength === 0 ? incoming : concatBytes(held, incoming);
      const playableLength = Math.max(0, data.byteLength - endMarker.byteLength);
      held = playableLength < data.byteLength ? data.slice(playableLength) : EMPTY;
      if (playableLength === 0) return;
      const bytes = carry === null ? data.subarray(0, playableLength) : concatBytes(carry, data.subarray(0, playableLength));
      carry = null;
      const usableLength = bytes.byteLength - (bytes.byteLength % 2);
      if (usableLength > 0) {
        const buffer = pcm16ToAudioBuffer(context, bytes.subarray(0, usableLength), sampleRate);
        queued.push(buffer);
        queuedSamples += buffer.length;
      }
      if (usableLength < bytes.byteLength) carry = bytes.slice(usableLength);
      // 未起播：攒够阈值才起；已起播：到一块排一块
      if (started || receivedBytes >= startLeadSamples * 2) flush();
    };
    for (;;) {
      const { done: atEnd, value } = await reader.read();
      if (stopped) return;
      if (value !== undefined && value.byteLength > 0) accept(value);
      if (atEnd) break;
    }
    // 流结束：暂存的尾部必须恰是结束标记，否则是中途截断（服务端流开始后失败，或连接
    // 被中间件/代理转成了干净结束）
    if (carry !== null || !isEndMarker(held, endMarker)) {
      throw started ? new Error("语音流中断") : new StreamNotStartedError("服务端语音流被截断");
    }
    if (queuedSamples === 0) throw new StreamNotStartedError("服务端语音流为空");
    flush(); // 未达起播阈值但流已结束：立即起播
    await new Promise<void>((resolve) => {
      const tail = context.createBufferSource();
      tail.buffer = context.createBuffer(1, TAIL_FRAMES, sampleRate);
      tail.onended = () => resolve();
      tail.connect(context.destination);
      tail.start(Math.max(nextStart, context.currentTime + LATE_EPSILON_SECONDS));
      scheduled.push(tail);
    });
  };

  run().then(
    () => settle(),
    (error: unknown) => {
      // 出声前的一切失败都可回落（空流/读流出错/无结束标记/AudioContext 起不来）；
      // 出声后失败 = 已经读了一半的播报中断，如实失败、不重播
      settle(
        started
          ? new Error("语音流中断")
          : error instanceof StreamNotStartedError
            ? error
            : new StreamNotStartedError("流式播放未能开始"),
      );
    },
  );

  return { done, stop };
}
