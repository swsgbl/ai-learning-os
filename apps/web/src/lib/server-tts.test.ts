// M14-250 TDD：Web voice-studio 服务端 TTS 通道（server-tts.ts）的
// 行为与契约测试。只锚定可实证的行为——stub 全局 fetch/Audio/URL 实证
// HTTP 契约（POST /api/v1/voice/synthesize 的 URL/method/body/
// credentials）、错误映射（4xx/5xx → ApiError 含服务端 detail）、WAV
// 播放的真实完成语义（ended 才 resolve、error/play 拒绝、object URL
// 恒回收）、通道停止语义、providers 视图契约与 R1 零客户端 tts 埋点
// （只发 /synthesize[/stream]、零 /voice/trace），以及独立复核 2026-12 的
// 渐进播放编排（流式优先；扬声器出声前失败一律回落整段；最新一次朗读胜出），
// 不做源码字符串
// 断言。契约真值以 services/api
// app/api/routes/voice.py synthesize/list_providers 为准：客户端不
// 解析文本、不判定语音质量、不虚报播报完成。
import { afterEach, describe, expect, it, vi } from "vitest";

import { API_BASE, ApiError, api } from "./api";
import {
  playWavAudio,
  speakWithServerTts,
  stopServerTtsPlayback,
  synthesizeSpeech,
} from "./server-tts";

const SYNTHESIZE_URL = `${API_BASE}/api/v1/voice/synthesize`;

const WAV_BYTES = new Uint8Array([0x52, 0x49, 0x46, 0x46, 1, 2, 3, 4]); // RIFF....

function wavResponse(headers: Record<string, string> = {}): Response {
  return new Response(WAV_BYTES, {
    status: 200,
    headers: { "Content-Type": "audio/wav", ...headers },
  });
}

function jsonResponse(data: unknown, status = 200): Response {
  return new Response(JSON.stringify(data), {
    status,
    headers: { "Content-Type": "application/json" },
  });
}

type FetchMock = ReturnType<typeof vi.fn>;

function queueFetch(steps: Array<() => Response>): FetchMock {
  let index = 0;
  return vi.fn(() => {
    if (index >= steps.length) throw new Error(`意外的多余请求 #${index + 1}`);
    const respond = steps[index];
    index += 1;
    return Promise.resolve(respond());
  });
}

function urlsOf(mock: FetchMock): string[] {
  return mock.mock.calls.map((call) => String(call[0]));
}

function bodiesOf(mock: FetchMock): Array<Record<string, unknown>> {
  return mock.mock.calls
    .map((call) => (call[1] as RequestInit | undefined)?.body)
    .filter((body): body is string => typeof body === "string")
    .map((body) => JSON.parse(body) as Record<string, unknown>);
}

// --- Audio / URL 环境桩：node 测试环境无 DOM，按需注入 ---
// 注意：vi.fn() 不可 new（非构造器），Audio 桩必须用普通构造函数；
// 构造即入 created 数组供断言（play/pause 仍为 vi.fn 可断言调用）。

type StubAudioElement = {
  src: string;
  play: ReturnType<typeof vi.fn>;
  pause: ReturnType<typeof vi.fn>;
  addEventListener: (type: "ended" | "error", listener: () => void) => void;
  emit: (type: "ended" | "error") => void;
};

function stubAudioEnvironment(
  options: { playImpl?: () => Promise<void> } = {},
): {
  created: StubAudioElement[];
  createObjectURL: ReturnType<typeof vi.fn>;
  revokeObjectURL: ReturnType<typeof vi.fn>;
} {
  const created: StubAudioElement[] = [];
  const createObjectURL = vi.fn(() => `blob:voice-${created.length + 1}`);
  const revokeObjectURL = vi.fn();
  const Audio = function (src: string) {
    const listeners = new Map<string, Array<() => void>>();
    const element: StubAudioElement = {
      src,
      play: vi.fn(options.playImpl ?? (() => Promise.resolve())),
      pause: vi.fn(),
      addEventListener: (type, listener) => {
        const bucket = listeners.get(type) ?? [];
        bucket.push(listener);
        listeners.set(type, bucket);
      },
      emit: (type) => {
        for (const listener of listeners.get(type) ?? []) listener();
      },
    };
    created.push(element);
    return element;
  };
  vi.stubGlobal("Audio", Audio);
  vi.stubGlobal("URL", { createObjectURL, revokeObjectURL });
  vi.stubGlobal("window", { ...(globalThis as unknown as { window?: Record<string, unknown> }).window });
  return { created, createObjectURL, revokeObjectURL };
}

