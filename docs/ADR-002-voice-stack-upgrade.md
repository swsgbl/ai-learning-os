# ADR-002: TTS/STT 升级——在原有适配器架构上升级，不以 VoiceStudio 整体替换

## 决策

在现有架构（FastAPI provider 适配器 + 本机 CosyVoice/FunASR 引擎 + LiveKit 传输）上升级，
**不**部署 VoiceStudio 承接全部 TTS/STT。本轮落地：

1. 流式 TTS：CosyVoice 桥接新增 `POST /v1/audio/speech/stream`（token 级流式，逐块 PCM16）；
   主 API 新增 `POST /api/v1/voice/synthesize/stream`；整段 WAV 契约不变。
2. 两项流式修正（只动本进程引擎句柄，不改第三方文件）：每请求复位上游块长、缓存提示音特征。
3. 加载后预热（首轮内核编译/缓存建立不再落在第一个用户请求上）。
4. 修复一个使本机语音栈长期离线的生产故障（WSL 实例空闲关停），见 ADR-003。
5. 迭代 2（同日）：Web 端渐进播放落地，并据此把桥接块长定为恒定 2 s、流尾加结束标记
   ——见「渐进播放（迭代 2）」。

STT 本轮只测基线、不换引擎；候选与判据见「后续」。

## 原因

1. **瓶颈在用法，不在模型。** 已部署的 Fun-CosyVoice3-0.5B 本身支持 token 级流式
   （`tts(stream=True)`），而桥接用 `stream=False` 整段合成、整段返回；实测整段延迟随音频
   时长线性增长（30 字 3.4 s、92 字 9.7 s）。换成任何别的网关都不会自动修这个问题。
2. **VoiceStudio 的许可证不适合直接承接生产。** 代码 AGPL-3.0（另售商业授权）；部分引擎权重
   为 CC-BY-NC（非商用）；默认引擎 OmniVoice 的 GGUF 依赖同样需要逐引擎核查许可。
3. **VoiceStudio 没有可核的性能证据。** `docs/benchmarks.md` 的 RTF 表写的是
   `_none yet — contribute yours below_`；版本 0.5.9-beta，核心贡献者约 2 人。
4. **它能给的，我们已经有的部分占多数。** 它的 ASR 引擎列表包含 FunASR（SenseVoice）、
   sherpa-onnx、faster-whisper；TTS 的 CosyVoice 路径是 GGUF 量化版。真正新增的是流式
   端点与多引擎管理——而流式端点正是我们在自己的适配器上两处改动就拿到的东西。
5. **我们的适配器边界本来就干净**（`services/api/app/voice/providers.py` 的 Protocol +
   `routing.py` 三模式）：加一种能力是增量改动，不需要换地基。

实测（`docs/evidence/voice-upgrade-2026-12/README.md`）：首字节 短 3.38→1.65 s、中
7.48→1.48 s、长 9.69→1.34 s；修正前首块 3.1–3.4 s。

## 渐进播放（迭代 2）：块长、抖动缓冲、完整性、回落

「首块到达即可播放」只对短句成立。逐次读记录到达时刻后（`voice_latency_bench.py
--cadence`），音频成爆发块到达；上游缺省块长每块翻倍（1.36 → 2 → 4 → 4 s），4 s 的
块要 2.0–2.6 s 才产出，长文本要 0.31–0.60 s 的起播提前量才不断续（证据 §7.1）。四个决定：

1. **桥接块长定为恒定 2 s**（`STREAM_HOP_TOKENS` = `STREAM_MAX_HOP_TOKENS` = 50，只写
   本进程引擎句柄）。实测每个 2 s 块 1.0–1.9 s 产出、全程领先播放期限（不断续所需提前量
   为 0，最薄余量 85 ms）；总时长与翻倍方案持平（12 s 音频 8.1 s vs 7.7–9.3 s，38 s 音频
   RTF 0.70）；首块 2.36 s 到达（1.4–2.0 s）即可起播；块边界样本跳变 ≤ 块内斜率 99.9
   分位的 0.22 倍，无爆音（证据 §7.2）。首声 ≈ 首块到达 + 80 ms = 1.5–2.0 s。
   不钉 1 s 块：flow 每块从头重算整段，块越小总开销越大，长文本反而会落后于播放。
2. **播放器抖动缓冲与排期**（`apps/web/src/lib/pcm-stream-player.ts`）：攒够 2 s 音频
   （或流结束）才起播——对上游缺省块长（首块 1.36 s，攒到第二块 ≈2.9 s）与恒定 2 s 块
   （首块即满足）都成立，不依赖服务端节奏；起播后每块一个 `AudioBufferSourceNode`，
   `start(when)` 按采样首尾相接，走音频时钟（后台标签页定时器节流不影响）；迟到的块
   排在「现在」。末尾挂 1 帧静音 source，其 `onended` 才算真实播完（与 WAV 的 `ended`
   同一契约）。
