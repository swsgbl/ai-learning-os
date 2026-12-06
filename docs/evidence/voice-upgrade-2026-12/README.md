# 语音栈升级实测证据（2026-12-02 独立复核）

> 本机（RTX 5070 Ti 16 GB / WSL 3.0.5 / CosyVoice @074ca6d / Fun-CosyVoice3-0.5B-2512）
> 实测。方法：WSL 内用标准库 urllib 对 127.0.0.1 端点计时，预热一次后取 4 次中位数；
> 升级后的桥接跑在临时端口 18011，基线取自生产桥接 8011。原始数字见
> `measurements.json`。决策见 `docs/ADR-002-voice-stack-upgrade.md`。
> 2026-12-06 补：STT 引擎对比评估（Fun-ASR-Nano GPU vs SenseVoice CPU）见 §10；
> §2 表里 ASR 两列当时测错了模型，更正也在 §10。

## 1. 先修的是一个生产故障：本机语音栈一直没在运行

| 观察 | 证据 |
|---|---|
| `aios-cosyvoice` / `aios-funasr` 每次查看都是「几秒前刚启动」、进程号很小、8010/8011 从不监听 | `systemctl status` 的 ActiveEnterTimestamp 在 09:52 / 09:54 / 10:00 各出现一次 |
| Ubuntu 实例在两次命令之间被 WSL 关停 | `wsl -l -v` 在拉起后 50 秒内回到 Stopped（虚拟机与 docker-desktop 一直 Running） |
| 根因：WSL 2.5+ 的 `general.instanceIdleTimeout`，默认 **15 s**，只跑 systemd 服务的实例被判为空闲 | microsoft/WSL `src/windows/common/WslCoreConfig.h`：`int InstanceIdleTimeout = (15 * 1000);` |
| `.wslconfig` 已有的 `vmIdleTimeout=-1` 只管虚拟机 | 用户 `.wslconfig`（已备份后追加 `[general] instanceIdleTimeout=2147483647`） |
| 两个服务从 `/mnt/d` 加载需要约 **5.6 分钟**，远超 15 秒，所以永远加载不完 | 保活后：10:04:12 启动 → 约 10:09:50 两个健康检查 200 |

受控验证：无附着进程 → 50 秒内 Stopped；挂一个常驻 `wsl.exe -d Ubuntu --exec sleep infinity`
→ 75 秒后仍 Running，服务存活并加载完成。此后生产语音栈恢复在线（8010/8011 = 200）。

## 2. 基线（生产桥接，整段 WAV；SenseVoiceSmall CPU）

| 文本 | 字数 | 音频 | TTS 整段延迟（中位） | RTF | ASR 延迟 | ASR RTF |
|---|---|---|---|---|---|---|
| 短（一道选择题） | 30 | 6.40 s | **3431 ms** | 0.54 | 1185 ms（5.6 s 音频） | 0.21 |
| 中 | 65 | 16.12 s | **7368 ms** | 0.46 | 2815 ms（13.0 s） | 0.22 |
| 长 | 92 | 16.08 s | **9345 ms** | 0.58 | 3315 ms（17.9 s） | 0.18 |

**更正（2026-12-06）：上表 ASR 两列测的不是 SenseVoice。** 当时基准工具的转写请求不带 `model`，
服务端一律按 Fun-ASR-Nano 处理（§10.3），所以那三个数字是 Fun-ASR-Nano 跑在 CPU 上的速度
（今天实测它的 RTF 也是 0.2 左右）。SenseVoice 的真实数字是 176 / 332 / 393 ms（RTF 0.02–0.03），
快 7–8 倍——见 §10.1。TTS 各列不受影响（合成请求一直显式带模型）。

结论：TTS 延迟随音频时长线性增长（用户等整段合成完）；文档里的公网 p50 3.17 s 与本机
稳态 3.4 s 一致——瓶颈在合成路径，不在网络。

## 3. 分段计时：首包慢在哪里

| 阶段 | 实测 |
|---|---|
| 文本正则化 | 0 ms |
| 提示音特征提取（每个请求重算，与文本无关） | 418–638 ms |
| 语言模型出语音 token | 42–46 token/s；第 30 个 token 约 1.0 s |
| 首个音频块 | **3157 ms，长 4.36 s**（设计应为约 25 token ≈ 1 s） |