afterEach(() => {
  vi.unstubAllGlobals();
  stopServerTtsPlayback(); // 清理模块级播放占用，避免跨用例泄漏
});

// --- synthesizeSpeech：HTTP 契约与错误映射 ---

describe("synthesizeSpeech：POST /api/v1/voice/synthesize", () => {
  it("POST、body 恰一键 text、credentials include、JSON 头；返回音频字节 + provider/fallback 头", async () => {
    const fetch = queueFetch([
      () => wavResponse({ "X-Voice-Provider": "local-cosyvoice", "X-Voice-Fallback": "0" }),
    ]);
    vi.stubGlobal("fetch", fetch);
    const result = await synthesizeSpeech("第 1 题，共 3 题。");
    const [url, init] = fetch.mock.calls[0] as [string, RequestInit];
    expect(url).toBe(SYNTHESIZE_URL);
    expect(init.method).toBe("POST");
    expect(JSON.parse(String(init.body))).toEqual({ text: "第 1 题，共 3 题。" });
    expect(init.credentials).toBe("include");
    expect((init.headers as Record<string, string>)["Content-Type"]).toBe("application/json");
    expect(new Uint8Array(result.audio)).toEqual(WAV_BYTES);
    expect(result.provider).toBe("local-cosyvoice");
    expect(result.fallback).toBe(false);
  });

  it("X-Voice-Fallback=1 → fallback=true（服务端降级 tone 替身如实透出，不谎报）", async () => {
    const fetch = queueFetch([
      () => wavResponse({ "X-Voice-Provider": "tone", "X-Voice-Fallback": "1" }),
    ]);
    vi.stubGlobal("fetch", fetch);
    const result = await synthesizeSpeech("题干");
    expect(result.provider).toBe("tone");
    expect(result.fallback).toBe(true);
  });

  it("fallback 头缺席 → false（不猜）", async () => {
    const fetch = queueFetch([() => wavResponse({ "X-Voice-Provider": "cloud-openai-tts" })]);
    vi.stubGlobal("fetch", fetch);
    const result = await synthesizeSpeech("题干");
    expect(result.fallback).toBe(false);
  });

  it("422/502 → ApiError 携带服务端 detail 原样抛出（不吞错不重试）", async () => {
    const fetch = queueFetch([
      () => jsonResponse({ detail: [] }, 422),
      () => jsonResponse({ detail: "语音服务暂不可用" }, 502),
    ]);
    vi.stubGlobal("fetch", fetch);
    const first = await synthesizeSpeech("题干").then(
      () => {
        throw new Error("422 应 reject");
      },
      (error: ApiError) => error,
    );
    expect(first).toBeInstanceOf(ApiError);
    expect(first.status).toBe(422);
    const second = await synthesizeSpeech("题干").then(
      () => {
        throw new Error("502 应 reject");
      },
      (error: ApiError) => error,
    );
    expect(second.status).toBe(502);
    expect(second.message).toBe("语音服务暂不可用");
  });

  it("401 → 与 request() 同语义跳转登录页（window 存在且不在登录页）", async () => {
    const fetch = queueFetch([() => jsonResponse({ detail: "未认证" }, 401)]);
    vi.stubGlobal("fetch", fetch);
    const location = {
      pathname: "/voice/studio",
      origin: "http://localhost:3000",
      href: "http://localhost:3000/voice/studio",
    };
    vi.stubGlobal("window", { location });
    const cause = await synthesizeSpeech("题干").then(
      () => {
        throw new Error("401 应 reject");
      },
      (error: ApiError) => error,
    );
    expect(cause.status).toBe(401);
    expect(location.href).toBe("http://localhost:3000/login");
  });

  it("空音频字节 → 如实 reject（绝不把空合成当作可播放语音）", async () => {
    const empty = new Response(new Uint8Array(0), {
      status: 200,
      headers: { "Content-Type": "audio/wav", "X-Voice-Provider": "tone" },
    });
    const fetch = queueFetch([() => empty]);
    vi.stubGlobal("fetch", fetch);
    await expect(synthesizeSpeech("题干")).rejects.toThrow("空音频");
  });
});

