# App 学习优先改版 + AI 讲师（2026-12）

分支 `feat/app-learning-first-redesign`。起因：用户对 v0.5.6 的全面反馈——
纸质背景没有做出来（成品是白的）、定制的课程应该放到首页、首页没有搜索框和
新建课程入口、工作台菜单是空的、考试应该放到工作台下面、语音不应该单独占一个
菜单；并要求增加 AI 讲师：能讲整门定制课程，朗读覆盖所有课程与系统，退到后台
依然正常朗读。设计要求：苹果式的设计/交互/动效理念，古典偏黄的纸色，用最先进
的技术和方案。

## 1. 结构

### Android（87 个文件，+7371 / -1536）

| 方面 | 现在 |
|------|------|
| 主题 | 古典偏黄纸色（`values/colors.xml` + `PaperTexture`），`values-night` 深色；形状、动效（`Motion`）成体系；底部三 tab：学习 / 工作台 / 我的 |
| 首页 = 我的学习 | 我的课程置顶（上次在学的排第一，读到第 2 章起标「继续学习」，刚建的标「开始学习」）、搜索框、新建课程入口、公共试卷、语音陪练续听卡 |
| 课程页 | 章节横滑翻页 + 本机进度（`CourseProgressStore`：只存 id 和章号，不存内容）；页头「AI 讲师讲这门课」按钮常驻可见 |
| AI 讲师 | `Narration`（纯函数切分，段落 ≤160 字）→ `Narrator`（共享音频引擎）→ `NarratorService`（前台服务 mediaPlayback + partial wake lock + `MediaSession`）：退后台续播、通知栏三键、系统媒体键、耳机拔出即停；讲稿来源如实说明（模板/AI/混合） |
| 朗读覆盖全系统 | 试卷卡、题目卡、课程章节都有朗读入口（`ReadAloudButton`/`rememberNarrationStart`）；语音输入开始前自动暂停朗读 |
| 工作台 | 今日任务 / 薄弱概念 / 可练试卷 / 新学推荐（不再是空菜单）；考试中心并入工作台 |
| 语音 | 不再单独占 tab；陪练页从首页/课程页进入；未开始读题时不渲染作答区（真机小屏上「开始读题」曾被挤到折叠线以下） |

### 服务端

| 接口/域 | 现在 |
|---------|------|
| `GET /papers/{id}/lecture` | 讲稿：概念图模板章节要点，或 LLM（用户的个人密钥）逐章讲解；`source` 如实标注 template/llm/mixed |
| `PaperOut.is_course` | `/papers/mine` 标记课程卷（服务端为准；老服务端 App 端回落标题前缀） |
| materialize 回写 | 修复了从未写 `materialized_paper_id` 的 bug；课程卷标题 `定制课程 · <goal>`、学科「定制课程」、难度按章节均值 |
| 模板讲稿 | `_readable_answer` 把 rubric/option_index/latex 等读成人话，不再念 JSON、不再叠句号 |

## 2. 验证过程中抓到并修掉的问题

| # | 问题 | 抓到的途径 |
|---|------|-----------|
| 1 | 离开页面时麦克风不归还（录音挂着） | 单测（ON_STOP 生命周期） |
| 2 | `Narrator.stop()` 空闲时误停共享音频引擎 | 单测 |
| 3 | 空白段落照发合成 | 单测 |
| 4 | `splitForSpeech` 超长无标点句切出 >160 字的段 | 单测 |
| 5 | 未登录时「API 状态」露出 `Missing bearer token` 等技术文案 | 模拟器 + `serverDetailOrNull`（只透出含中文的服务端 detail） |
| 6 | 自有非课程卷（导入卷）混进「我的课程」 | 单测 + `is_course` |
| 7 | 冷启动竞态：拉课程请求抢在 token 读进内存前发出 → 「登录状态已失效」 | 真机（0.5.6 期间）+ `ApiProviderTokenTest` 反向验证 |
| 8 | 生成课程成功（201）后页面停在新建页 | **真机**：`navigateToTab` 的 restoreState 把弹出的页面又恢复了 → 改 `popBackStack` |
| 9 | 刚生成的课标「继续学习」 | 真机复验时发现语义不对 → 第 1 章标「开始学习」 |
| 10 | 语音陪练页「开始读题」在小屏折叠线以下 | **真机**（360dp 宽）→ SESSION_READY 不渲染作答区 |

