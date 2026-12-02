# ADR-002: TTS/STT 升级——在原有适配器架构上升级，不以 VoiceStudio 整体替换

## 决策

在现有架构（FastAPI provider 适配器 + 本机 CosyVoice/FunASR 引擎 + LiveKit 传输）上升级，
**不**部署 VoiceStudio 承接全部 TTS/STT。本轮落地：

1. 流式 TTS：CosyVoice 桥接新增 `POST /v1/audio/speech/stream`（token 级流式，逐块 PCM16）；
   主 API 新增 `POST /api/v1/voice/synthesize/stream`；整段 WAV 契约不变。
2. 两项流式修正（只动本进程引擎句柄，不改第三方文件）：每请求复位上游块长、缓存提示音特征。
3. 加载后预热（首轮内核编译/缓存建立不再落在第一个用户请求上）。
4. 修复一个使本机语音栈长期离线的生产故障（WSL 实例空闲关停），见 ADR-003。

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
- 首包仍约 1.4–1.65 s：构成是语言模型首 token 0.4–0.5 s + 41 个语音 token 约 1.0 s + 声学
  模型 0.2–0.3 s。再往下要更快的语言模型解码（官方 vLLM 后端）——独立决策。
- 流式总时长比整段多 0.3–1.0 s（块更小、声学模型多跑几次）；按「首字节即可播放」这是
  净收益，但对只看总时长的调用方（如离线批量合成）仍应使用整段端点。
- Web/App 端尚未改为渐进播放——服务端就位，客户端是下一步（需要浏览器流程验证）。

## 后续（按预期收益排序）

1. **Web 渐进播放**：`server-tts.ts` 改为读流式端点、Web Audio 逐块调度；不支持流式的
   provider 自动回落整段。这是用户真正感知到首包收益的一步。
2. **STT**（当前 SenseVoiceSmall CPU，RTF≈0.2，5.6 s 音频 1.19 s）：
   - GPU 推理：需给生产 venv 换 CUDA 版 PyTorch（约 3 GB）并验证 FunASR 兼容；
   - 流式部分转写：sherpa-onnx 中英流式 zipformer（Apache-2.0，CPU 可跑）或 Qwen3-ASR
     （需 vLLM）；用于说话中出字，最终判定仍走 SenseVoice；
   - 判据：字错率不劣于现状 + 首字延迟 < 0.5 s，先 A/B 再切换。
3. **语言模型解码提速**（42–46 token/s，RTF≈0.5 的主因）：vLLM 后端或 fp16（先做音质评估）。
4. 服务端 VAD（silero-vad，MIT）做端点检测与静音裁剪，缩短送入 ASR 的音频。