// --- playWavAudio：真实完成语义（ended 才 resolve）与资源回收 ---

describe("playWavAudio：WAV 播放", () => {
  it("object URL 以 audio/wav Blob 创建；ended 才 resolve，随后回收 URL", async () => {
    const env = stubAudioEnvironment();
    const pending = playWavAudio(new ArrayBuffer(8));
    expect(env.created).toHaveLength(1);
    expect(env.createObjectURL).toHaveBeenCalledTimes(1);
    const blob = env.createObjectURL.mock.calls[0][0] as Blob;
    expect(blob).toBeInstanceOf(Blob);
    expect(blob.type).toBe("audio/wav");
    expect(env.created[0].play).toHaveBeenCalledTimes(1);
    await Promise.resolve(); // play() promise 排空
    expect(env.revokeObjectURL).not.toHaveBeenCalled(); // 播放中不回收
    env.created[0].emit("ended");
    await expect(pending).resolves.toBeUndefined();
    expect(env.revokeObjectURL).toHaveBeenCalledWith("blob:voice-1");
  });

  it("播放 error 事件 → reject（不谎报完成），URL 恒回收", async () => {
    const env = stubAudioEnvironment();
    const pending = playWavAudio(new ArrayBuffer(8));
    env.created[0].emit("error");
    await expect(pending).rejects.toThrow("音频播放失败");
    expect(env.revokeObjectURL).toHaveBeenCalledWith("blob:voice-1");
  });

  it("play() 拒绝（如自动播放策略）→ reject，URL 恒回收", async () => {
    const env = stubAudioEnvironment({
      playImpl: () => Promise.reject(new DOMException("NotAllowed", "NotAllowedError")),
    });
    await expect(playWavAudio(new ArrayBuffer(8))).rejects.toThrow("音频播放失败");
    expect(env.revokeObjectURL).toHaveBeenCalledWith("blob:voice-1");
  });

  it("无 window（SSR）→ reject 不触碰全局", async () => {
    await expect(playWavAudio(new ArrayBuffer(8))).rejects.toThrow("不支持音频播放");
  });

  it("新播放开始时停止并回收上一段未完成播放（与 speechSynthesis.cancel 同语义）", async () => {
    const env = stubAudioEnvironment();
    const first = playWavAudio(new ArrayBuffer(8));
    expect(env.created).toHaveLength(1);
    const second = playWavAudio(new ArrayBuffer(8));
    expect(env.created).toHaveLength(2);
    expect(env.created[0].pause).toHaveBeenCalledTimes(1); // 上一段被切断
    expect(env.revokeObjectURL).toHaveBeenCalledWith("blob:voice-1");
    env.created[1].emit("ended");
    await expect(second).resolves.toBeUndefined();
    // 第一段未决 promise 不再结算（被放弃的链不再发读题事件——不谎报完成）
    let settled = false;
    void first.then(
      () => {
        settled = true;
      },
      () => {
        settled = true;
      },
    );
    await Promise.resolve();
    expect(settled).toBe(false);
  });
});

// --- stopServerTtsPlayback：收尾停止 ---

describe("stopServerTtsPlayback", () => {
  it("停止当前播放（pause + 回收 URL）；无播放时 no-op", async () => {
    const env = stubAudioEnvironment();
    void playWavAudio(new ArrayBuffer(8));
    stopServerTtsPlayback();
    expect(env.created[0].pause).toHaveBeenCalledTimes(1);
    expect(env.revokeObjectURL).toHaveBeenCalledWith("blob:voice-1");
    expect(() => stopServerTtsPlayback()).not.toThrow(); // 幂等 no-op
  });
});

// --- api.voiceProviders：providers 视图契约（GET /api/v1/voice/providers） ---

describe("api.voiceProviders：GET /api/v1/voice/providers", () => {
  it("GET（无 method 覆写、无 body）、响应 JSON 原样透传（snake_case 不改写）", async () => {
    const view = {
      voice_mode: "hybrid",
      asr: { requested: "local-funasr", provider: "local-funasr", fallback: false },
      tts: { requested: "cloud-openai-tts", provider: "cloud-openai-tts", fallback: false },
      privacy_store_audio: true,
      privacy_send_context_to_cloud: false,
    };
    const fetch = vi.fn().mockResolvedValue(jsonResponse(view));
    vi.stubGlobal("fetch", fetch);
    const result = await api.voiceProviders();
    const [url, init] = fetch.mock.calls[0] as [string, RequestInit];
    expect(url).toBe(`${API_BASE}/api/v1/voice/providers`);
    expect(init.method).toBeUndefined();
    expect(init.body).toBeUndefined();
    expect(result).toEqual(view);
  });
});