3. **完整性靠流尾结束标记，不靠连接中断**：`/synthesize/stream` 正常结束的最后一个块是
   `TTS_STREAM_END_MARKER`（`AIOS_TTS_END`），流开始后失败则不写。播放器尾部始终暂存
   「可能是标记」的最后一小段，只有流以标记收尾才 resolve，否则 reject「语音流中断」。
   不用「抛异常断开连接」：Starlette 0.48 的 `BaseHTTPMiddleware`（request-id 中间件）
   会把内层流的异常退出补成干净结束，代理层亦然——实测如此，连接中断在这个技术栈上
   不是可靠信号。
4. **回落规则**（`apps/web/src/lib/server-tts.ts`）：扬声器出声之前的任何流式失败——
   provider 不支持（404）、首块前 502（含旧版 bridge 没有流式端点的混部形态）、格式头
   不认识或跨域未暴露、网络错误、空流——一律回落整段 `/synthesize` → WAV → `<audio>`
   （M14-250 原通道，契约不变；权威错误由整段通道给出）。出声之后的中断如实 reject，
   不重播、不谎报完成。**最新一次朗读胜出**：新的朗读放弃上一段进行中的流（abort 请求、
   停已排期音频），被放弃的 promise 不再结算。

配套：流式响应带 `X-Accel-Buffering: no`（nginx 缺省缓冲上游响应）；CORS 显式暴露
`X-Audio-*` 与 `X-Voice-*` 头（Web 与 API 跨源时——本地开发就是——否则客户端读不到
格式头，渐进播放会静默退回整段）。`/health` 响应体形状不动（回归锁），生效块长打在
启动日志里。

## 评估过但不采用的路径

- **VoiceStudio 作为旁路 sidecar（只当 provider）**：技术上可行（OpenAI 兼容流式 API），
  但要同时承担 AGPL 服务、一份 ~4 GB 的模型副本与现有引擎争 16 GB 显存、一个 beta 项目的
  运维面——换取的是我们已经自己拿到了的流式能力。保留为日后 A/B 新引擎的沙盒选项。
- **只借它的引擎**（sherpa-onnx 流式 zipformer 等）：这是 STT 下一步的候选之一，按 ADR 的
  「实测驱动」逐个评估，不整体引入。
- **TF32 矩阵加速**：实测无稳定收益，不启用。
- **fp16 推理**：未评估音质，不在未试听的情况下上生产。

## 后果

- 立即得到：流式端点、预热、上游块长缺陷的规避；首个用户请求不再承担 25 s 冷启动。
- 首包仍约 1.4–2.0 s：构成是语言模型首 token 0.4–0.5 s + 首块语音 token 0.6–1.3 s +
  声学模型 0.2–0.3 s。再往下要更快的语言模型解码（官方 vLLM 后端）——独立决策。
- 流式总时长比整段多 0.3–1.0 s（块更小、声学模型多跑几次）；按「首字节即可播放」这是
  净收益，但对只看总时长的调用方（如离线批量合成）仍应使用整段端点。
- Web 端（#519）与 App 端（v0.5.4）均已渐进播放；鸿蒙端**没有任何朗读播放**——不调用
  `/synthesize` 与 `/synthesize/stream`，题面以文字显示，语音考试页只做录音→转写——服务端契约
  （含结束标记）已就位。（2026-12-03 更正：此前写的「仍是整段 WAV」不准确，当时没有核对代码。）
- **客户端停止路径的线程约束**（App 端真机实测的教训）：打断/暂停/离开页面从主线程发出，
  停止只能在调用线程上做内存写与断开连接（OkHttp：`Call.cancel()`）；`ResponseBody.close()`
  会先在调用线程读 socket 丢弃残余数据，在 Android 上即 `NetworkOnMainThreadException`
  闪退（v0.5.3 因此未对外发布）。鸿蒙端接入时是同一条约束。
- 流式线格式不再是纯 PCM：最后一个块是结束标记。只认 PCM 的调用方要么自行剥掉末尾
  12 字节，要么用整段端点。

## 后续（按预期收益排序）

1. **鸿蒙端朗读播放**：Web（#519）与 Android（v0.5.4）已落地；鸿蒙端没有朗读链路，是从零做
   （分块读流 + AudioRenderer 渐进写），按同一套契约（流式端点 + 结束标记 + 出声前回落 + 停止
   只断连接不读残余）接入。动手的前提：有可连的目标（`hdc list targets` 非空——KaihongOS
   虚拟机或 DevEco 模拟器；2026-12-03 两者都未开）。能验证的是 hilog / 界面转储 / 截图；
   听感与卡顿时机没有工具可量。
2. **STT**（当前 SenseVoiceSmall CPU，RTF≈0.2，5.6 s 音频 1.19 s）：
   - GPU 推理：需给生产 venv 换 CUDA 版 PyTorch（约 3 GB）并验证 FunASR 兼容；
   - 流式部分转写：sherpa-onnx 中英流式 zipformer（Apache-2.0，CPU 可跑）或 Qwen3-ASR
     （需 vLLM）；用于说话中出字，最终判定仍走 SenseVoice；
   - 判据：字错率不劣于现状 + 首字延迟 < 0.5 s，先 A/B 再切换。
3. **语言模型解码提速**（42–46 token/s，RTF≈0.5 的主因）：vLLM 后端或 fp16（先做音质评估）。
4. 服务端 VAD（silero-vad，MIT）做端点检测与静音裁剪，缩短送入 ASR 的音频。
