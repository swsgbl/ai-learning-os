// M14-250：服务端 TTS 通道（voice-studio 朗读链的服务端合成播报设备）。
// 独立复核 2026-12 升级为渐进播放：默认走 POST /api/v1/voice/synthesize/stream
// （逐块 PCM16/mono，Web Audio 攒够 2 s 即起播——首声 ≈2–3 s；整段 WAV 通道要
// 等合成完 3.4–9.7 s）。扬声器出声之前的任何流式失败——provider 不支持（404）、
// 首块前失败（502，含旧版 bridge 没有流式端点的混部形态）、格式头不是本播放器
// 认识的形态（或跨域未暴露）、读流出错、无 Web Audio——一律回落整段
// POST /api/v1/voice/synthesize → WAV → HTMLAudioElement（原 M14-250 通道，契约
// 不变）。出声之后的中断如实 reject：绝不把未完成的播报假装成功（流尾的结束标记
// 是「播完」的唯一凭据——服务端流开始后失败时不写它）。
//
// 两条分支共用同一条完成语义：真实播放完成才 resolve（WAV 的 ended 事件 /
// 流的末尾标记 onended），与被替换的浏览器 speechSynthesis speakUtterance
// 「真实完成才发读题事件」契约（M14-249）一致。本模块是纯 IO 设备：不解析文本、
// 不判定语音质量、不推演任何会话状态；provider/fallback 经 X-Voice-Provider/
// X-Voice-Fallback 响应头透出（服务端 local 未配置引擎时降级 tone 替身——照播
// 不谎报，降级事实由 UI 经 providers 视图另行透出）。失败（网络/4xx/5xx/空音频/
// 播放错误/自动播放策略/出声后流中断）如实 reject。与 Android M12-03 announce
// 链同构。
import { API_BASE, ApiError, LOGIN_PATH } from "./api";
import { playPcmStream, type PcmStreamPlayer, StreamNotStartedError } from "./pcm-stream-player";

const SYNTHESIZE_PATH = "/api/v1/voice/synthesize";
const SYNTHESIZE_STREAM_PATH = "/api/v1/voice/synthesize/stream";
/** 流式端点的线格式（services/api/app/api/routes/voice.py 的 TTS_STREAM_FORMAT） */
const STREAM_FORMAT = "pcm_s16le";
const STREAM_CHANNELS = "1";
/** 流式响应体的结束标记（services/api/app/voice/providers.py 的 TTS_STREAM_END_MARKER）：
 *  最后一个块不是音频。服务端在流开始后失败时不写它——播放器只有看到标记才把朗读
 *  记为完成，否则如实失败，不把截断的音频当作完整播报。 */
const STREAM_END_MARKER = new TextEncoder().encode("AIOS_TTS_END");
/** AudioContext.createBuffer 接受的采样率范围；头缺席/越界 = 不认识的形态 */
const STREAM_SAMPLE_RATE_RANGE: readonly [number, number] = [8000, 96000];

/** 服务端合成结果：音频字节 + 通道身份（headers 原样透出，不猜）。 */
export type ServerTtsAudio = {
  audio: ArrayBuffer;
  provider: string;
  fallback: boolean;
};

/** 文本 → 服务端 WAV。错误映射与 api.ts request() 同语义（401 跳登录、
 *  非 2xx → ApiError 携服务端 detail）；仅响应体是音频字节而非 JSON。 */
export async function synthesizeSpeech(text: string): Promise<ServerTtsAudio> {
  const response = await fetch(`${API_BASE}${SYNTHESIZE_PATH}`, {
    method: "POST",
    credentials: "include",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ text }),
    cache: "no-store",
  });
  if (!response.ok) {
    // M9-02/M9-03：与 request() 同语义——401 引导登录（整页跳转清空状态）
    if (
      response.status === 401 &&
      typeof window !== "undefined" &&
      !window.location.pathname.startsWith(LOGIN_PATH)
    ) {
      window.location.href = new URL(LOGIN_PATH, window.location.origin).href;
    }
    const detail = await response.json().catch(() => ({ detail: response.statusText }));
    const message = typeof detail.detail === "string" ? detail.detail : "服务端语音合成失败";
    throw new ApiError(message, response.status);
  }
  const audio = await response.arrayBuffer();
  if (audio.byteLength === 0) {
    // 服务端契约保证 RIFF/WAV 非空（M10-13）；空字节 = 异常响应，不冒充可播放
    throw new Error("服务端语音合成返回空音频");
  }
  return {
    audio,
    provider: response.headers.get("X-Voice-Provider") ?? "unknown",
    fallback: response.headers.get("X-Voice-Fallback") === "1",
  };
}

/** 流式响应头 → 本播放器能播的形态；不是（或头未被跨域暴露）→ null。 */
function readStreamFormat(headers: Headers): { sampleRate: number } | null {
  if (headers.get("X-Audio-Format") !== STREAM_FORMAT) return null;
  if (headers.get("X-Audio-Channels") !== STREAM_CHANNELS) return null;
  const sampleRate = Number(headers.get("X-Audio-Sample-Rate"));
  const [lowest, highest] = STREAM_SAMPLE_RATE_RANGE;
  if (!Number.isInteger(sampleRate) || sampleRate < lowest || sampleRate > highest) return null;
  return { sampleRate };
}

/** 一次进行中的朗读（WAV 播放或流式请求+播放）。同一时刻至多一个：新朗读开始时
 *  先放弃上一个（stop），stopServerTtsPlayback 收尾时同样。被放弃的朗读其
 *  promise 不再结算——对应的读题回执事件链被放弃，不谎报完成。 */