// --- 渐进播放（独立复核 2026-12）：流式优先，扬声器出声前失败一律回落整段 WAV ---

const STREAM_URL = `${API_BASE}/api/v1/voice/synthesize/stream`;
const RATE = 24000;
const STREAM_HEADERS: Record<string, string> = {
  "Content-Type": "application/octet-stream",
  "X-Audio-Format": "pcm_s16le",
  "X-Audio-Sample-Rate": String(RATE),
  "X-Audio-Channels": "1",
  "X-Voice-Provider": "local-cosyvoice",
};

function pcmSeconds(seconds: number): Uint8Array {
  return new Uint8Array(Math.round(seconds * RATE) * 2);
}

/** 与 API 的 TTS_STREAM_END_MARKER 一致：正常收尾的最后一个块。 */
const STREAM_END = new TextEncoder().encode("AIOS_TTS_END");

function streamResponse(chunks: Uint8Array[] = [pcmSeconds(2.4)], headers: Record<string, string> = STREAM_HEADERS): Response {
  return new Response(
    new ReadableStream<Uint8Array>({
      start(controller) {
        for (const chunk of chunks) controller.enqueue(chunk);
        controller.enqueue(STREAM_END);
        controller.close();
      },
    }),
    { status: 200, headers },
  );
}

type StubSource = {
  onended: (() => void) | null;
  connect: () => void;
  disconnect: () => void;
  start: (when?: number) => void;
  stop: () => void;
};

/** 最小 Web Audio 桩：记录每个 source（音频块 + 末尾「播完」标记），由测试触发标记的 onended。 */
function stubWebAudio(): { sources: StubSource[] } {
  const sources: StubSource[] = [];
  function AudioContext() {
    return {
      currentTime: 0,
      state: "running",
      destination: {},
      resume: async () => undefined,
      close: async () => undefined,
      createBuffer: (_channels: number, length: number) => ({
        length,
        duration: length / RATE,
        getChannelData: () => new Float32Array(length),
      }),
      createBufferSource: (): StubSource => {
        const source: StubSource = { onended: null, connect() {}, disconnect() {}, start() {}, stop() {} };
        sources.push(source);
        return source;
      },
    };
  }
  const current = (globalThis as unknown as { window?: Record<string, unknown> }).window ?? {};
  vi.stubGlobal("window", { ...current, AudioContext });
  return { sources };
}

const tick = () => new Promise<void>((resolve) => setTimeout(resolve, 0));
async function flush(times = 4): Promise<void> {
  for (let index = 0; index < times; index += 1) await tick();
}

function settledState(promise: Promise<void>): Promise<"pending" | "resolved" | "rejected"> {
  return Promise.race([
    promise.then(
      () => "resolved" as const,
      () => "rejected" as const,
    ),
    tick().then(() => "pending" as const),
  ]);
}