根因（所钉 commit 的 `CosyVoice2Model.tts()`）：`self.token_hop_len` 存成实例属性，每产出
一块翻倍（25→50→100），**新请求开头不复位**——预热之后每个请求的首块都要攒 ~116 token
（≈4.6 s 音频）。实测预热后 `token_hop_len == 100`（设计值 25）。整段路径（`stream=False`）
不受影响，所以此前没人发现。

## 4. 两项修正的对照（首块到达时间）

| 配置 | 短句 | 中句 |
|---|---|---|
| A 现状（块长卡在 100 + 重算提示音） | 3370 ms | 2886 ms |
| B 每请求复位块长 | 1883 ms | 1769 ms |
| **C = B + 缓存提示音特征** | **1446 ms** | **1645 ms** |
| D = C + TF32 矩阵加速 | 1868 ms | 1426 ms（无稳定收益，未启用） |

两项修正都只在本进程的引擎句柄上操作，不改任何第三方文件；TF32 不启用。

## 5. 端到端（最终版桥接，HTTP，真实模型，稳态）

| 文本 | 整段 WAV（现状） | 流式首字节 | 改善 | 流式总时长 |
|---|---|---|---|---|
| 短 | 3377 ms | **1649 ms** | 2.0× | 4405 ms |
| 中 | 7482 ms | **1476 ms** | 5.1× | 8720 ms |
| 长 | 9685 ms | **1343 ms** | 7.2× | 10398 ms |

首字节不再随文本长度增长。总时长略增 0.3–1.0 s（小块多跑几次声学模型）；流式产出约为
播放速度的 1.7 倍，首块一到即可连续播放。

预热：首次冷启动 25.6 s（此前砸在第一个用户请求上），页面缓存后重载 10.1 s；预热产出
首块 0.92 s 音频。ready 之后第一个请求不再承担冷启动。

## 6. 未做 / 边界

- App 端与 Web 端均已渐进播放（Web 见 §7–8，App 见 §9）；鸿蒙端没有朗读播放（2026-12-03
  更正：此前写的「仍是整段 WAV」不准确——它不调用任何合成端点，题面以文字显示）。
- ASR 未升级：运行时是 CPU 版 PyTorch（2.14.0+cpu）。候选见 ADR §后续。
  观察（单次，未做受控复现）：生产 funasr-server 闲置约一小时后的第一个请求耗时约 11 s
  （稳态 1.2 s）——ASR 侧同样存在冷启动，TTS 的预热思路应同样适用。
  （2026-12-06 更正：「稳态 1.2 s」是 Fun-ASR-Nano 跑在 CPU 上的速度——当时单元预加载的是它，
  基准工具的请求又不带 `model`（§10.3）；SenseVoice 的稳态是 0.15–0.4 s。11 s 的首请求之后
  没有再复现，原因未查明。SenseVoice 的预热已于 12-03 落地，见 `asr-cold-start-2026-12/README.md`；
  引擎对比见 §10。）
- 剩余首包的构成：语言模型首 token 约 0.4–0.5 s + 首块语音 token 约 1.0–1.4 s + 声学
  模型约 0.2–0.3 s。再往下需要更快的语言模型推理（vLLM 后端）或 fp16（音质未评估）。
- 总合成速度 RTF≈0.5–0.6 对这颗 GPU 偏慢，瓶颈在语言模型解码（42–46 token/s）。
- 复现命令（WSL 内，仓库根）：`python3 tools/voice/voice_latency_bench.py --json`；
  旧版 bridge（无 /stream）加 `--no-stream`；到达节奏加 `--cadence`（见 §7）。

## 7. 渐进播放的三个决策依据：块到达节奏、块长、边界连续性（真实模型）

§5 的「首块到达即可连续播放」只对短句成立。逐次读记录到达时刻后（`--cadence`），
音频是成**爆发块**到达的，边到边播是否断续取决于每个块到达时前一块是否还没播完。

**required_lead_ms** = max(第 k 块到达 − 首块到达 − 前面各块总时长)：正值 = 不提前
起播就会断续这么多；负值 = 不提前起播也有这么多余量。

### 7.1 上游缺省块长（25 → 50 → 100，每请求复位；生产 bridge 8011，每档 8 次）