## 3. 验证

### 单元测试与静态检查

- Android：`:app:testDebugUnitTest` 519 全过；`:app:lintDebug` 0 错误 / 34 警告（依赖升级类）。
- 服务端：全量 `pytest`（`env -u DATABASE_URL -u REDIS_URL`）**6965 passed, 37 skipped, 2 xfailed**；
  `test_llm_profiles.py` 出现 1 failed / 1 error（`OSError` WinError 套接字耗尽，本机端口耗尽环境问题），
  单独重跑该文件 6 全过。`ruff check services/api` 通过。

### 模拟器（API 36，一次性实例 127.0.0.1:8013 + 临时 SQLite）

首页（未登录/已登录）、登录、新建课程、课程页、AI 讲师（前台服务 `AiosNarrator`、
FGS 类型 mediaPlayback、wake lock `aios:narrator`、后台续播、媒体键、通知栏）、
讲稿结束回位、播放器页来源说明、工作台（今日任务 10 / 薄弱概念 0 / 可练试卷 6、
新学推荐列表非空）、搜索（查询 → 概要 → 跳过源说明）、深色模式（夜屏下首页/工作台
平均亮度 35/255）。

### 真机（Huawei MGA-AL00，Android 10 / API 29，360×800dp，`adb reverse tcp:8013`）

- 新建课程（goal=python）：方案 → 生成 → **回首页**，新课排第一、标「开始学习」；再进课程页正常。
- AI 讲师真实扬声器：`dumpsys media.audio_flinger` 本应用 24 kHz 单声道输出轨 active（播放中），
  非猜测状态码；题面播报有 `AudioTrack CONTENT_TYPE_SPEECH` started/stopped 事件。
- 后台续播：按 Home 到桌面后，通知栏文字 2/7 → 3/7（通知标题=章节名），输出轨保持 active。
- 系统媒体键（桌面状态下）：`media dispatch pause` → 会话 paused、输出轨静；`play` → 恢复；
  `next` → 2/7 → 3/7；`stop` → 服务收掉。暂停按设计退出前台（DETACH 保留通知）。
- 语音陪练书面题闭环：开始读题（真机扬声器）→ 录音作答（`dumpsys audio` RecordActivityMonitor：
  `source client=MIC, 16000Hz PCM16, active? true`）→ **录着音按返回 → 麦克风立即归还**（active? 消失）→
  输入文字提交 → 确认 → 完成全卷 → 生成报告（0 分如实判分 + 错题摘要 + 补救建议）。
- 未登录「API 状态」：显示「隐私路由：未登录（登录后检测账号连接）」而非「登录状态已失效」；
  重新登录 device_test_bob 成功。
- 0 崩溃 / 0 ANR（logcat 全程无 FATAL）。
- 深色模式：EMUI 的深色是系统设置，`cmd uimode night yes` 不生效（截图亮度无变化）——深色以模拟器验证为准。

### 讲稿来源说明

本地无 LLM（127.0.0.1:11434 不在线），讲稿走模板路径并显示「这份讲稿由章节要点
组织而成…配置后可生成完整讲解」。LLM 路径由路由级测试锁定（`test_paper_lecture.py`）。

## 4. 没有做的

- 现网（生产）实测：等本 PR 合并后随 m29 上线再验。
- Web 端纸质配色对齐：另行处理（真实浏览器流程）。
- 扬声器声音以人耳为准（用户确认）。
- 暂停中的朗读服务有意退出前台（省电，华为会报高耗电）；几分钟后无人理会自动收掉。