describe("speakWithServerTts：流式优先", () => {
  it("缺省走 /synthesize/stream：POST、body 恰 text、credentials include、带 AbortSignal；末尾标记 onended 才 resolve", async () => {
    const audio = stubWebAudio();
    const fetch = queueFetch([() => streamResponse()]);
    vi.stubGlobal("fetch", fetch);
    const pending = speakWithServerTts("第 1 题，共 3 题。");
    await flush();
    expect(fetch).toHaveBeenCalledTimes(1);
    const [url, init] = fetch.mock.calls[0] as [string, RequestInit];
    expect(url).toBe(STREAM_URL);
    expect(init.method).toBe("POST");
    expect(JSON.parse(String(init.body))).toEqual({ text: "第 1 题，共 3 题。" });
    expect(init.credentials).toBe("include");
    expect((init.headers as Record<string, string>)["Content-Type"]).toBe("application/json");
    expect(init.signal).toBeInstanceOf(AbortSignal);
    expect(audio.sources.length).toBeGreaterThanOrEqual(2); // 音频块 + 末尾「播完」标记（最后一个）
    expect(await settledState(pending)).toBe("pending"); // 标记未结束 = 还没播完
    audio.sources.at(-1)?.onended?.();
    await expect(pending).resolves.toBeUndefined();
  });

  it.each([
    [404, { detail: "当前 TTS provider 不支持流式合成" }], // 云端 / tone provider
    [502, { detail: "本地 TTS 端点返回 HTTP 404" }], // 旧版 bridge 无流式端点的混部形态
    [422, { detail: [] }],
  ])("流式 %i → 回落整段 /synthesize → <audio> 播放；两请求 body 恰 text", async (status, detail) => {
    const env = stubAudioEnvironment();
    const fetch = queueFetch([() => jsonResponse(detail, status), () => wavResponse()]);
    vi.stubGlobal("fetch", fetch);
    const pending = speakWithServerTts("题干");
    await flush();
    expect(urlsOf(fetch)).toEqual([STREAM_URL, SYNTHESIZE_URL]);
    expect(bodiesOf(fetch)).toEqual([{ text: "题干" }, { text: "题干" }]);
    expect(env.created).toHaveLength(1);
    env.created[0].emit("ended");
    await expect(pending).resolves.toBeUndefined();
  });

  it("回落后整段也失败 → 抛出整段通道的权威错误（ApiError 携 detail，不吞不重试）", async () => {
    stubAudioEnvironment();
    const fetch = queueFetch([() => jsonResponse({ detail: "x" }, 502), () => jsonResponse({ detail: "语音服务暂不可用" }, 502)]);
    vi.stubGlobal("fetch", fetch);
    const cause = await speakWithServerTts("题干").then(
      () => {
        throw new Error("应 reject");
      },
      (error: ApiError) => error,
    );
    expect(cause).toBeInstanceOf(ApiError);
    expect(cause.status).toBe(502);
    expect(cause.message).toBe("语音服务暂不可用");
  });

  it("流式 401 → 回落整段 401 → 与 request() 同语义跳转登录页", async () => {
    // 不挂 Audio/URL 桩：本用例止于跳转，真实 URL 构造器要可用
    const fetch = queueFetch([() => jsonResponse({ detail: "未认证" }, 401), () => jsonResponse({ detail: "未认证" }, 401)]);
    vi.stubGlobal("fetch", fetch);
    const location = { pathname: "/voice/studio", origin: "http://localhost:3000", href: "http://localhost:3000/voice/studio" };
    vi.stubGlobal("window", { location });
    const cause = await speakWithServerTts("题干").then(
      () => {
        throw new Error("应 reject");
      },
      (error: ApiError) => error,
    );
    expect(cause.status).toBe(401);
    expect(location.href).toBe("http://localhost:3000/login");
    expect(urlsOf(fetch)).toEqual([STREAM_URL, SYNTHESIZE_URL]);
  });

  it("流式 200 但格式头不是本播放器认识的形态（或缺席，如跨域未暴露）→ 回落整段", async () => {
    const env = stubAudioEnvironment();
    const headersWithoutFormat: Record<string, string> = { ...STREAM_HEADERS };
    delete headersWithoutFormat["X-Audio-Format"];
    const fetch = queueFetch([() => streamResponse([pcmSeconds(2)], headersWithoutFormat), () => wavResponse()]);
    vi.stubGlobal("fetch", fetch);
    const pending = speakWithServerTts("题干");
    await flush();
    expect(urlsOf(fetch)).toEqual([STREAM_URL, SYNTHESIZE_URL]);
    env.created[0].emit("ended");
    await pending;
  });

  it("流式请求网络错误（fetch reject）→ 回落整段", async () => {
    const env = stubAudioEnvironment();
    const fetch = vi
      .fn()
      .mockRejectedValueOnce(new TypeError("Failed to fetch"))
      .mockResolvedValueOnce(wavResponse());
    vi.stubGlobal("fetch", fetch);
    const pending = speakWithServerTts("题干");
    await flush();
    expect(urlsOf(fetch)).toEqual([STREAM_URL, SYNTHESIZE_URL]);
    env.created[0].emit("ended");
    await pending;
  });

  it("流为空（出声前）→ 回落整段，不把空流当作播完", async () => {
    const env = stubAudioEnvironment();
    stubWebAudio();
    const fetch = queueFetch([() => streamResponse([]), () => wavResponse()]);
    vi.stubGlobal("fetch", fetch);
    const pending = speakWithServerTts("题干");
    await flush();
    expect(urlsOf(fetch)).toEqual([STREAM_URL, SYNTHESIZE_URL]);
    env.created[0].emit("ended");
    await pending;
  });

  it("出声后流中断 → 如实 reject（不回落整段、不谎报完成）", async () => {
    const env = stubAudioEnvironment();
    stubWebAudio();
    const holder: { controller: ReadableStreamDefaultController<Uint8Array> | null } = { controller: null };
    const body = new ReadableStream<Uint8Array>({ start(streamController) { holder.controller = streamController; } });
    const fetch = queueFetch([() => new Response(body, { status: 200, headers: STREAM_HEADERS })]);
    vi.stubGlobal("fetch", fetch);
    const pending = speakWithServerTts("题干");
    await flush();
    holder.controller?.enqueue(pcmSeconds(2.4)); // 起播
    await flush();
    holder.controller?.error(new TypeError("network error"));
    await expect(pending).rejects.toThrow("语音流中断");
    expect(fetch).toHaveBeenCalledTimes(1); // 零回落
    expect(env.created).toHaveLength(0);
  });

  it("流干净地结束但没有结束标记（服务端流开始后失败）→ 同样如实 reject，零回落", async () => {
    const env = stubAudioEnvironment();
    stubWebAudio();
    const holder: { controller: ReadableStreamDefaultController<Uint8Array> | null } = { controller: null };
    const body = new ReadableStream<Uint8Array>({ start(streamController) { holder.controller = streamController; } });
    const fetch = queueFetch([() => new Response(body, { status: 200, headers: STREAM_HEADERS })]);
    vi.stubGlobal("fetch", fetch);
    const pending = speakWithServerTts("题干");
    await flush();
    holder.controller?.enqueue(pcmSeconds(2.4));
    await flush();
    holder.controller?.close(); // 没有 AIOS_TTS_END
    await expect(pending).rejects.toThrow("语音流中断");
    expect(fetch).toHaveBeenCalledTimes(1);
    expect(env.created).toHaveLength(0);
  });
});