| 文本 | 爆发块（秒） | required_lead 中位 / 最大 | 4 秒块的产出耗时 |
|---|---|---|---|
| 短 | 1.36 → 尾 | −856 / −85 ms | — |
| 中 | 1.36 → 2.0 → 尾 | **+36 / +200 ms** | — |
| 长 | 1.36 → 2.0 → 4.0 → 4.0 | **+309 / +604 ms** | 2.0–2.6 s（8 轮 1.95–2.63） |

长文本要 0.3–0.6 s 的起播提前量才不断续；首块只带 1.36 s 音频，起播提前量直接叠加
到首声延迟上。根因是上游每产出一块把块长翻倍（`min(上限, 块长×2)`）——flow 每块从头
重算整段，块越长总开销越小，但 4 s 的块要 2.0–2.6 s 才产出，追不上播放。

### 7.2 恒定 2 s 块（首块 = 上限 = 50 token；临时实例 18011，每档 6 次）

| 文本 | 音频 | 首块到达 | 总时长 | 爆发块（秒） | required_lead 最大 |
|---|---|---|---|---|---|
| 短 | 2.3 s | 1430 ms | 1430 ms | 2.36（整句） | −85 ms |
| 中 | 6.3 s | 1910 ms | 4020 ms | 2.36 → 2.0 → 2.0 | −85 ms |
| 长 | 12.0 s | 1810 ms | 8060 ms | 2.36 → 2.0 × 4 | −85 ms |
| 超长 | 38.6 s | 1990 ms | 27030 ms | 2.36 → 2.0 × … | −85 ms |

- 每个 2 s 块 1.0–1.9 s 产出（句界处最长），全程领先播放期限：**无需任何起播提前量**，
  首块 2.36 s 到达即可起播。
- 总时长与翻倍方案持平（长 8.06 s vs 7.7–9.3 s；超长 RTF 0.70），首块到达略晚
  （1.8–2.0 s vs 1.4–1.7 s），但可起播时刻更早：**首声 ≈ 首块到达 + 80 ms**，
  短/中/长 = 1.5 / 2.0 / 1.9 s（整段 WAV 通道 3.4 / 7.5 / 9.7 s）。
- 边界连续性（numpy，3 句共 8 个块边界）：边界处样本跳变最大是块内相邻样本差 99.9
  分位的 **0.22 倍**，两侧能量/过零率连续——小块没有引入爆音或拼接缝。

方法：bridge 临时实例（`COSYVOICE_BRIDGE_STREAM_HOP_TOKENS` / `_MAX_HOP_TOKENS`）
与生产实例共存于同一 GPU、两者均空闲；httpx `iter_bytes` 记录每次读的到达时刻，
同一时刻（< 2 ms）的读合并为一个爆发块。§7.2 用的四档文本（与基准工具缺省的 SQL
题干不同，复现时经 `--text` 传入）：

| 档 | 文本 |
|---|---|
| 短 | 第 1 题，共 3 题。 |
| 中 | 请用一句话说明间隔重复为什么比集中复习更利于长期记忆。 |
| 长 | 假设你在准备一场两周后的考试，手头有四十张卡片。请解释你会如何安排复习顺序，以及遇到总是记不住的卡片时应该怎么办。 |
| 超长 | 假设你正在为一门持续十六周的课程设计复习计划。请先说明你会如何把四十张卡片分成若干组，再解释每一组应该在什么时间点复习、复习几次，以及当你发现某些卡片总是记不住时会怎样调整顺序。接着请比较两种做法的差别：一种是把所有复习集中在考试前一晚，另一种是把复习分散到两周里。最后请给出一个你可以从明天开始执行的具体安排，并说明你会用什么信号判断这个安排是否有效。 |

复现（仓库根，WSL 或 Windows；`--cadence` 即本节的到达节奏测量，`--json` 入档）：

```bash
python3 tools/voice/voice_latency_bench.py --tts http://127.0.0.1:8011/v1 --asr "" --cadence --runs 6 --json
python3 tools/voice/voice_latency_bench.py --asr "" --cadence --runs 6 --text "short=第 1 题，共 3 题。" --text "xlong=…"
```

入库工具在生产 bridge 上的同口径测量见 `measurements.json` 的
`stream_cadence_hop_decision`（`upstream_default_…` = #519 部署前，
`constant_2s_hop_50_50_production_like_for_like` = 部署后）。

