# Android —— 播报失败时显示具体原因（2026-12-03）

## 1. 改了什么

`VoiceViewModel.announce()` 的 `catch` 原先一律显示「语音播报失败，可点击重试，或直接点选项作答」，把原因
丢了：网络没连上、登录失效、语音流中途断、播放器起不来——用户看到的都是同一句话。

现在（`announceFailureMessage`）：`AudioEngineException.userMessage` 与 `AppError.userMessage` 自带面向
用户的文案，有就用它——已含「可点击重试，或直接点选项作答」的原样显示，没含的用「；」补上；其余未知异常仍用
通用文案，绝不把异常文本原样透出。

## 2. 测试

- `VoiceViewModelTest` +2：回落整段 WAV 时网络失败 → 「无法连接 API，请检查网络后重试；可点击重试，或直接点选项
  作答」；纯函数 `announceFailureMessage` 的四种情形（引擎文案原样 / API 文案补后半句 / 未知异常用通用文案且不含
  `cause.message`）。
- 3 个既有用例加了精确文案断言：流在出声后中断 → 「语音流中断…」；整段合成返回 `SERVER` → 「服务暂时不可用…」；
  未知异常 → 通用文案。
- 单元测试 424（422 + 2），0 失败；lint 0 错误（23 条既有 warning，改动文件 0 条）。

## 3. 真机 A/B（MGA-AL00 / Android 10）

mock（127.0.0.1:8012，经 adb reverse）只桩 API 与会话状态，**语音是真实的 CosyVoice 流**。同一个故障
（mock：第一个块之后不带结束标记断开连接——此时首块 2.1–2.5 s 已出声）：

| 构建 | 界面 |
|---|---|
| 改动前（main `85ad34e0`） | 播报失败：**语音播报失败**，可点击重试，或直接点选项作答 |
| 改动后 | 播报失败：**语音流中断**，可点击重试，或直接点选项作答 |

两版都：0 次 `FATAL EXCEPTION`；不回落整段 WAV（已经出声，不重播）；轨道时序相同（`play()` → 约 2.5 s 后
`stop()`）。改动后的包另跑通正常流：题面流、选项流都带结束标记播完 → 「等待作答」，无失败文案。

原始抓取：`screen-baseline-interrupted.txt`、`screen-final-interrupted.txt`、`screen-final-normal-flow.txt`、
`audio-timeline-*.txt`。

## 4. 评估后没做：AudioTrack「先写后播」

计划里有一项「起播前先把轨道缓冲填满再 `play()`，避免起播瞬间的 underrun」。我先把它实现成可在 JVM 上单测的
`PrefillThenPlay`（首写非阻塞填缓冲 → `play` → 余下阻塞写；流式与 WAV 共用），装到真机上与改动前的包对照 logcat
里的 `tallyUnderrunFrames`：

| 构建 | 每次播放的 underrun 记录 | 出现位置 |
|---|---|---|
| 改动前 | 1 条 | `stop()` 之前 15–20 ms——流播完后的放空 |
| 带 PrefillThenPlay | 1 条 | 同上 |

也就是这台设备上「空缓冲起播」**不产生 underrun 记录**：要消除的问题在这里不存在，收益无法证明，而它改的是生产
音频路径。按「证据优于假设」把这项改动撤掉了（代码未合入）。如果别的机型上确实观察到起播 underrun，可按同样的
logcat 时间线方法先量再改。

## 5. 边界

- 只在一台设备（MGA-AL00，Android 10）上验证；失败路径由本机 mock 注入。
- 没有做人耳听感评估。
- 未随本次改动发新版本：只有文案变化，不足以单独催用户更新，随下一个版本一起发出。