// --- onStarted：扬声器出声通知（voice-studio「正在准备语音」→「朗读中」的唯一依据）---

describe("onStarted：扬声器出声通知", () => {
  it("流式路径：首块排期时通知恰一次（请求已发出、尚未播完）；后续块与播完不重复", async () => {
    const audio = stubWebAudio();
    const onStarted = vi.fn();
    const holder: { controller: ReadableStreamDefaultController<Uint8Array> | null } = { controller: null };
    const body = new ReadableStream<Uint8Array>({ start(streamController) { holder.controller = streamController; } });
    const fetch = queueFetch([() => new Response(body, { status: 200, headers: STREAM_HEADERS })]);
    vi.stubGlobal("fetch", fetch);
    const pending = speakWithServerTts("题干", { onStarted });
    await flush();
    expect(fetch).toHaveBeenCalledTimes(1);
    expect(onStarted).not.toHaveBeenCalled(); // 一个音频字节都没到：仍在「准备」
    holder.controller?.enqueue(pcmSeconds(1));
    await flush();
    expect(onStarted).not.toHaveBeenCalled(); // 未达 2 s 抖动缓冲
    holder.controller?.enqueue(pcmSeconds(2));
    await flush();
    expect(onStarted).toHaveBeenCalledTimes(1);
    holder.controller?.enqueue(STREAM_END);
    holder.controller?.close();
    await flush();
    audio.sources.at(-1)?.onended?.();
    await expect(pending).resolves.toBeUndefined();
    expect(onStarted).toHaveBeenCalledTimes(1);
  });

  it("流式出声前失败（空流）→ 回落整段：只在 <audio> 开始播放时通知一次", async () => {
    const env = stubAudioEnvironment();
    stubWebAudio();
    const onStarted = vi.fn();
    const release: { wav: (() => void) | null } = { wav: null };
    const fetch = vi.fn().mockResolvedValueOnce(streamResponse([])).mockImplementationOnce(
      () => new Promise<Response>((resolve) => { release.wav = () => resolve(wavResponse()); }),
    );
    vi.stubGlobal("fetch", fetch);
    const pending = speakWithServerTts("题干", { onStarted });
    await flush();
    expect(urlsOf(fetch)).toEqual([STREAM_URL, SYNTHESIZE_URL]);
    expect(onStarted).not.toHaveBeenCalled(); // 整段合成等待期间仍是「准备」
    release.wav?.();
    await flush();
    expect(onStarted).toHaveBeenCalledTimes(1);
    expect(env.created[0].play).toHaveBeenCalledTimes(1);
    env.created[0].emit("ended");
    await pending;
    expect(onStarted).toHaveBeenCalledTimes(1);
  });

  it("流式 404（provider 不支持）→ 回落整段：同一条通知语义", async () => {
    const env = stubAudioEnvironment();
    const onStarted = vi.fn();
    const fetch = queueFetch([() => jsonResponse({ detail: "x" }, 404), () => wavResponse()]);
    vi.stubGlobal("fetch", fetch);
    const pending = speakWithServerTts("题干", { onStarted });
    await flush();
    expect(onStarted).toHaveBeenCalledTimes(1);
    env.created[0].emit("ended");
    await expect(pending).resolves.toBeUndefined();
    expect(onStarted).toHaveBeenCalledTimes(1);
  });

  it("两条通道都没能出声（回落整段也 502）→ 从未通知：UI 不得谎称已开始朗读", async () => {
    stubAudioEnvironment();
    const onStarted = vi.fn();
    const fetch = queueFetch([() => jsonResponse({ detail: "x" }, 502), () => jsonResponse({ detail: "语音服务暂不可用" }, 502)]);
    vi.stubGlobal("fetch", fetch);
    await expect(speakWithServerTts("题干", { onStarted })).rejects.toBeInstanceOf(ApiError);
    expect(onStarted).not.toHaveBeenCalled();
  });

  it("出声后流中断 → 已通知一次，随后如实 reject（通知不等于完成）", async () => {
    stubAudioEnvironment();
    stubWebAudio();
    const onStarted = vi.fn();
    const holder: { controller: ReadableStreamDefaultController<Uint8Array> | null } = { controller: null };
    const body = new ReadableStream<Uint8Array>({ start(streamController) { holder.controller = streamController; } });
    const fetch = queueFetch([() => new Response(body, { status: 200, headers: STREAM_HEADERS })]);
    vi.stubGlobal("fetch", fetch);
    const pending = speakWithServerTts("题干", { onStarted });
    await flush();
    holder.controller?.enqueue(pcmSeconds(2.4));
    await flush();
    expect(onStarted).toHaveBeenCalledTimes(1);
    holder.controller?.close(); // 没有结束标记
    await expect(pending).rejects.toThrow("语音流中断");
    expect(onStarted).toHaveBeenCalledTimes(1);
  });
});