### 7.3 同口径对照（入库工具，生产 bridge 8011，#519 部署前后，每档 6 次）

| 文本（工具缺省 SQL 题干） | 块长 | 首块到达 | required_lead 中位 / 最大 | 爆发块（秒） |
|---|---|---|---|---|
| 短 30 字（7.2 s 音频） | 上游缺省 25→100 | 1756 ms | +100 / +138 ms | 1.36 → 2.0 → 2.36 |
| | **恒定 2 s** | 1904 ms | **−1146 / −938 ms** | 2.36 → 2.0 → 1.96 |
| 中 65 字（13.6 s） | 上游缺省 | 1527 ms | +301 / **+1283 ms** | 1.36 → 1.36 → 0.64 → 4.0 → 4.0 → 1.24 |
| | **恒定 2 s** | 1887 ms | **−1138 / −1081 ms** | 2.36 → 2.0 ×6 → 0.48 |
| 长 92 字（18.2 s） | 上游缺省 | 1612 ms | +296 / +546 ms | 1.36 → 2.0 → 4.0 → 4.0 → 0.64 → 1.36 → 2.0 → 0.92 |
| | **恒定 2 s** | 2019 ms | **−932 / −840 ms** | 2.36 → 2.0 ×4 → 0.56 → 2.36 → 2.0 → 0.76 |

- 恒定 2 s 块下三档都不需要任何起播提前量（余量 ≥ 840 ms）；上游缺省在中/长文本上要
  0.55–1.28 s 才不断续。
- 首块到达晚 130–400 ms，但首块 2.36 s 已满足 2 s 起播阈值 → **首声 ≈ 首块到达 +
  80 ms**（上游缺省的首块只有 1.36 s，要等第二块）。整段 WAV 通道对照：3733 / 7185 /
  9051 ms。
- 公网路径实测（`https://ndtool.cn/aios`，登录态，一句 5.0 s 音频）：首字节 2375 ms
  （含公网往返），音频分三簇到达——nginx 未缓冲上游响应。

落地：桥接缺省改为恒定 2 s 块（`STREAM_HOP_TOKENS` / `STREAM_MAX_HOP_TOKENS` = 50/50）；
Web 播放器攒够 2 s（或流结束）起播、按采样精确排期、以流尾结束标记判定「播完」；
扬声器出声前的任何流式失败回落整段 WAV。决策全文见 `docs/ADR-002-voice-stack-upgrade.md`。

### 7.4 只缩短首块（25 token，之后仍恒定 2 s）：首包更早，但第二块赶不上首块播完（2026-12-03）

动机：想把首声压到 1.5 s 以内，又保住恒定 2 s 块在总时长上的优势。临时实例 8021
（`COSYVOICE_BRIDGE_STREAM_HOP_TOKENS=25`、`_MAX_HOP_TOKENS=50`，与生产 8011 并存于同一 GPU），
入库工具 `--runs 3 --cadence`，对照前后各测一次生产 8011 作基线；原始 JSON 在
`tts-first-block-ab-2026-12-03/`。

| 文本 | 首包到达：基线 A / 对照 / 基线 B | required_lead 中位 / 最大：基线 A ｜ 对照 ｜ 基线 B |
|---|---|---|
| 短 30 字 | 2269 / **1606** / 2004 ms | −1001/−791 ｜ **−6/+127** ｜ −1078/−964 ms |
| 中 65 字 | 2086 / **1646** / 1984 ms | −788/−779 ｜ **+154/+165** ｜ −918/−908 ms |
| 长 92 字 | 2134 / **1459** / 2022 ms | −939/−899 ｜ **+105/+243** ｜ −928/−891 ms |

- 首包早了 0.34–0.68 s，但首块只有 1.36 s，第二块要 1.35–1.53 s 才到：首块到达即播会欠载
  0.1–0.24 s（基线有 0.78–1.08 s 余量）。
- Web / App 播放器要攒够 2 s 才起播，所以听感上**没有任何提前**——仍要等第二块，起播反而比
  恒定 2 s 块的首块（本身 ≥ 2 s）更晚。
- 不采用。要再压首声，得让第二块更快产出（更快的 LM 解码，如 vLLM 后端），而不是调块长。

## 8. Web 渐进播放真实浏览器验收（Chrome 158，真实 bridge 语音，零数据库写入）