type Session = {
  stopped: boolean;
  stop: () => void;
};

// 模块级当前朗读占用：供 stopServerTtsPlayback 收尾停止（对应浏览器时代的
// speechSynthesis.cancel）。
let currentSession: Session | null = null;

/** 被放弃的朗读永不结算：调用方正离场，不触发任何后续状态更新或读题回执事件。 */
const NEVER: Promise<never> = new Promise(() => undefined);

/** 停止当前服务端 TTS（收尾/离场清理，或新朗读开始时放弃上一段）：中断进行中
 *  的流式请求、暂停播放元素并回收 URL。未决的朗读 promise 不再结算。幂等。 */
export function stopServerTtsPlayback(): void {
  const session = currentSession;
  currentSession = null;
  if (session === null) return;
  session.stopped = true;
  session.stop();
}

/** 朗读选项。 */
export type SpeakOptions = {
  /** 扬声器开始出声的时刻（流式：首块排期；整段：<audio> 调用 play()）——UI 据此
   *  把「正在准备语音」切到「朗读中」。纯通知，每段至多一次，不改变完成语义。 */
  onStarted?: () => void;
};

/** 播放一段 WAV：ended 才 resolve；error 事件 / play() 拒绝 → reject；
 *  object URL 无论成败恒回收。新播放开始时先停止上一段未完成播放
 *  （与 speechSynthesis.cancel 同语义——被切断的旧 promise 不再结算，
 *  对应的读题回执事件链被放弃，不谎报完成）。 */
export function playWavAudio(audio: ArrayBuffer, onStarted?: () => void): Promise<void> {
  return new Promise<void>((resolve, reject) => {
    if (typeof window === "undefined" || typeof Audio === "undefined") {
      reject(new Error("当前环境不支持音频播放"));
      return;
    }
    stopServerTtsPlayback(); // 切断上一段未完成播放（若有）
    const blob = new Blob([audio], { type: "audio/wav" });
    const url = URL.createObjectURL(blob);
    const element = new Audio(url);
    const revoke = () => URL.revokeObjectURL(url);
    const session: Session = {
      stopped: false,
      stop: () => {
        try {
          element.pause();
        } finally {
          revoke();
        }
      },
    };
    currentSession = session;
    let settled = false;
    const release = () => {
      if (currentSession === session) currentSession = null;
      revoke();
    };
    element.addEventListener("ended", () => {
      if (settled) return;
      settled = true;
      release();
      resolve();
    });
    element.addEventListener("error", () => {
      if (settled) return;
      settled = true;
      release();
      reject(new Error("音频播放失败"));
    });
    onStarted?.();
    void Promise.resolve(element.play()).catch(() => {
      // 自动播放策略/解码失败等 play() 拒绝：如实失败，不假装播完
      if (settled) return;
      settled = true;
      release();
      reject(new Error("音频播放失败"));
    });
  });
}

/** 单段朗读（服务端通道，流式优先）：合成 → 播放，播放真实完成才 resolve。
 *  voice-studio speakPhase 直连本函数（R1：零客户端 tts 埋点——不发任何
 *  /voice/trace 请求；tts 时延由服务端 /synthesize[/stream] 自动埋点权威记录）。
 *  最新一次调用胜出：开始时放弃上一段进行中的朗读。 */
export async function speakWithServerTts(text: string, options: SpeakOptions = {}): Promise<void> {
  stopServerTtsPlayback();
  const controller = new AbortController();
  let player: PcmStreamPlayer | null = null;
  const session: Session = {
    stopped: false,
    stop: () => {
      controller.abort();
      player?.stop();
    },
  };
  currentSession = session;

  // 回落整段 WAV：权威错误（401 跳登录、4xx/5xx detail）由 synthesizeSpeech 抛出。
  // 会话保持登记到 playWavAudio 接手为止——合成期间被放弃（stopped）就不再播出。
  const fallbackToWav = async (): Promise<void> => {
    try {
      const { audio } = await synthesizeSpeech(text);
      if (session.stopped) return NEVER;
      await playWavAudio(audio, options.onStarted); // 内部先 stopServerTtsPlayback()（停掉本会话的残留句柄）再登记自己
    } catch (error) {
      if (currentSession === session) currentSession = null;
      throw error;
    }
  };

  let response: Response | null = null;
  try {
    response = await fetch(`${API_BASE}${SYNTHESIZE_STREAM_PATH}`, {
      method: "POST",
      credentials: "include",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text }),
      cache: "no-store",
      signal: controller.signal,
    });
  } catch {
    // 网络错误 / 被放弃（abort）：前者回落整段，后者永不结算
    response = null;
  }
  if (session.stopped) {
    void response?.body?.cancel().catch(() => undefined);
    return NEVER;
  }
  const format = response !== null && response.ok ? readStreamFormat(response.headers) : null;
  if (response === null || format === null) {
    // 非 2xx（404 provider 不支持 / 502 首块前失败 / 401 / 422）或形态不认识：
    // 整段通道给出权威结论——扬声器还没出声，回落没有副作用
    void response?.body?.cancel().catch(() => undefined);
    return fallbackToWav();
  }

  let played = false;
  try {
    player = playPcmStream(response, format.sampleRate, { endMarker: STREAM_END_MARKER, onStarted: options.onStarted });
    await player.done;
    played = true;
  } catch (error) {
    // 出声后中断（非 StreamNotStartedError）：已经读了一半，如实失败、不回落
    if (!(error instanceof StreamNotStartedError)) {
      if (currentSession === session) currentSession = null;
      throw error;
    }
  }
  if (played) {
    if (currentSession === session) currentSession = null;
    return;
  }
  return fallbackToWav();
}