describe("speakWithServerTts：中断与「最新一次朗读胜出」", () => {
  it("stopServerTtsPlayback 中断流式播放：停掉已排期音频、释放流、promise 不再结算、零回落", async () => {
    const audio = stubWebAudio();
    let cancelled = 0;
    const body = new ReadableStream<Uint8Array>({
      start(controller) {
        controller.enqueue(pcmSeconds(2.4));
      },
      cancel() {
        cancelled += 1;
      },
    });
    const fetch = queueFetch([() => new Response(body, { status: 200, headers: STREAM_HEADERS })]);
    vi.stubGlobal("fetch", fetch);
    const pending = speakWithServerTts("题干");
    await flush();
    expect(audio.sources.length).toBeGreaterThanOrEqual(1);
    const stops = audio.sources.map((source) => vi.spyOn(source, "stop"));
    stopServerTtsPlayback();
    for (const stop of stops) expect(stop).toHaveBeenCalledTimes(1);
    await flush();
    expect(cancelled).toBe(1); // 连接被释放
    expect(await settledState(pending)).toBe("pending");
    expect(fetch).toHaveBeenCalledTimes(1);
    expect(() => stopServerTtsPlayback()).not.toThrow();
  });

  it("新的朗读开始时放弃进行中的流：abort 其请求，旧 promise 不再结算", async () => {
    const audio = stubWebAudio();
    stubAudioEnvironment();
    const signals: AbortSignal[] = [];
    const fetch = vi.fn((_url: string, init?: RequestInit) => {
      signals.push(init?.signal as AbortSignal);
      if (signals.length === 1) {
        return new Promise<Response>((_resolve, reject) => {
          (init?.signal as AbortSignal).addEventListener("abort", () => reject(new DOMException("aborted", "AbortError")));
        });
      }
      return Promise.resolve(streamResponse());
    });
    vi.stubGlobal("fetch", fetch);
    const first = speakWithServerTts("第一段");
    await flush();
    const second = speakWithServerTts("第二段");
    await flush();
    expect(signals[0].aborted).toBe(true);
    expect(await settledState(first)).toBe("pending"); // 被放弃：永不结算，也不回落整段
    expect(audio.sources.length).toBeGreaterThanOrEqual(2); // 第二段：音频块 + 末尾标记
    audio.sources.at(-1)?.onended?.();
    await expect(second).resolves.toBeUndefined();
    expect(bodiesOf(fetch)).toEqual([{ text: "第一段" }, { text: "第二段" }]);
    expect(fetch).toHaveBeenCalledTimes(2);
  });

  it("回落整段的合成期间被停止 → 不再播出（Audio 从未构造）", async () => {
    const env = stubAudioEnvironment();
    const release: { wav: (() => void) | null } = { wav: null };
    const fetch = vi
      .fn()
      .mockResolvedValueOnce(jsonResponse({ detail: "x" }, 404))
      .mockImplementationOnce(() => new Promise<Response>((resolve) => { release.wav = () => resolve(wavResponse()); }));
    vi.stubGlobal("fetch", fetch);
    const pending = speakWithServerTts("题干");
    await flush();
    expect(urlsOf(fetch)).toEqual([STREAM_URL, SYNTHESIZE_URL]);
    stopServerTtsPlayback(); // 用户离场
    release.wav?.();
    await flush();
    expect(env.created).toHaveLength(0);
    expect(await settledState(pending)).toBe("pending");
  });
});