拓扑：本机起一个只服务本次验收的桩服务（127.0.0.1:8012）——登录 / 试卷 / VoiceSession
全部在进程内存里按契约形状模拟，**只有语音是真的**（复用 `LocalCosyVoiceTtsProvider`
直连生产 bridge 8011，线格式与 `voice.py` 的 `synthesize_stream` 一致）；Web 用仓库既有
的验收同源拓扑构建（`NEXT_PUBLIC_API_BASE_URL=""` + `AIOS_ACCEPTANCE_API_PROXY`，
`next start`），全程不碰主库。自动化 Chrome 显式
`--autoplay-policy=document-user-activation-required`；经 CDP 在页面里包一层
`fetch` / `AudioBufferSourceNode.start` / `HTMLMediaElement.play` 并逐帧采样 DOM 取时序。
原始截图：`web-browser-preparing.png` / `web-browser-speaking.png` /
`web-browser-autoplay-error.png` / `web-browser-forced-colors-focus.png`。

| 检查 | 实测 |
|---|---|
| 首题自动朗读（点击试卷 → 客户端路由） | 129 ms `start_reading` → 132 ms 发流式请求 → 150 ms「正在准备题面语音…」→ 2798 ms 首块排期（AudioContext `running`）→ 2807 ms「正在朗读题面…」→ **真实播完才**发 `question_read`（6973 ms）→ 选项段同理 → `options_read`（11607 ms）→ 指示器消失。0 页面错误、0 console error，未走 WAV 回落 |
| 首声延迟 | 当前生产块长（首块 1.36 s）下首声 2.88 s：攒够 2 s 要等第二块；恒定 2 s 块（§7.2）部署后首块即满足阈值，首声 ≈ 首块到达 + 80 ms |
| 布局稳定 | 入场动效结束后，题面 top 在准备 / 朗读 / 消失全程恒 240.0 px；作答切题零位移 |
| 「重复读题」按钮 | 朗读中 `aria-disabled="true"`，`disabled` 属性不出现，名称恒「重复读题」；鼠标连点 3 次只发 1 个请求，键盘 Enter ×3 同；焦点全程留在按钮上，读完后 `:focus-visible` 仍可见 |
| 出声后截断（流无结束标记） | 69686 ms「朗读中」→ 71670 ms 报「语音流中断」，指示器清空、按钮恢复，零 `question_read` |
| 流式 404 → 回落整段 WAV | 6 ms 内回落 `/synthesize`；WAV 到达即 `media.play`，「正在朗读题面…」与 `play()` 同一帧 |
| 直接刷新（无用户手势） | AudioContext `suspended` → 1.5 s 有界等待 → 回落 WAV → `play()` 以 `NotAllowedError` 拒绝 → 明确报「音频播放失败」。修复前 `resume()` 的 promise 挂起到用户点击为止，界面会永久停在「正在准备」 |
| 朗读失败后重试 | 状态框如实显示 `READING_QUESTION`，点一次「重复读题」即恢复（0 次 409）。修复前命令响应不回传，重试先撞 409 再重新对齐，要点两次 |
| 强制颜色模式 | `focus-visible:ring-2` + `outline-none` 的 box-shadow 焦点环被系统抹掉 → 退回 `outline: 2px solid CanvasText`，Button 与 Input 均可见 |
| 减少动效 | 指示器子树 0 个动画（静态图标 + 文字，不做持续动画） |

未覆盖：Safari / Firefox 的 Web Audio 与自动播放策略；移动端浏览器的首声延迟。

## 9. App 端真机验收（MGA-AL00 / Android 10，USB 调试，零数据库写入）

拓扑与 §8 同款：debug 包（独立包名 `com.ailearningos.app.debug`）的 API 地址指向
`http://127.0.0.1:8012/`，经 `adb reverse` 到本机桩服务（登录 / 试卷 / VoiceSession 在内存里
按契约模拟，**语音是真的**：生产 bridge 8011）。坐标用 `uiautomator dump` 取；服务端视角看
桩日志（带相对时间戳）；崩溃以 `logcat -b crash` 的 FATAL EXCEPTION 为准。掐点用设备侧
`sleep T; input tap`（`input` 自身有约 0.5–1 s 启动延迟），按下时刻以服务端收到对应命令为准。

### 9.1 真机发现并修复的缺陷（v0.5.4）：流式朗读中「停止」即闪退

| 项 | 证据 |
|---|---|
| 现象 | v0.5.3（versionCode 19）流式朗读进行中点「打断」→ 立即闪退 |
| 异常 | `android.os.NetworkOnMainThreadException`（crash 缓冲区 19:13:36，进程 `com.ailearningos.app.debug`）。完整栈：`android-barge-in-crash-v0.5.3.txt` |
| 调用链 | `VoiceScreenKt$PlaybackControls$…invoke` → `VoiceViewModel.bargeIn` → `stopPlayback` → `AndroidWavPlaybackEngine.stop` → `StreamPlaybackSession.requestStop` → `HttpPcmStreamSource.close` → `OkHttpCall$ExceptionCatchingResponseBody.close` → `Http1ExchangeCodec$ChunkedSource.close` → `Util.discard` → `Util.skipAll` → `SocketInputStream.read` → `StrictMode$AndroidBlockGuardPolicy.onNetwork` |
| 根因 | OkHttp 4.12 关闭未读完的 chunked 响应体时，先在**调用线程**读 socket 丢弃残余数据（`ChunkedSource.close` → `Util.discard`，上限 100 ms）。停止路径全部来自主线程（打断 / 暂停 / 重听 / 离开页面），而 `HttpPcmStreamSource.close()` 直接 `body.close()`。「200 但形态头不认识」的回落分支同样中招 |
| 为什么单测没拦住 | `NetworkOnMainThreadException` 是 Android StrictMode 的行为；JVM 单测里 `body.close()` 只是阻塞 ≤ 100 ms。#520 的单测只到 fake 源 |
| 修法 | 仓储持有 Retrofit `Call`（同步接口 + 可取消等待）；`close()` 只做 `Call.cancel()`（内存写 + 关 socket，任意线程可调、不阻塞），响应体收尾移到 IO 协程；非 2xx / 形态头不认识 → `call.cancel()` 再抛「未能开始」；`ViewModel.onCleared` 显式停播（只取消协程时，阻塞在等下一块的流要等它到达才让出） |
| 回归护栏 | `VoiceRepositoryTest` 新增 7 例：fixture 用拦截器包住响应体源、记录它在哪个线程被关闭（充当 StrictMode 守卫），用 `EventListener.canceled` 计数取消。把 v0.5.3 的 `close()` 放回去 → 3 例失败；修复版 30/30 通过 |

顺带澄清（反编译 Retrofit 2.11 / OkHttp 4.12 确认）：非 2xx 的响应体由 Retrofit 在 OkHttp
调度线程上缓冲并关闭（`OkHttpCall.parseResponse`），调用方线程只拿到内存副本——「流式 404
→ 回落整段」这条路在 v0.5.3 上本来就不会崩。

### 9.2 修复版（v0.5.4 / versionCode 20）真机复测

| 场景 | 服务端视角（桩日志） | 界面 | 崩溃 |
|---|---|---|---|
| 首题流式朗读（点「开始读题」） | 首块 1.7–2.3 s（含 adb reverse 新建连接的开销）；题面 3–4 块、带结束标记；`question_read` 在真实播完后才到；选项段同理 → `options_read` | 准备就绪 → 正在读题 → 正在读选项 → 等待作答 | 0 |
| 朗读中点「打断」 | `barge_in: READING_QUESTION -> WAITING_ANSWER`，零 `question_read` | 等待作答 | 0 |
| **流在途**点「打断」（选项段，请求后 +2.3 s，流 +2.4 s 才结束） | `barge_in: READING_OPTIONS -> WAITING_ANSWER` | 等待作答 | 0 |
| **流在途**点「暂停」（请求后 +2.5 s） | `pause: READING_QUESTION -> READING_QUESTION` | 「已暂停」，按钮变「继续播报」 | 0 |
| 续播 → **流在途**点「重听」（旧流被顶替） | 旧流取消；+4.6 s 新流请求；播完后 `question_read` | 正在读选项 | 0 |
| **流在途**按返回键离开语音页（+2.3 s） | 零 `question_read`，会话停在 READING_QUESTION | 回到学习页 | 0 |
| 服务端返回 200 但无 X-Audio-\* 头（桩注入） | 两段都先请求流式 → 取消 → `POST /synthesize`（WAV 230 KB / 131 KB）→ `question_read` / `options_read` | 等待作答 | 0 |
| 服务端流被截断（首块后断开、无结束标记） | 零 `question_read` | 「播报失败：语音播报失败，可点击重试，或直接点选项作答」 | 0 |
| 点「重试播报」 | 新流带结束标记 → `question_read` → 选项段 → `options_read` | 等待作答 | 0 |
| 答题 → 确认 → 读下一题 | `answer_proposed` → `commit_confirmed` → `start_reading (q2)` → 题面 + 选项两段流 | 等待作答 | 0 |