// --- M14-250 R1：服务端 TTS 通道零客户端 tts 埋点 ---
// tts 时延以服务端 /synthesize[/stream] 内自动埋点为唯一权威；客户端朗读链
// 成功/回落/失败均不得发出任何 /voice/trace 请求（避免同 stage 双计数）。

describe("R1：服务端 TTS 朗读只发 /synthesize[/stream]，零 /voice/trace", () => {
  it("流式成功链恰一个请求（synthesize/stream，body 恰 text），播放完成后仍零 trace", async () => {
    const audio = stubWebAudio();
    const fetch = queueFetch([() => streamResponse()]);
    vi.stubGlobal("fetch", fetch);
    const pending = speakWithServerTts("第 1 题，共 3 题。");
    await flush();
    expect(urlsOf(fetch)).toEqual([STREAM_URL]);
    expect(bodiesOf(fetch)[0]).toEqual({ text: "第 1 题，共 3 题。" });
    audio.sources.at(-1)?.onended?.();
    await pending;
    await new Promise((resolve) => setTimeout(resolve, 5)); // 排空任何迟到的 fire-and-forget 上报
    expect(fetch).toHaveBeenCalledTimes(1);
  });

  it("回落链只发 stream + synthesize 两个请求，零 trace", async () => {
    const env = stubAudioEnvironment();
    const fetch = queueFetch([() => jsonResponse({ detail: "x" }, 404), () => wavResponse()]);
    vi.stubGlobal("fetch", fetch);
    const pending = speakWithServerTts("第 1 题");
    await flush();
    env.created[0].emit("ended");
    await pending;
    await new Promise((resolve) => setTimeout(resolve, 5));
    expect(urlsOf(fetch)).toEqual([STREAM_URL, SYNTHESIZE_URL]);
  });

  it("失败同样零 trace（错误原样抛出，失败不构成样本也不双计数）", async () => {
    stubAudioEnvironment();
    const fetch = queueFetch([() => jsonResponse({ detail: "x" }, 502), () => jsonResponse({ detail: "语音服务暂不可用" }, 502)]);
    vi.stubGlobal("fetch", fetch);
    await expect(speakWithServerTts("第 1 题")).rejects.toMatchObject({ status: 502 });
    await new Promise((resolve) => setTimeout(resolve, 5));
    expect(urlsOf(fetch)).toEqual([STREAM_URL, SYNTHESIZE_URL]);
  });
});