全程 `logcat -b crash` 的 FATAL EXCEPTION = 0。未覆盖：是否「立即静音」没有可听的客观量
（未录音）；鸿蒙端；Release 包只做了启动与版本冒烟（上表是 debug 包，Release 包未登录生产
账号，不在生产库留语音会话）。

## 10. STT 引擎对比：Fun-ASR-Nano（GPU）vs SenseVoice（CPU）——不换（2026-12-06）

ADR-002「后续」第 2 条要求 STT 换引擎前先 A/B，本节回答它。工具 `tools/voice/stt_compare_eval.py`
（入库；纯函数与请求形状见 `tests/ops/test_stt_compare_eval.py`）；原始数据在 `stt-eval-2026-12-06/`
（`report.md` / `results.json` / `manifest.json`）。

### 10.1 结果

方法：25 句学习场景里的真实说法（短句 6 / 长句 7 / 数字 6 / 中英混说 6），生产 TTS 合成，每句两版——
原声，以及「16 kHz + 白噪声约 15 dB」模拟手机麦克风。两个引擎对同一段音频交错识别。字错率 =
归一化后的编辑距离 ÷ 参考字数（去标点、中文数字转阿拉伯数字，参考与输出同一套规则）。延迟是
单次请求的 HTTP 往返。

| | SenseVoice（CPU，生产 8010） | Fun-ASR-Nano（GPU，评估实例 8012） |
|---|---|---|
| 原声：整段字错率 / 全对句数 | 2.67% / 18 of 25 | **2.40% / 19 of 25** |
| 加噪：整段字错率 / 全对句数 | 4.80% / 17 of 25 | **4.00% / 18 of 25** |
| 延迟 p50：原声 / 加噪 | **136 / 131 ms** | 366 / 415 ms |
| 延迟 p90：原声 / 加噪 | **171 / 154 ms** | 713 / 629 ms |
| 延迟最大：原声 / 加噪 | **198 / 176 ms** | 858 / 739 ms |
| RTF 中位 | **0.034–0.037** | 0.124–0.130 |
| 真人语音 3 段 | 与右列逐字相同 | 与左列逐字相同 |
| 显卡占用 | 0 | 约 3700 MiB（停掉评估实例后整机 9560 → 5843 MiB） |
| 进程常驻内存 | 2019 MiB | 5660 MiB |

同日更早的一轮（另一次合成、另一版加噪实现）：字错率 2.93% / 3.73% 对 2.40% / 3.73%，延迟中位
141 / 134 ms 对 432 / 431 ms——结论一致；字错率差 ±0.5 个百分点属于换一批合成语音的正常波动。

两引擎差在哪（逐句见 `report.md`）：

- 都听错：「错因」→「错音」（两轮都是）；中英混说的技术词都很弱——Kotlin → cotton / coton、
  TTS →「p p s」/「T P S」、README → read me / redmi、npm →「n p m」。
- Nano 更好：带标点（SenseVoice 不带）；「这个 bug 只在 iOS 上出现，Android 没问题」原声与加噪
  都全对，SenseVoice 两版都有错。
- 没有发现 SenseVoice 对而 Nano 错的句型。

**对同卡 TTS 的影响**（`--impact`：Nano 连续识别的同时测生产 TTS 的流式首包，各 5 次）：

| | 中位 | 范围 |
|---|---|---|
| 识别空闲时 | 1852 ms | 1774–2348 ms |
| Nano 连续识别时 | **2364 ms** | 2071–2631 ms |

更早一轮是 1996 → 2560 ms（+564 ms）。Nano 占着显卡时，朗读首声慢 0.5–0.6 s。

### 10.2 判定

**不换。** 生产继续用 SenseVoice（CPU）：

1. 收益小：这套样本上 Nano 的字错率低 0.3–0.8 个百分点；两者都在 2–5%，共同短板（中英混说）没解决。
2. 代价明确：延迟是 2.7–3.2 倍；要给生产 venv 换 CUDA 版 PyTorch（约 3 GB）；常驻约 3700 MiB 显存；
   与 TTS 共用显卡时朗读首声慢 0.5–0.6 s；重启后多一个要等显卡初始化的服务。
3. 语音考试 / 语音助手的输入是短答案与短指令，延迟和「边听边答」比 0.5 个百分点的字错率重要：
   SenseVoice 中位 0.13 s、p90 0.17 s。

什么时候重新评估：需要「说话中出字」（流式部分转写）或听写 / 笔记（要标点）时；TTS 不再与 ASR
共用一块显卡时；或中英混说成为主要场景时——那时 Nano 适合做按需加载的第二 provider，不是替换。

### 10.3 过程中出的错与连带更正

- **第一轮测错了对象。** 评估脚本最初的转写请求不带 `model`。funasr 1.4.15 的
  `/v1/audio/transcriptions` 写死 `model: str = Form(default="fun-asr-nano")`——不带 `model` 的请求
  一律按 Fun-ASR-Nano 处理，**与启动参数 `--model` 无关**（那只是预加载），并把它惰性加载进已在
  运行的进程。于是「CPU 引擎」一列测的其实是 Fun-ASR-Nano 跑在生产进程里，两列输出逐字相同。
- **对生产的影响**：生产 funasr-server 常驻内存从 2019 MiB 涨到 5449 MiB，`/health` 的
  `models_loaded` 变成 `["sensevoice","fun-asr-nano"]`，持续约 10 分钟（12:04–12:14）。API 自己的
  请求一直显式带 `model=sensevoice`，用户功能不受影响。处置：`systemctl restart aios-funasr`，
  55 s 恢复就绪，`models_loaded` 回到只有 `sensevoice`，内存 2019 MiB。
- **修正**：评估脚本与延迟基准 `voice_latency_bench.py` 的每个转写请求都显式带 `model`，各有
  契约测试；修正后跑完全部评估再查 `/health`，生产进程保持干净。`funasr_warmup.py` 与主 API 原本就带。
- **连带更正**：§2 表里的 ASR 数字与 ADR-002「后续」里的「SenseVoiceSmall CPU，RTF≈0.2，5.6 s 音频
  1.19 s」是同一个原因造成的错标——那是 Fun-ASR-Nano 跑在 CPU 上的速度（今天实测它的 RTF 也是
  0.2 左右）。用修好的基准重测同一组文本（`asr-sensevoice-baseline-2026-12-06.json`，每档 4 次中位）：

| 文本 | 音频 | 文档原值 | SenseVoice 实测 | RTF |
|---|---|---|---|---|
| 短（30 字） | 6.08 s | 1185 ms | **176 ms** | 0.030 |
| 中（65 字） | 14.08 s | 2815 ms | **332 ms** | 0.020 |
| 长（92 字） | 16.04 s | 3315 ms | **393 ms** | 0.020 |

### 10.4 复现

评估实例与生产隔离：WSL 原生文件系统上的独立 venv（uv，Python 3.11；`torch==2.11.0` cu128、
`funasr==1.4.15` 与生产同版），只听 127.0.0.1:8012，模型缓存复用仓库的
`artifacts/voice/funasr/modelscope-cache`：

```bash
MODELSCOPE_CACHE="<仓库>/artifacts/voice/funasr/modelscope-cache" \
  <venv>/bin/funasr-server --host 127.0.0.1 --port 8012 --model fun-asr-nano --device cuda --hub ms
```

```bash
# 仓库根（Windows 或 WSL）；生产 TTS 8011 与生产 ASR 8010 保持运行
python tools/voice/stt_compare_eval.py prepare <输出目录>
python tools/voice/stt_compare_eval.py run <输出目录> --impact
```

用完停掉评估实例；核对 `curl -s http://127.0.0.1:8010/health` 的 `models_loaded` 仍然只有
`sensevoice`（多了就 `systemctl restart aios-funasr`）。

边界：合成语音偏「容易」；真人语音只有 3 段、其中 1 段带参考文本；噪声只有白噪声一种；没有测
长音频（> 6 s）、并发多用户、口音。显存数字来自 `nvidia-smi` 的整机总量差（WSL 不给每进程显存）。
