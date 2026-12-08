## 教材与课程 —— 教材由服务端入库（带字节进度）+ 定制课程随时可改（PR 本条）

- **教材入库镜像**（针对「手机端下载不了」）：点「导入」后由服务器把书存进共享缓存（后台逐片下载、
  字节级进度），之后「下载到本机」走我们自己的服务器，离线打开——不再每次依赖来源站点。
  取回端点支持 Range / HEAD / ETag；目录同步记录每本书的大小。
- **App**：「下载到本机」（流式下载 + sha256 校验 + 本应用私有目录）、离线打开（`FileProvider`）；
  导入请求还没返回时书架那一行就显示「服务器入库中 12.3 / 47.2 MB（1/2 片）」。
- **Web**：目录里点「导入」的那一行就地显示入库进度与进度条；回执跟着那本书的最新状态走；
  开发模式不再注册 Service Worker。
- **定制课程随时可改**：`POST /api/v1/papers/{paper_id}/manage`——改名 / 手改一章 / 加深 / 续写 / 按要求优化。
  整单生效（改稿缺章、LLM 不可用、上游故障时课程原样不动并如实说明原因）；考试进行中 409；改动写审计链。
  LLM 输出预算按章数给（网关默认 1024 token 会把长课程的改稿截断）。App 课程页右上角「管理课程」入口。
- **入口收回子菜单**（提交 `97aaac8a`）：学习页「我的课程｜全部试卷」、工作台功能菜单、语音陪练选卷。
- **验证**：API 全量 6656 过（Linux 容器）+ 环境依赖的 8 个文件宿主机 352 过（仅剩已知的 `test_web_gate` 3 例）；
  Android 577 过、lint 0 错误；Web typecheck / lint / vitest 432 过。
  **真机**（Huawei MGA-AL00，一次性 QA 包 + 一次性实例）：教材下载后手机上的文件与服务端 sha256 逐一相同、
  WPS 打开的就是那本书、行内字节进度；课程管理五个动作与六种如实失败全部走通，0 崩溃。
  Web 就地进度对着**生产构建**在真实浏览器里验证（开发模式下该页内容区挂起，根因未定位，不影响部署物）。
- **没验证到的**：真实模型改稿质量（验证用的是本地桩，走的同一条网关路径）；Web 端课程管理界面未做。
- 证据：`docs/evidence/textbook-mirror-course-manage-2026-12/README.md`。

## 生产 —— web 切到 `m24-production-v1`（纸墨配色对齐 App）

- **web 切到 `m24-production-v1`**（#565 的纸墨令牌 + PWA 图标重生成）。只重建 web。
- **事故与修复**：第一次构建漏传 `NEXT_PUBLIC_BASE_PATH=/aios`，公共 Web 无样式约 15 分钟
  （CSS 404），部署后真浏览器复验抓到并立即修复；修复后实测 body `rgb(243,233,210)` = 纸色令牌。
- drift-watch 锚点同步：旧锚点 pass=26 fail=2（web tag/digest），新锚点 pass=28 fail=0。
- 证据：`docs/evidence/drift-watch-anchors-2026-12/README.md` §13。

## 发布 —— v0.6.0 已上线（GitHub Release + ndtool.cn），现网「最新版本」已指向它；真机门禁同日通过

- **构建与签名**：发布 PR #567 六项检查全绿后合并（main `63fd6007`）；标签 `v0.6.0` → 工作流签名发布成功；
  `ai-learning-os-0.6.0-release-signed.apk`（versionCode 23），v2+v3 签名，证书与 0.5.4–0.5.6 相同（覆盖安装成立）。
- **分发**：`https://ndtool.cn/android/` 两端 sha256 一致；现网 `/api/v1/meta/latest-app` 与公网
  `download-manifest.json` 都是 0.6.0 / 23（pin 切换只重建 api 约 1 秒）；回退地址指 GitHub Release。
- **真机门禁**：`public_device_smoke` 在 Huawei MGA-AL00（Android 10）上 **passed，0 failures**——
  覆盖安装、启动稳定、本包 0 crash / 0 ANR；门禁后实测正式包首页即纸墨「我的学习」，
  「检查更新」如实回答已是最新。证据：`docs/evidence/android-v0.6.0-release-2026-12/README.md`。
- **内容**：学习优先改版 + AI 讲师 + 一串真机抓到的修复（详见 `docs/evidence/app-redesign-2026-12/README.md`）；
  正式包默认服务器地址 `https://ndtool.cn/aios/`（单常量可回退）。服务端已随 `m29-production-v1` 上线。

## 生产 —— api 切到 `m29-production-v1`（App 改版服务端：讲稿接口 + 课程标记 + 回写修复）

- **api 切到 `m29-production-v1`**（main `85c3a26d`，#564 合并提交；镜像内改动文件与提交逐个比对一致；
  一次性容器 `/health` 200、版本 `85c3a26`、讲稿路由注册在案）。只重建 api，22:16:39–22:16:41（+08:00）完成，
  公网 `/api/v1/version` = `85c3a26`；`latest-app` 仍是 0.5.6 / 22（等 0.6.0）。
- 新增 `GET /papers/{id}/lecture`（模板或用户密钥 LLM 讲稿）；`PaperOut.is_course`；materialize 回写修复 +
  课程卷元数据；模板讲稿不再念 JSON。
- drift-watch 锚点同步：旧锚点 pass=26 fail=2（仅 api tag/digest），新锚点 pass=28 fail=0。
- 证据：`docs/evidence/drift-watch-anchors-2026-12/README.md` §12。

## 改版 —— App 学习优先 + AI 讲师（PR 本条）

- **App 全面改版**（`feat/app-learning-first-redesign`）：古典偏黄纸质主题（含深色）、苹果式动效；首页=我的学习
  （我的课程置顶、搜索框、新建课程入口、语音陪练续听）；课程页章节翻页+本机进度；工作台不再是空菜单
  （今日任务/薄弱概念/可练试卷/新学推荐），考试并入工作台；语音不再单独占 tab。
- **AI 讲师**：整门课程逐章朗读，前台服务后台续播（通知栏三键、系统媒体键、耳机拔出即停、wake lock）；
  朗读入口覆盖试卷、题目、章节；讲稿来源如实说明（模板/AI）。服务端新增 `GET /papers/{id}/lecture`。
- **顺手修掉的**：materialize 从未回写 `materialized_paper_id`；自有非课程卷混进「我的课程」（`PaperOut.is_course`）；
  冷启动首个请求不带 token 的竞态；未登录露出 `Missing bearer token`；离开页面麦克风不归还；模板讲稿念 JSON。
- **验证**：Android 单测 519 全过、lint 0 错误；服务端全量 pytest 6965 过（1 例 WinError 套接字耗尽为环境问题，单独重跑通过）、
  ruff 干净；模拟器全流程 + **真机**（新建课程回首页、扬声器真实出声轨、后台续播、媒体键、真实麦克风录音与归还、
  语音书面作答全闭环、未登录 API 状态、0 崩溃）。真机门禁随 0.6.0 发版执行。
- 证据：`docs/evidence/app-redesign-2026-12/README.md`。

## 发布 —— v0.5.6 已上线（GitHub Release + ndtool.cn），现网「最新版本」已指向它

- **构建与签名**：发布 PR #562 六项检查全绿后合并；标签 `v0.5.6` → 工作流签名发布成功；
  `ai-learning-os-0.5.6-release-signed.apk`（versionCode 22），v2+v3 签名，证书与 v0.5.4 / v0.5.5 相同（覆盖安装成立）。
- **分发**：已上线 `https://ndtool.cn/android/`（本地与 VPS 两端 sha256 一致）；现网 `/api/v1/meta/latest-app` 为 0.5.6 / 22，
  只重建 api（中断约 4 秒，镜像仍是 `m28-production-v1`）；之后 drift-watch pass=28 fail=0。
- **回退地址改指 GitHub**：AtomGit 上一直没传上去资产，0.5.5 的回退地址是 404；0.5.6 的回退地址指向 GitHub Release 的
  同一份资产（匿名可下载）。国内镜像补上之后再换回。
- **虚拟机验证**（不是真机门禁，门禁工具按设计拒绝模拟器）：0.5.5 上「检查更新 → 发现 0.5.6 → 后台下载并校验 →
  系统安装」走通；装上去的包拉回来重算 sha256 与资产相同；服务器地址保留、0 次崩溃、0 次 ANR；再查为「已是最新版本」。
- **顺带看到**：未登录时「API 状态」页露出服务端原始报错 `Missing bearer token`（功能正常，是不该给用户看的内部信息），
  改版的「我的」页一并处理。
- **后补（2026-12-07）**：真机门禁已在 Huawei MGA-AL00 上通过（`.verify/android-public-smoke-v056`，0 failures）；扬声器声音以人耳为准。
- 证据：`docs/evidence/android-v0.5.6-release-2026-12/README.md`。

## 生产 —— api 切到 `m28-production-v1`（书面作答 + 学习页 500 修复上线）

- **api 切到 `m28-production-v1`**（main `5740d1b7`，#560 合并提交；镜像内 `services/api/app` 200 个文件与提交逐个比对
  一致；一次性容器语音冒烟全过；恢复预检 healthy）。只重建 api，中断约 2 秒，其余容器没有重启。
- **版本**：`/api/v1/version` 本机与公网都是 `5740d1b`；`/health` 200。
- **朗读内容**（公网入口）：流式 5.12 s、谱平坦度 0.0038、ASR 听写与输入一致。
- **没有做的**：修复的行为没有在现网实测（验证账号在生产上没有试卷，不在生产库里造数据）；依据是路由级测试、
  全量测试、镜像文件比对与一次性实例上的模拟器流程。
- **drift-watch 锚点同步**：旧锚点 pass=26 fail=2，新锚点 pass=28 fail=0。
- 证据：`docs/evidence/drift-watch-anchors-2026-12/README.md` §11。

## 语音 —— 书面作答题可语音/文字作答；麦克风「第二次进页面录不了音」修复；学习页重复草稿 500 修复

- **不是发版回归，是三个叠加的问题**（PR #560，`feat/voice-written-answer`）：① 用户练的是 LLM 生成卷，题目全是 `essay`，
  服务端规则「essay 不支持语音作答」，App 0.5.5 又对无选项的题隐藏输入——只能听题不能作答；② **麦克风授权后，之后每次进入
  语音页都录不了音**（「已授权」只写进会话快照，页面读到授权时会话还在加载，标志被丢：按钮显示「录音作答」，点击却提示未授权且不弹窗）；
 ③ 同一份试卷被多个课程草稿回写时学习页 `MultipleResultsFound` 500（用户现网实测命中）。
- **服务端**：`answer_normalizer` 对 `short_answer` / `essay` 返回转写文本作为答案（空白仍如实拒绝）；学习页草稿查询按创建时间取最新一条。
- **App**：无选项题目可「录音作答」（转写先作为草稿显示，确认后提交）或直接输入文字；麦克风授权标志记在 ViewModel 上；
  录音里一个字都没识别出来时提示「没有听清」而不是「听到的是上面这句话」（模拟器虚拟麦克风静音实测抓到）。
- **验证**：`ruff` 通过；学习页回归测试带反向验证（换回旧查询以 `MultipleResultsFound` 失败）；全量 pytest **6950 passed / 0 failed**
  （本机首轮有 7 个 `test_voice_runtime_*` 失败，单独与全量重跑均绿——同时段本机临时端口被另一个进程的本地回环短连接占满，
  不是代码问题）；Android JVM 单测 438 个全过；`VoiceViewModelTest` 49 个全过；
  **模拟器**（不是真机门禁）+ 一次性 API 走通三道论述题的文字作答，`/answers` 200×3 落库一致，录音链路 `/transcribe` 200×2。
- **没有做的**：真机麦克风与人耳听音（手机已断开）——「说话 → 出字 → 提交」目前只有单测覆盖。
- 证据：`docs/evidence/voice-written-answer-2026-12/README.md`。

## 发布 —— v0.5.5 已上线（GitHub Release + ndtool.cn），现网「最新版本」已指向它

- **构建与签名**：标签 `v0.5.5` → 工作流签名发布成功；`ai-learning-os-0.5.5-release-signed.apk`（versionCode 21），
  v2+v3 签名，证书与 v0.5.4 相同（覆盖安装成立）。
- **分发**：已上线 `https://ndtool.cn/android/`（本地与 VPS 两端 sha256 一致）；现网 `/api/v1/meta/latest-app` 为 0.5.5 / 21。
- **虚拟机验证**（不是真机门禁，门禁工具按设计拒绝模拟器）：`adb install -r` 原地升级成功；**应用内更新**走通——
  0.5.4 上「检查更新 → 发现 0.5.5 → 后台下载并校验 → 系统安装」，更新后设置保留、启动 0 崩溃、再查为「已是最新版本」。
- **回退通道还空着**：AtomGit 上的 v0.5.5 Release 资产尚未上传（需要 AtomGit 令牌），回退地址在补上之前是 404。
- **顺带看到**：全新安装的正式包不带服务器地址，新用户要自己填（产品决定）。
- **没有做的**：真机门禁（手机已断开）；扬声器声音以人耳为准。
- 证据：`docs/evidence/android-v0.5.5-release-2026-12/README.md`。

## 生产 —— api 切到 `m27-production-v1`（口述作答修复上线）；现网「最新版本」指向 v0.5.5

- **api 切到 `m27-production-v1`**（main `81ea2645`，#557 合并提交；镜像内 `services/api/app` 200 个文件与提交逐个比对
  一致；一次性容器语音冒烟两轮全过；恢复预检 healthy）。只重建 api，中断约 2–5 秒，其余 6 个容器没有重启。
- **朗读内容**（公网入口）：流式 5.92 s、谱平坦度 0.0029、ASR 听写与输入逐字一致。
- **「最新版本」指向 v0.5.5**：pin 文件的 `AIOS_LATEST_ANDROID_*` 五个键已更新并生效，本机与公网的
  `/api/v1/meta/latest-app` 都是 0.5.5 / 21。
- **回退通道还空着**：AtomGit 上的 v0.5.5 Release 资产尚未上传（需要 AtomGit 令牌），回退地址在补上之前是 404；
  主通道 ndtool.cn 可下载。
- **没有做的**：口述作答的修复没有在现网实测（验证账号在生产上没有试卷，不在生产库里造数据）；依据是路由级测试、
  全量测试与镜像文件比对。正式包在真机上的升级验证还没做（手机已断开）。
- **drift-watch 锚点同步**：旧锚点 pass=26 fail=2，新锚点 pass=28 fail=0。
- 证据：`docs/evidence/drift-watch-anchors-2026-12/README.md` §10。

## 语音 —— 口述作答必须落在这道题的选项上；判断题能直接说「对」「错」，「不对」不再记成对

- **问题（真机测试时在一次性实例上实测，App 语音陪练走的 `/intents`）**：四选项的题说「选 E」，答案真的记成 `E`；
  判断题（选项键 T / F）说「我选第一个」，记成 `A`；判断题说「对」「错误」，回「没听懂」。另外查出网页端走的
  `/answers` 里「不对」「不正确」被判成 T。
- **根因**：`/intents` 自己拼答案，不看题目的选项键和题型（`/answers` 走 `normalize_answer`，两条路口径不一）；
  对错说法没有槽位；否定词先被「对」「正确」匹配走。
- **改法**：`/intents` 改用 `normalize_answer`——落不到这道题的选项上就澄清并说清原因（「选项 E 不存在，可选：A/B/C/D」）；
  判断题直接说对错算作答；规范化按位置取选项键、否定优先。
- **验证**：新增 25 个用例（路由级 15 + 规范化 10）；旧实现把「不对」「不正确」「这个说法不对」判成 T，新实现判 F。
- 证据：`docs/evidence/voice-answer-option-keys-2026-12/README.md`。

## 语音 —— 冒烟的听写比对加容错，默认句子换成稳定的一句

- **听写比对**（`app/voice/audio_checks.py`）：原先只有「听写里逐字包含输入文本」一条，听错一个字就 FAIL。
  加一条：字符相似度（`difflib`，标准库）≥ 0.9 也算对得上。听错一两个字（实测 0.94–0.98）过；
  字节错位的音频听出来的残句（实测 0.67 / 0.77）不过。
- **默认合成文本**换成纯中文短句「二分查找在一个已排序数组的平均时间复杂度是对数。」。原来那句夹着英文，
  本地 ASR 有时把那几个字母听成别的词（相似度 0.57），冒烟时过时不过。
- **验证**：`test_voice_audio_checks.py` 20 个通过（新增 6 个）；真实引擎连跑 3 次全过（整段 3 次逐字一致；
  流式 2 次逐字一致，1 次句首多听出一个「逆」字，按包含比对对得上）。
- 证据：`docs/evidence/tts-stream-noise-2026-12/README.md` §6。

## Android —— 语音陪练：考试超时后说清楚并引导去看结果；简答题不再「播报失败」

- **怎么发现的**：v0.5.5 发版前在真机（Huawei MGA-AL00 / Android 10）上把语音陪练从读题走到报告。
- **考试超时**：语音会话挂在一场限时考试上，语音页没有倒计时；超时后会话状态不变，页面仍是
  「等待作答」，作答只得到「考试已结束，不能再修改答案」，出口要自己找。现在进入、换题、409 对齐时
  各查一次考试状态（已有的接口，服务端不改）：超时或已交卷时页首直接写明原因，收起作答区，只留
  「结束陪练，查看结果」→「生成报告」；不再朗读一道不能作答的题。查不到考试状态时不下结论。
- **简答题**：没有选项的题在读选项阶段把空文本发给合成接口，服务端拒绝，页面显示「播报失败 / API
  返回数据格式异常」。现在这一段改读一句说明并照常进入等待；作答区如实说明陪练交不了这种答案。
- **顺带**：跳过播报后，「播报失败」卡片不再一直挂到「全卷完成」。
- **验证**：单元测试 +9（432 通过），换回旧实现时 5 个失败；真机整套流程 29 步、0 崩溃、0 处
  「播报失败」；真机超时场景见证据。同一次测试发现的流式朗读噪音是服务端缺陷，另行修复。
- **没有做的**：语音页的倒计时（产品决定）；口述判断题（「正确 / 错误」）、序号在 T/F 题上映射成
  A/B、不在选项里的字母被记成答案——这些在服务端，另开。
- **同批依赖**：`kotlinx-serialization-json` 1.7.3 → 1.12.0（与 Dependabot #494 同一改动，需要
  Kotlin ≥ 2.4，#493 已合入；真机上验证的正是「Kotlin 2.4.21 + serialization 1.12.0 + 本修复」这个组合）。
- **证据**：`docs/evidence/android-voice-exam-closed-2026-12/README.md`。

## 生产 —— api 切到 `m26-production-v1`（流式朗读噪音修复上线），只重建 api

- **为什么现在切**：`m25` 含流式朗读噪音缺陷（见上一条），现网 App 与网页读出来都是沙沙声。合并 #542 当天切换。
- **切换**：从干净的独立检出（main `a4444642`）构建；镜像里 `services/api/app` 203 个文件与提交逐个比对一致，
  一次性容器跑语音冒烟（真实引擎）全过；恢复预检 healthy；pin 文件先备份，只改 `AIOS_IMAGE_TAG`，
  `up -d --no-build --pull never api` 只重建 api（中断约 2–5 秒），其余 6 个容器没有重启。
- **朗读内容验证**（量出来的）：本机与公网两个入口各跑整段与流式，谱平坦度 0.0021–0.0039、样本乱跳占比
  不超过 0.09%，ASR 听写与输入逐字一致；`m25` 同一句是 0.5557、听写为空。手机扬声器出来的声音仍以人耳为准。
- **drift-watch 锚点同步**：`EXPECTED_ANCHORS`、`ANCHOR_RELEASE_LABEL`、ops README。旧锚点 pass=26 fail=2
  （只有 api 的 tag / digest 不符），新锚点 pass=28 fail=0。
- 证据：`docs/evidence/drift-watch-anchors-2026-12/README.md` §9。

## 语音 —— 修复：流式朗读出来是沙沙的噪音（App 与网页的朗读通道；现网同样受影响）

- **现象**：真机上语音陪练一直是沙沙声、听不到人声（用户 2026-12-07 反馈）。此前验收只看了
  「合成接口 200、状态能往下走」，没有验证过出来的声音是什么。
- **根因（服务端）**：`LocalCosyVoiceTtsProvider.synthesize_stream` 为了让每块是完整的 16 位样本，把
  奇数长度的 HTTP 块整块丢掉。HTTP 分块边界与采样边界无关（实测一次响应是 65529 / 47751 / 4082 /
  43918 字节）：约七成音频被丢弃，留下的块还错开一个字节——高低字节错位，播放出来就是噪音。
  CosyVoice bridge 本身的输出是好的；整段通道（`/synthesize`）也是好的。
- **量化**：同一句话，API 流式输出 3.84 s、谱平坦度 0.56（接近白噪声）、ASR 听写为空；修复后
  5.68 s、0.0024、听写与输入逐字一致。
- **修复**：字节流按样本重新切分，一个字节都不丢。回归测试新增 5 个、改 1 个（原先的用例把
  「奇数块被丢弃」写成了期望）；把修复换回旧实现时 4 个用例失败。
- **冒烟补内容检查**：`smoke_local_voice.py` 新增流式探测；整段与流式都做「合成 → ASR 听写 → 与
  输入文本比对」，并要求字节流像语音（相邻样本不乱跳，`app/voice/audio_checks.py`）。旧实现下报
  `tts_stream 样本乱跳占比 62.8%（上限 5%）：不像语音`。
- **真机**：修复后 App 写进音频轨道的是 24000 Hz、4.84 s 题干 + 11.72 s 选项，样本乱跳占比
  0.12% / 0.83%。没有做扬声器回录听写（设备上没有命令行录音工具），最终以人耳为准。
- **不需要升级 App**：缺陷在服务端，现有安装（含 0.5.4）在服务端修复上线后即恢复。
- **证据**：`docs/evidence/tts-stream-noise-2026-12/README.md`。

## 恢复 —— 发布端口的宿主绑定地址失效时，在动任何容器之前拒绝

- **背景**：2026-12-06 的生产中断（见上一条）——pin 文件里的 LiveKit 绑定地址是机器此前所在网络的
  局域网地址，整体 `up` 时 livekit 绑不上，compose 中断整批启动，已重建的容器停在「已创建未启动」。
- **恢复编排**（`production_recovery.py`）：`up` 之前只读渲染各服务发布端口的宿主绑定地址
  （`compose config --format json`），通配与回环不查，其余地址逐个做一次 0 端口试绑（即开即关）。
  系统明确拒绝「地址不属于本机」→ 输出 `bind-address-unavailable` 并在 `up` 之前 fail-closed
  （dry-run 与 enforce 同语义）；渲染结果读不出 → `bind-address-check-failed` 同样拒绝。
  探测没有结论（端口耗尽等）不当作失效——误拦恢复比漏拦更伤可用性。健康栈跳过 `up`，不触发。
- **恢复预检**（`production_restore_preflight.py`）：同一项检查——栈非 healthy 时是阻塞码
  `bind-address-unavailable:<service>`（抑制恢复建议，`--apply` 零动作）；栈 healthy 时只是提示
  （下一次重建该服务会失败）。报告新增 `bind_addresses` 段，schema 升到 `/3`；发布门
  （`public_mobile_release_gate.py`）同步，并加了一条交叉锁定测试。
- **为什么是试绑而不是查网卡列表**：当事机器上 Windows 列出的 4 个 `169.254.x.x` 链路本地地址实际
  绑不上——地址列表会误判，试绑与 Docker 发布端口是同一个判定。事故地址 `192.168.8.3` 在当事机器上
  正是以「地址不可用」被拒绝。
- **不回显地址**：非回环绑定地址是部署事实，日志与报告只出现服务名。
- **真机验证（只读）**：对当前生产状态运行预检 → `stack-healthy`、`verdict: healthy`、无需核对；
  用合成 env（不含任何真实值）指向 `192.168.8.3` → 报出 `livekit` 不在本机；指向当前局域网地址 → 不报。
  「栈非 healthy 时阻塞」这条路径只有测试覆盖——生产栈是健康的，不会为了让它演示而弄停。
- **文档**：`tools/ops/README.md` 恢复流程；`docs/PUBLIC_EDGE_DEPLOYMENT.md` §8 新增
  「整体重建之前先跑恢复预检」。

## 生产 —— api 切到 `m25-production-v1`、web 切到 `m23-production-v1`，7 个容器整体重建；一次约 3 分 43 秒的中断

- **做了什么**：合并 #533–#537 后重建 api 与 web，并第一次用同一份 compose 把 7 个长驻容器全部重建
  （日志轮转与 LiveKit digest 固定因此生效）。两个镜像都构建自 `e895db7e`（干净的独立检出）。
- **中断（如实记录）**：整体重建时 livekit 启动失败——生产 pin 文件里 `AIOS_LIVEKIT_BIND_IP=192.168.8.3` 是
  这台机器此前所在网络的局域网地址，换网络后已不在本机。compose 因此中断整批启动，API / Web / 数据库停了
  约 3 分 43 秒（19:25:54–19:29:37）。先把另外 6 个服务拉起，再把 LiveKit 的两个地址键改回文档默认的
  回环地址后整体重建成功；LiveKit 不可用约 9 分钟。
- **这件事原本就存在**：旧的 livekit 容器是地址还在时建的，此后再没重建；局域网语音在切换之前就已不可用。
  改回回环是为了拆掉一个隐患：恢复编排同样走整体 `up`，只要 pin 文件里还是旧地址，任何一次整体启动
  （包括重启后的恢复）都会在同一处失败并再次中断其余服务。
- **代价与待决**：局域网语音（同一 Wi-Fi 下的设备直连 `ws://<局域网地址>:7880`）要等维护者定下用哪个
  网络，再把 `AIOS_LIVEKIT_BIND_IP` 与 `AIOS_PUBLIC_LIVEKIT_URL` 改回实际地址。本机浏览器与 App 不受影响。
- **结果**：7 个容器 healthy；日志轮转 7 / 7；本机与公网端点正常；`/api/v1/version` → `e895db7`；
  错题本接口未登录 401；真实浏览器匿名抽查公网站点（1280 与 390 宽）通过。
- **drift-watch 锚点同步**：`EXPECTED_ANCHORS`、`ANCHOR_RELEASE_LABEL`、ops README。旧锚点 pass=24 fail=4
  （只有 api 与 web 的 tag / digest 不符），新锚点 pass=28 fail=0；合并后从主检出复跑 drift=false，
  计划任务随后的三份报告（`121502` / `123002` / `124502`）也都是 drift=false。
- **教训**：整体重建前应核对每个服务要绑定的宿主地址还在不在本机——这次没做，是中断的直接原因。
  已补，见上一条。
- **证据**：`docs/evidence/drift-watch-anchors-2026-12/README.md` §8。

## 内容 —— K12 开放课程来源逐项核验；参考对标差距分析与更正后的工具清单

- **做了什么**：用户 2026-12-06 提出参考一批开源项目与 K12 开放课程资源来优化砚席。本 PR 只改文档：
  来源种子 v2.3 新增附录 A（10 个 K12 来源，逐项给出 tier 与建议 `license_state`），来源登记表
  新增 §5（K12 来源）与 §6（参考项目与工具），路线图新增「开放内容与参考对标」。
- **只能做入口**：国家中小学智慧教育平台（用户协议禁止用爬虫获取内容、禁止未经授权展示）；
  Khan Academy（条款禁止抓取、禁止用其内容或数据训练 AI 模型）。
- **许可会变**：PhET 新发布的模拟为 CC BY-NC 4.0，商用须向科罗拉多大学购买许可；
  Illustrative Mathematics v.360 为 CC BY-NC 4.0，第一版才是 CC BY 4.0；Open Up Resources
  按版本分 CC BY 与 CC BY-NC，单元评估题不开放。
- **更正**：FocusOn 找不到权威项目，从清单剔除；Cold Turkey 非开源（免费版加 Pro 一次性买断）；
  AIMistakeTracker 只有商店页面，许可未确认。
- **核验方式**：许可页、条款页、官方仓库 LICENSE。其中 PhET 与 Illustrative Mathematics 的
  许可页、全部 GitHub 仓库许可证由维护者当天再次读取确认；其余行由调研代理读取官方页后记录，
  未确认事项在登记表里逐条标出。
- **差距分析的结论**：错题本已交付（#536）；保持 FSRS，不改回固定间隔；不做学习 Agent 与
  专注屏蔽；拍照录题、组卷打印、Excel 与 `.apkg` 导出、教材标注回跳列为 P3。
- **边界**：「砚席现状」一列只核对了代码与路线图的对应关系，没有重新做端到端实测。

## 运维 —— compose 固定 LiveKit 镜像摘要，全部容器加日志轮转上限

- **问题一**：主 compose 里 livekit 用的是浮动 tag `livekit/livekit-server:latest`。一次 `pull` 就可能
  换掉生产信令面，而恢复与预检工具按镜像引用精确匹配——出事时才发现对不上。
- **改动一**：改成 digest 引用，固定的是当前生产在跑的 v1.13.6（镜像 `org.opencontainers.image.version`
  标签，与运行中容器的 RepoDigests 一致，二进制不变）。`production_restore_preflight.py` 的 registry
  锚点与 drift-watch 测试夹具同步，契约测试三方交叉锁定。
- **问题二**：所有容器都是 json-file 默认配置——日志不限大小，长驻服务会把宿主磁盘慢慢写满。
- **改动二**：`x-logging` 锚点，七个长驻服务统一 `max-size: 20m`、`max-file: 5`（合计上限 700MB）。
- **实测**：一次性项目按 `--pull never` 启动固定后的 livekit——healthy、健康端点返回 OK、容器
  `LogConfig` 为 `json-file` 且带 `max-file:5 max-size:20m`；五种 profile 渲染出的每个服务都带轮转配置。
- **测试**：+10——五形态渲染面每服务日志有上限、静态 YAML 面（含锚点本体与 2GB 总预算）、主 compose
  不允许 `:latest`、livekit 按 digest 固定、与预检锚点和 drift-watch 夹具交叉锁定。
- **生效方式**：已存在的容器要重建一次才拿到日志轮转（compose 首次应用时的预期行为）。

## 学习 —— 错题本：全部考试答错过的题汇成一本，可筛选、导出、打印

- **做了什么**：新页面 `/mistakes` 与两个只读接口。同一道题跨考试合并成一条，状态（待订正 / 复习中 /
  已掌握）由学习事件流重放得出，与复习队列同一套 FSRS-lite 口径；复习间隔拉满 21 天归入「已掌握」。
- **筛选与导出**：状态与知识点筛选走地址栏，可分享、可回退；导出 CSV（带 BOM，防公式注入）与
  Anki 文本（文件 → 导入）；打印时自动展开全部折叠内容，顶栏、底栏、筛选不进打印页。
- **入口**：桌面顶栏与移动底栏都加「错题本」（M15-021 的教训：页面没有入口等于不存在）。
- **顺带修掉壳层四个既有问题**（真浏览器验收时量出来的，数值见证据）：
  1. 移动端底栏盖住最后一张卡 17px——底栏从 fixed 改为文档流内 sticky，行数再变也不用回来改留白；
  2. 768–1023 宽顶栏导航逐字竖排——桌面导航断点 `md` 改 `lg`，与底栏同一个断点；
  3. 管理员 10 项在大屏上「设置」被裁掉——这是本次新增入口带来的回归：导航项内边距 12 改 8px、
     用户名徽章上限 96 改 80px（加 `title` 显示全名）；
  4. 键盘焦点被 sticky 栏挡住——两条栏的实际高度写进 `scroll-padding`。
- **测试**：API +41（领域 30、路由 8、`replay_question` 3），全量 6862 通过；Web +21 共 412；
  typecheck / lint / build 通过。
- **真实验证**：一次性 API + 临时库，Chrome 视口仿真 320–1920 宽；功能、布局矩阵、57 次页面加载
  控制台 0 脚本异常。证据：`docs/evidence/mistake-book-2026-12/README.md`。
- **不在本 PR**：没作答的题不产生学习事件，不进错题本；Android / HarmonyOS 客户端入口；生产部署
  （需重建 api 与 web 两个镜像）；9–10 个一级入口要不要归并（产品决策）。

## 语音 —— STT 评估：Fun-ASR-Nano（GPU）不换；更正 ASR 基线；转写请求必须显式带 model

- **结论**：25 句合成样本上 Fun-ASR-Nano 的字错率比生产 SenseVoice（CPU）低 0.3–0.8 个百分点，
  但延迟是 2.7–3.2 倍（中位 0.37–0.42 s 对 0.13 s），常驻约 3700 MiB 显存，占着显卡时朗读首包
  慢 0.5–0.6 s。不换。
- **发现并修掉一个工具缺陷**：延迟基准的转写请求不带 `model`，服务端一律按 Fun-ASR-Nano 处理
  并把它加载进运行中的进程——一次基准把生产识别服务从 2019 MiB 撑到 5449 MiB（约 10 分钟；
  用户功能不受影响，重启后恢复）。基准与新的评估工具都显式带 `model`，各有契约测试。
- **更正**：12-02 证据 §2 与 ADR-002 里的「SenseVoice：5.6 s 音频 1.19 s、RTF 0.2」测的其实是
  Fun-ASR-Nano 跑在 CPU 上；SenseVoice 实测 176 / 332 / 393 ms（RTF 0.02–0.03）。
- **工具**：`tools/voice/stt_compare_eval.py`（字错率 / 延迟 / TTS 首包影响的 A/B）；
  `voice_latency_bench.py --asr-model`。
- **证据**：`docs/evidence/voice-upgrade-2026-12/README.md` §10。

## 运维 —— 修正 #532 的副作用：`GIT_SHA` 构建参数挪到 Dockerfile 末尾

- **问题**：#532 把 `ARG GIT_SHA` / `LABEL` / `ENV` 三行放在了 `FROM` 之后。构建参数的值一变，
  从它第一次被使用的那一行起缓存全部失效——每换一个提交重建镜像，apt 与 pip 都从头再来。
- **本机复现**（离线、同形状的小 Dockerfile，一步 15 秒的 `RUN`）：参数在前时，换提交重建 16 s，
  同一提交重建 1 s；参数挪到 `RUN` 之后，换提交重建 1 s。仓库真实 Dockerfile 修复后换提交重建 1 s、
  10 层全部命中，镜像内的提交号随之更新。
- **改动**：三行移到所有 `RUN` / `COPY` 之后（`CMD` 之前），其余内容与 #532 之前逐行相同。
- **测试**：+1——`ARG GIT_SHA` 必须排在所有 `RUN` / `COPY` / `ADD` 之后，防止以后又被挪回去。

## 生产 —— api 镜像切到 `m24-production-v1`：fastapi 0.165 上线，镜像第一次自己报出提交

- **做了什么**：合并 #488（fastapi 0.118 → 0.165）与 #532（镜像带源码提交）后重建并切换生产 api
  （只改 `AIOS_IMAGE_TAG` 一行，web 未重建），同步 drift-watch 锚点。
- **升级前对比**：在无网络的一次性容器里导出两版 OpenAPI 文档——操作数 178 → 178、操作定义零变化，
  194 个 schema 只有三处纯增量（上传体的 `contentMediaType` 标注、`ValidationError` 的 `ctx` / `input`）。
- **结果**：api 容器 8 秒 healthy，本地与公网端点均 200；`GET /api/v1/version` 首次返回真实提交
  `f76d24b`，与镜像标签、容器内 198 个文件的逐一比对三处一致；许可证 UNKNOWN 0/20。
- **证据**：`docs/evidence/drift-watch-anchors-2026-12/README.md` §7。

## 运维 —— API 镜像带源码提交：`/api/v1/version` 不再是 `not_available`

- **问题**：镜像不带 `.git`，`git_commit` 只能在容器里问 git，结果恒为 `not_available`。镜像对应哪个
  提交只能靠构建时间，或像 m23 那次逐文件比对 198 个文件。
- **改动**：Dockerfile 新增构建参数 `GIT_SHA`，写进环境变量 `AIOS_GIT_COMMIT`（`/api/v1/version`
  优先读它，取前 7 位）和镜像标签 `org.opencontainers.image.revision`。注入值不是 7 位 / 40 位
  十六进制就当没设，回落到原有逻辑——未传参数时照旧 `not_available`，不虚报；源码检出里的行为不变。
- **流程**：`docs/PUBLIC_EDGE_DEPLOYMENT.md` §8 写明生产构建必须带
  `--build-arg GIT_SHA=$(git rev-parse HEAD)`，以及切换后两处的核对命令。
- **测试**：+12——注入优先与截断、8 种非法注入值被忽略、未注入时读仓库、`/version` 端点、
  Dockerfile 与运维手册的契约。
- **不在本 PR**：Web 镜像还没有这个参数；drift-watch 锚点也还没把提交纳入校验。

## 生产 —— api 镜像切到 `m23-production-v1`，drift-watch 锚点同步

- **做了什么**：合并 #527（许可证读取支持 PEP 639）与 #529（依赖批量升级）后重建 api 镜像并切换生产
  （只改 `AIOS_IMAGE_TAG` 一行，web 未重建）。镜像与提交的对应关系这次有直接证据：运行中容器里的 198 个
  源文件（`app/` 全部 + `requirements.txt`）与 main `074103d6` 逐个比对，全部一致。
- **结果**：api 容器 32 秒内 healthy（启动 1.7 秒后应用就绪），其余容器未受影响；本地与公网的健康 /
  版本 / 登录状态端点均 200；容器内许可证 UNKNOWN 从 7/20 降到 **0/20**。切换后按流程立即跑一次
  drift-watch：drift=true、pass=26 fail=2，且只有 api 的 tag / digest 两条——有意切换的形状。
- **本 PR**：把 `EXPECTED_ANCHORS` 的 api 锚点、批次标签与 ops README 同步到 m23；合并后复跑确认
  `drift=false`。证据见 `docs/evidence/drift-watch-anchors-2026-12/README.md` §6。

## 语音 —— 实测记录：只缩短 TTS 首块不采用

- **做了什么**：想验证「首块从 2 s 缩到约 1.4 s、之后仍是 2 s」能不能把首声压进 1.5 s。在 8021 端口起
  对照实例（只改桥接已有的环境变量，不动生产），用入库的延迟基准与生产实例前后各测一次。
- **结果**：首包确实早了 0.34–0.68 s（2.0–2.3 s → 1.46–1.65 s），但首块只有 1.36 s、第二块要 1.35–1.53 s
  才到，播放期限从 0.78–1.08 s 的余量变成欠载 0.1–0.24 s；而 Web / App 播放器要攒够 2 s 才起播，
  听感上没有任何提前。
- **结论**：不采用。再压首声要靠更快的语言模型解码（如 vLLM 后端），不是调块长。证据 §7.4 与原始 JSON
  已入库，免得以后重做一遍。
- 没有改任何代码或生产配置。

## 文档 —— 更正：鸿蒙端目前没有任何朗读播放，不是「整段 WAV」

- **更正**：ADR-002 与语音升级证据文档都写「鸿蒙端仍是整段 WAV」。核对代码
  （`apps/harmony/entry/src` 的 32 个 `.ets`：`synthesize`、`AudioRenderer`、`AVPlayer`、`dataReceive`
  均 0 处命中，只有录音用的 `AudioCapturer`）：鸿蒙端不调用任何合成端点，题面以文字显示，语音考试页
  只做录音→转写。
- **影响**：「鸿蒙端渐进播放」不是把整段换成流式，而是从零做一条朗读链路（分块读流 + AudioRenderer
  渐进写），再按既有契约接入。动手的前提是有可连的目标（`hdc list targets` 非空；今天 KaihongOS
  虚拟机与 DevEco 模拟器都未开）；能验证的是 hilog / 界面转储 / 截图，听感与卡顿时机没有工具可量。
- 没有改代码。

## Android —— 构建脚本迁到 compilerOptions DSL：Kotlin 2.4 起旧写法直接报错

- **发现**：Dependabot 的 Kotlin 升级（#493，2.0.21 → 2.4.21）的 CI 是红的，原因不在 Kotlin 本身，而在
  `app/build.gradle.kts` 还在用 `kotlinOptions { jvmTarget = "17"; freeCompilerArgs += … }`——Kotlin 2.4 的
  Gradle 插件把它当错误（`Using 'jvmTarget: String' is an error. Please migrate to the compilerOptions DSL`）。
- **改动**：换成 `kotlin { compilerOptions { jvmTarget.set(JvmTarget.JVM_17); freeCompilerArgs.add(…) } }`，
  2.0.21 与 2.4 都能用。只动构建脚本，不动源码。
- **验证（Kotlin 2.0.21，与 CI 相同的三条命令）**：单测 422 / 0 失败；lint 0 错误（23 条既有告警不变）；
  debug 与单测编译出的 class 文件全部是主版本 61（Java 17）。对照实验：去掉 `-opt-in` 参数后单测编译冒出
  111 条「needs opt-in」警告，用新写法加回去是 0 条——参数在新 DSL 里生效。真机（MGA-AL00 / Android 10）
  装 debug 包、清数据后冷启动进首页，`FATAL EXCEPTION` = 0。
- **本地试构建（未合入）**：在迁移后的脚本上改成 Kotlin 2.4.21——单测 422 / 0、lint 0 错误、assembleDebug
  通过；新增两条无关痛痒的编译告警（`VoiceRepository.kt:209` 多余的 `Unit`、`StudyViewModelTest.kt:41`
  多余的强转）和「Gradle 8.13 在 Kotlin 2.5 起不再支持，最低 8.14.4」的提醒。再叠加 #494
  （kotlinx-serialization-json 1.12.0，它需要 Kotlin ≥ 2.4）同样全绿，APK 内容只多约 31 KB。
  也就是说 #493、#494 现在是「可以判断要不要升」，而不是「不知道为什么红」。

## 合规 —— 修复：许可证报告把 7/20 的 API 依赖记成 UNKNOWN

- **发现**：Dependabot 的 fastapi 升级（#488）被 `test_license_report` 挡下——`license_of("fastapi")` 返回
  UNKNOWN。追下去不是 fastapi 的问题：0.165 起它改用 PEP 639 的 `License-Expression: MIT` 发布、去掉了
  `License ::` 分类器，而工具只读 `License` 字段和分类器。
- **影响早就在生产**：pydantic、sqlalchemy、asyncpg、alembic、livekit-api、livekit、pyjwt 同样只发
  `License-Expression`。在生产的 api 容器里逐包核对元数据（不连数据库）：`/api/v1/license/report`
  对 20 个声明依赖里的 **7 个返回 UNKNOWN**，从 M7-04 上线起一直如此。原测试只断言 fastapi 一个包，
  其余把 UNKNOWN 当「如实标注」放过。
- **修复**：`_dist_license` 优先读 `License-Expression`（折行还原成单行），且只接受结构合法的 SPDX
  表达式——标识符与 AND/OR/WITH/括号按语法排列、括号配平、不含约定之外的字符；自由文本（「see LICENSE
  file」）不算，回落到旧字段。副作用：读到的 SPDX 表达式取代原先较粗的分类器文案（`BSD License` →
  `BSD-3-Clause`，`Apache Software License` → `Apache-2.0`）。
- **测试**：+37（46 = 9 + 37）——合法性判断 31 例、裸 dist-info 元数据三种情形（只有表达式 / 表达式优先
  且折行 / 非法表达式回落到旧字段），以及**新门禁：声明的依赖许可证必须全部读得到**（修复前本地 6/20、
  生产 7/20 是 UNKNOWN，修复后 0）。突变检查 8 项全部检出；第一轮有一项存活（非法字符出现在标识符位置
  时没有反例），补了 4 个反例后检出。

## Android —— 播报失败时显示具体原因（不发版，随下个版本）

- **问题**：语音陪练里播报失败一律显示「语音播报失败，可点击重试，或直接点选项作答」——网络没连上、登录失效、
  语音流中途断、播放器起不来，都是同一句话。
- **改法**：音频引擎与 API 的失败自带面向用户的文案，有就用它（没带「可点击重试…」的补上）；其余未知异常仍用
  通用文案，不透出异常文本。
- **验证**：单元测试 +2 并给 3 个既有用例加精确断言（424 通过，lint 0 错误）；真机 A/B——同一故障下改动前显示
  「语音播报失败…」、改动后显示「语音流中断…」，两版均 0 崩溃、不回落 WAV。
- **评估后未改**：AudioTrack「先写后播」。实现并在真机上对照后，改动前后每次播放的 underrun 记录都是 1 条、都在
  流尾放空处——起播空缓冲在这台设备上不产生 underrun，收益无法证明，撤回未合入。见
  `docs/evidence/android-announce-error-text-2026-12/README.md`。

## 语音 —— 修复：WSL 重启后第一次语音识别要等 ~15 s

- **根因**：`aios-funasr` 的 systemd 单元是 10 月手写在 WSL 里的，仓库没有副本，且漏了 bootstrap 脚本的
  `--model sensevoice --device cpu`。缺省 `--model auto` 预加载的是没人调用的 Fun-ASR-Nano（常驻 5.6 GB，
  venv 其实是 CPU 版 torch），而主 API 真正用的 sensevoice 要等**首个请求**才加载。之前记成「闲置后冷启动」
  是误判——journal 显示模型是 23:05 第一个请求到来时才加载的，距服务启动 5.5 小时。
- **修复**：单元模板入库（`tools/voice/systemd/`）+ 安装脚本；启动参数与 bootstrap 钉在一起；启动预热
  （`ExecStartPost`）等 `/health` 200 后用仓库自带的语音样本转写并核对文本。样本必须是真实语音——实测
  纯静音会被 fsmn-vad 整段跳过，ASR 模型根本不执行。
- **真机实测**：重启后第一个真实请求 **14.83 s → 0.228 s**；`/health` 由 `device: cuda` + 两个模型变为
  `device: cpu` + 只有 `sensevoice`；进程 RSS **5.6 GB → 2.0 GB**；首次推理的一次性开销（1.07 s）在启动期
  吃掉；启动横幅的时间戳不再晚几个小时。
- **测试**：预热脚本 29 条（含真实回环端到端与代理环境对照）+ 单元/安装脚本 9 条契约；突变检查 14 项
  全部检出。主 API 同款 provider 的真实引擎冒烟通过。
- **仍在**：到就绪的 97 s 里 80 s 是 venv 在 `/mnt/d`（9p）上的 import 开销，只影响启动，不影响请求。
  见 `docs/evidence/asr-cold-start-2026-12/README.md`。

## 运维 —— drift-watch 锚点刷新：检测器自 9 月 27 日起连续 66 天常红

- **发现**：生产漂移检测（`tools/ops/production_drift_watch.py`，每 15 分钟一次）盘上 6,236 份报告里
  6,036 份是 `drift=true`，最后一次 `drift=false` 停在 9 月 27 日 14:30——公网边缘上线（M14-160）
  重建镜像的那一刻。锚点常量还指着 M14-124 批次，之后任何真实漂移都淹没在常红里；告警分发在
  本机也从未启用，红得悄无声息。
- **刷新**：`EXPECTED_ANCHORS` 改为此刻生产在跑的镜像（api `m21-production-v1` = `e7aae515…`、
  web `m22-production-v1` = `7c1e9f4d…`，取自 `docker inspect` 的运行镜像 ID）。同一分钟新旧
  工具对照：旧 → drift=true（24/4），新 → **drift=false（28/0）**。
- **防再犯**：运维手册 §8 新增「镜像切换后同步 drift-watch 锚点」三步；契约测试 +4（批次标签必须
  点名两个锚点 tag、报告带批次标签、ops README 与常量逐字符一致、手册必须含同步步骤）。
- **仍未解决**：锚点仍靠手工同步；告警未接通；镜像不带 git sha。见
  `docs/evidence/drift-watch-anchors-2026-12/README.md` §5。

## Web —— 减少动效不再全局一刀切（逐处落地）

- **问题**：`globals.css` 的 `@media (prefers-reduced-motion: reduce) { * { animation-duration:
  0.01ms !important; transition-duration: 0.01ms !important } }` 把加载转圈冻成「卡死的图标」，
  又把按钮/链接的颜色过渡一并掐掉——两处都与减少动效的本意相反。
- **改法**：删掉全局规则，策略逐处落地。转圈集中到共享 `Spinner`，减少动效下放慢到 6 s/圈
  （放慢而不是停住）；骨架屏 / 状态点保持静止；悬停抬升、导航下划线、折叠箭头、进度条这类
  空间过渡关掉；颜色、透明度、阴影的过渡保留。试卷卡的 `transition-[transform,…]` 改为
  `transition-[translate,…]`（Tailwind 4 的 `translate-*` 是独立属性，原写法过渡不到抬升）。
- **顺带修复**：首页主入口卡片的悬停抬升一直没生效——GSAP 入场留下的内联 `translate: none`
  压过了 Tailwind 的 hover 抬升（全仓库其余 9 处入场都有 `clearProps`，只有 hero / 统计卡漏了）。
- **测试**：`motion-policy.test.ts` 7 条源码契约（全局规则不回来、转圈只经由 Spinner、脉动与
  空间过渡带 motion-reduce 分支、入场收尾清内联 transform）；把全局规则或漏掉的 `clearProps`
  放回去，对应断言立刻失败。
- **真实浏览器验收**：Chrome 158 两种媒体条件共 22 项检查全部通过，含同页 A/B——见
  `docs/evidence/web-reduced-motion-2026-12/README.md`。

## v0.5.6 —— 语音陪练：没有选项的题可以作答了；麦克风「第二次进页面录不了音」修复

- **能答没有选项的题了**：论述题、简答题在语音陪练里以前只能听题、不能作答（服务端不收，App 还把输入框藏了起来）。
  现在可以「录音作答」——识别出来的话先作为草稿显示，确认无误再提交；也可以直接输入文字提交。
  配套的服务端修复已上线（现网 `m28-production-v1`）。
- **麦克风修复**：授权过一次之后，再进语音页点「录音作答」会提示「未开启麦克风权限」，而且不弹系统申请窗——
  也就是第一次能用、之后都录不了。现在授权状态不会再丢。
- **没听清就说没听清**：录音里一个字都没识别出来时提示「没有听清。请靠近麦克风再说一次，或直接输入文字」，
  不再摆出「听到的是上面这句话」而输入框是空的。
- **验证**：Android JVM 单测 438 个通过；模拟器 + 一次性服务端走通三道论述题的文字作答并落库一致，
  两个缺陷在修复前后各复现一次。**真机未验证**（手机未连接）：真实麦克风、扬声器人耳听音请在手机上确认。
  证据：`docs/evidence/voice-written-answer-2026-12/README.md`。
- **仍然如此**：全新安装需要先在「设置」里填服务器地址（下一版改为默认连官方服务器）；语音页没有倒计时。
- versionCode 21 → 22 · versionName 0.5.5 → 0.5.6

## v0.5.5 —— 语音陪练：考试超时与简答题如实说明；朗读出噪音已在服务端修好

- **考试超时**：语音陪练挂在一场限时考试上时没有倒计时，超时后页面仍是「等待作答」，作答只得到
  「出错 — 考试已结束，不能再修改答案」，出口要自己找。现在进入、换题、与服务器对齐时各查一次
  考试状态：超时或已交卷 → 页首写明原因、收起作答区，下方只剩「结束陪练，查看结果」→「生成报告」；
  已提交的答案照常判分。
- **简答题（没有选项）**：读选项阶段不再把空文本发给合成接口（原来服务端 422，页面显示
  「播报失败 / API 返回数据格式异常」），改读一句说明并照常进入等待；作答区如实说明语音陪练交不了
  这种答案，并指路到学习页的「直接考试」。
- **「播报失败」不再一直挂着**：命令成功、状态推进之后清掉上一段的失败。
- **播报失败时显示具体原因**：网络没连上 / 登录失效 / 音频流中断不再是同一句话；未知异常才用通用文案。
- **朗读出沙沙声——服务端缺陷，已于 2026-12-07 在现网修好**。流式朗读通道此前丢掉约七成音频、剩下的
  字节错位，App 与网页读出来都是噪音。**这项修复不在安装包里，也不需要升级才能得到**：0.5.4 及更早的
  版本现在同样能听到人声。
- **依赖与构建**：Kotlin 2.0.21 → 2.4.21、kotlinx-serialization-json 1.7.3 → 1.12.0；构建脚本改用
  `compilerOptions` DSL（Kotlin 2.4 起 `kotlinOptions` 的旧写法直接报错）。
- **真机验证**（Huawei MGA-AL00 / Android 10）：同一套脚本走整套流程，修复前 27 步、3 步出现「播报失败」，
  修复后 29 步、0 处、0 崩溃；超时场景（读题 → 作答 → 等考试超时 → 再进来）页首说明、作答区收起、
  报告照常判分；A/B 对比确认 Kotlin 升级没有引入序列化异常。证据：
  `docs/evidence/android-voice-exam-closed-2026-12/README.md`。
- **已知未修**：语音页仍然没有倒计时（产品决定）；对四选项的题口述「选 E」、或对判断题说「第一个」
  会被记成错误答案——这是服务端口述作答的缺口，已在服务端修复（见「口述作答必须落在这道题的选项上」一条），
  上线后 App 不需要升级。
- versionCode 20 → 21 · versionName 0.5.4 → 0.5.5

## v0.5.4 —— 修复：流式朗读中「打断 / 暂停 / 重听 / 离开页面」闪退

- **修复闪退**（真机 MGA-AL00 / Android 10 实测发现）：v0.5.3 的流式朗读在播放中点
  「打断」立即崩溃（`NetworkOnMainThreadException`）。根因：停止路径从主线程关闭流源，
  而 OkHttp 关闭未读完的响应体会先在**调用线程**读 socket 丢弃残余数据。「暂停」
  「重听」「离开语音页」走同一条路径；服务端返回 200 但流式形态头不认识时的回落路径
  同样会崩。
- **修法**：客户端持有 Retrofit `Call`，停止只做 `Call.cancel()`（断开连接、阻塞中的读
  立即失败；不阻塞、不读网络），响应体的收尾移到 IO 线程。新增 7 个仓储用例守住这条
  线程契约——把 v0.5.3 的实现放回去，其中 3 个立刻失败。
- **离开语音页立即停播**：ViewModel 清理时显式停掉在途播放。此前只取消协程——流式播放
  可能正阻塞在等下一个音频块（等它到达才让出），已写进轨道的音频也会继续播完。
- v0.5.3 **未对外发布**：GitHub 预发布产物保留但不应使用；应用内更新与下载页直接从
  0.5.2 升到本版。
- versionCode 19 → 20 · versionName 0.5.3 → 0.5.4

## v0.5.3 —— App 端流式朗读（渐进播放）

- **流式朗读**：朗读缺省走服务端 `POST /api/v1/voice/synthesize/stream`，攒够 2 s 即起播
  （此前整段 WAV 要等合成完 3.4–9.7 s）。与 Web 端（#519）同一套契约：扬声器出声前
  的任何流式失败（provider 不支持、首块前失败、格式头不认识、网络错误、空流）回落
  整段 WAV；出声后中断如实失败、不重播；流尾结束标记是「播完」的唯一凭据——不把
  截断的音频当作完整播报，读题/读选项事件只在真实播完后推进。流式路径客户端零
  tts 埋点（服务端端点自动埋点为权威）。
- 写完 ≠ 播完：AudioTrack 的完成点（marker）在全部音频写入后指定；停止/打断立即
  关闭流并静音。
- versionCode 18 → 19 · versionName 0.5.2 → 0.5.3

## v0.5.2 —— 应用内自更新 + 安全加固 + 下载页适用系统标注

- **应用内自更新**（#506）：设置 → 检查更新 →「后台下载并安装」（进度条）
  → SHA-256 校验 →「重启更新（已就绪）」一键覆盖安装——不再跳浏览器
  手动下载。fail-closed：服务端未透哈希或校验不符一律拒绝自装；
  Android 8+ 首次需一次性「安装未知应用」授权（UI 引导）。**自本版起
  生效**：后续版本老 App 均可应用内直更。
- **安全依赖加固**（#496/#500/#501）：next 16.4.1（修复未认证 RCE 等
  8 CVE）；vite/vitest 链与 brace-expansion（ReDoS）overrides；voice
  工具链升级——dependabot 告警 44 → 0。
- **下载页适用系统标注**（#503）：每包标注适用操作系统与包类型
  （PWA=所有系统 / Android=APK / Harmony=hap）+ UA 设备识别推荐 +
  Android 最低系统版本与安装方法说明。
- **仓库合规**（#473/#505）：NOTICE 许可证双结构声明（services/api
  AGPL 组合义务）+ SECURITY/PRIVACY/COC/CONTRIBUTING 全套 + 分支保护
  与安全扫描；ROADMAP 对账工程欠账清零（未勾 13→5，剩余均为外部依赖）。
- 深开鸿端 v4/v5（#470/#471）与文档同步一并包含。

versionCode 17 → 18 · versionName 0.5.1 → 0.5.2

## 语音升级 2026-12 —— 流式 TTS、加载预热、WSL 实例保活（在原架构上升级）

- **决策**（`docs/ADR-002-voice-stack-upgrade.md`）：在现有 provider 适配器架构上升级，
  不以 VoiceStudio 承接全部 TTS/STT——代码 AGPL-3.0、部分引擎权重 CC-BY-NC、无公开
  延迟基准、0.5.9-beta；瓶颈在本机桥接的整段合成用法，不在模型。
- **流式 TTS**：CosyVoice 桥接新增 `POST /v1/audio/speech/stream`（token 级流式，
  逐块 PCM16/mono，格式在响应头）；主 API 新增 `POST /api/v1/voice/synthesize/stream`
  （不支持的 provider → 404，客户端回落整段 WAV）。实测首字节：短句 3.38→1.65 s、
  中句 7.48→1.48 s、长句 9.69→1.34 s（`docs/evidence/voice-upgrade-2026-12/`）。
- **两项流式修正**（只动本进程引擎句柄，不改第三方文件）：所钉 CosyVoice commit 的
  `tts()` 把块长存成实例属性、每块翻倍却不在新请求开头复位（预热后首块要攒 ≈4.6 s
  音频）→ 每请求复位；提示音特征每请求重算 0.4–0.6 s → 缓存。合计首块 3.4→1.45 s。
- **加载后预热**：首轮内核编译/缓存建立（实测 25.6 s）不再落在第一个用户请求上。
- **WSL 实例保活**（`docs/ADR-003-home-broadband-deployment.md`）：本机语音栈长期
  离线的根因是 WSL 3.0.5 的实例空闲超时（默认 15 s）把只跑 systemd 服务的 Ubuntu
  关停；`.wslconfig` 根因配置 + `tools/voice/wsl_keepalive.py` 常驻附着兜底 +
  计划任务 `AIOS-WSL-KeepAlive`。公网入口保持 VPS + frp（两级 NAT、无 IPv6；本地
  宽带下公网路径 TTFB 已降到约 80 ms）。
- **保活任务注册改走任务 XML**：PowerShell 的 `Register-ScheduledTask` 在本机生成不出
  「无限期重复」的触发器（`[TimeSpan]::MaxValue` / `Zero` 皆为非法 XML，省略则只重复
  10 分钟）——改为 `tools/voice/wsl_keepalive.py` 的 `install` / `uninstall` / `check`
  （任务 XML + `schtasks /Create /XML`，与语音看护任务同款；install/uninstall 需精确
  确认短语），移除 PowerShell 注册脚本。
- **Web 渐进播放**（ADR-002「渐进播放」）：朗读缺省走 `POST /api/v1/voice/synthesize/stream`，
  Web Audio 攒够 2 s 起播、各块按采样首尾相接排期；首声 短/中/长 ≈1.5 / 2.0 / 1.9 s
  （整段 WAV 通道 3.4 / 7.5 / 9.7 s）。扬声器出声前的任何流式失败（provider 不支持、
  首块前 502、格式头不认识、网络错误、空流）一律回落整段 WAV；出声后中断如实失败；
  最新一次朗读胜出。
- **桥接块长定为恒定 2 s**（`COSYVOICE_BRIDGE_STREAM_HOP_TOKENS` / `_MAX_HOP_TOKENS`
  缺省 50/50）：上游缺省每块翻倍到 4 s，4 s 的块要 2.0–2.6 s 才产出，长文本需
  0.31–0.60 s 起播提前量才不断续；恒定 2 s 块每块 1.0–1.9 s 产出、全程领先播放期限，
  总时长持平，块边界无爆音（`docs/evidence/voice-upgrade-2026-12/` §7）。
- **流式完整性**：`/synthesize/stream` 正常结束的最后一个块是结束标记（`AIOS_TTS_END`），
  流开始后失败则不写；播放器只有看到标记才记为播完。不用连接中断当信号
  （`BaseHTTPMiddleware` 会把异常退出补成干净结束）。另：响应带 `X-Accel-Buffering: no`
  （关 nginx 缓冲），CORS 显式暴露 `X-Audio-*` / `X-Voice-*` 头。
- **基准工具**：`tools/voice/voice_latency_bench.py --cadence` 测各爆发块时长/到达间隔与
  不断续所需起播提前量（`--text 名字=文本` 复现特定证据）。
- **朗读界面（modern-web-guidance）**：题目卡新增朗读状态指示——「正在准备题面语音…」→
  「正在朗读题面…」，以扬声器真实出声时刻切换（此前只有「重复读题」图标在闪烁）；
  准备态由原生 `<progress>` 承载进度语义、不用 live region；视觉默认静态。「重复读题」
  朗读期间由 `disabled` 改为 `aria-disabled` + JS 守卫：按钮保持可聚焦、名称稳定，读完后
  焦点还在原处。强制颜色模式下 box-shadow 焦点环退回系统色描边（此前不可见）。
- **真实浏览器暴露并修复的两处**（Chrome 158，见证据 §8）：① 无用户手势的页面（直接
  刷新）里 `AudioContext.resume()` 挂起到点击为止——流式播放器会永久停在「正在准备」；
  改为 1.5 s 有界等待后回落整段，由 `<audio>` 给出权威错误。② 朗读命令的响应即时回传
  对齐本地视图：状态框如实显示 `READING_*`，朗读失败后点一次「重复读题」即重试（此前
  先撞 409 再重新对齐，要点两次）。
- App 端渐进播放见 v0.5.3；STT 换引擎为后续工作（ADR-002 §后续）。

## 独立复核审计 2026-12 —— 证据可核门禁、变异棘轮、稳健性重算（#513 + 迭代 2）

- **定时炸弹修复**（#513）：`tls_probe` 测试用真实时钟断言证书剩余天数 `> 300`
  ——2026-12-01 12:00Z 起任何 CI 运行必红（含待合并的安全补丁 PR）；改为时钟
  注入 + 精确断言（到期前 1 秒 = 0、到期 = 0、过期 1 秒 = −1）。
- **证据指针可核性门禁**：文档里的反引号路径/测试名指针必须机检可解析到入库
  文件，仅存本机的证据必须显式标注。范围由 3 份证据文档（7 处不可解析）扩到
  10 份；ROADMAP / PROJECT_STATUS / DEVELOPMENT / README 的 301 处不可解析指针
  逐个标注或补全后清零（约 2100 个指针全部可解析）。
- **变异分数棘轮**：`mutation_probe.py`（AST 标准算子族，四道自检）+ CI 并行
  job `mutation-ratchet`。学习引擎 6 个核心域模块的专属测试变异分数
  0.715 → 0.956（452 个变异体；剩余 20 个均为等价变异）。行覆盖 100% 的两个
  模块修复前仅 0.61 / 0.77——覆盖 ≠ 检测力。
- **模拟研究稳健性重算**：原「掌握度 mastered 假阳性 0.000」是模拟器构造产物
  （公平设计下 0.216–0.359）；「AUC 0.913」是单 seed 上沿点估计。两条「想要
  成立」的性质以 strict xfail 记录，阈值未事后移动。`mastery_rule_sweep.py`
  给出重校准决策表（现行规则 + 独立正确率 ≥ 0.80 → 假阳性 3%–5%）。
- **FSRS 特征化测试**（只记录现状，调度语义未改）：Again/Hard/Good 首轮是
  日内学习步取整为 1 天、Easy 首轮约 8–9 天；库默认 fuzz 使同一输入的排期
  不可复现；信心被映射成 FSRS 评分（满信心 → Easy → 数百天）。
- **效应量基准更正**：Adesope 2017 的精确数值无法从一手来源核到，改引可核
  数值（Rowland 2014 g=0.50；Yang 2021 g=0.499；Murray 2025 数学：间隔
  g=0.28、测试效应 g=0.18 且 CI 跨零）。
- **缺陷修复**：`CandidateItem` 缺省题型 `single` 不在客观题白名单——缺省构造
  的候选题被蓝图静默丢弃；改为 `mcq`。
- **工程教训**：新建脚本入库模式须为 100755（Windows 不跟踪文件模式，Linux
  上 ruff 报 EXE001）；本机绿与 CI 绿互不蕴含，两个方向都要复现。
- 审计记录：`docs/audit/2026-12-02-independent-verification.md`。

## Android 应用内自更新——后台下载 + SHA-256 校验 + 免跳转安装（#506）

- **新体验**：发现新版本 →「后台下载并安装」（进度条）→ 哈希校验 →
  「重启更新（已就绪 → vX）」一键覆盖安装——不再跳浏览器手动下载。
- **fail-closed**：服务端 `/meta/latest-app` 新增 `sha256`（生产已注入）；
  无哈希或哈希不符一律拒绝自装（FileProvider 仅暴露已校验文件），
  跳转下载保留兜底。Android 8+ 首次自装需一次性「安装未知应用」授权
  （UI 引导；系统安装器确认框为平台安全模型）。
- **生效时点**：需本机 versionCode < 服务端版本——随下个版本
  （v0.5.2+）发布自然全量生效。
- 服务端/Android 单测（MockWebServer 真实字节流正负例 + 生产 payload
  契约）+ rc-smoke 键集与 M14-96 pin 第八次显式更新；CI 5/5。

## 下载页适用系统标注 + 开发计划盘点收口（#503/#504）

- **下载页改版**（#503）：每渠道卡新增「适用系统 · 包类型」行（PWA=所有
  系统/Android=仅 APK/Harmony=仅 hap 且提示 Android 不可装）；顶部一句话
  选择指引 + UA 设备识别推荐条（鸿蒙判定优先）；Android 可下载态渲染
  min_api_level→「Android 8.0 及以上」+ 包大小 + 安装方法。已部署生产。
- **修复 main API job 连红三天**（#504）：#500/#501 安全升级 requirements
  未同步 voice 契约测试版本钉——合并时检查输出格式错误未察觉（教训：
  `--admin` 合并前必须核对完整 checks 状态列）。
- **开发计划盘点收口**：ROADMAP 未勾 13→5——Phase 2-8（M16-M18 已交付）
  与 M1-04（M18 RapidOCR 已落地）回填补勾；M5-03 注明「门已达标、管线
  待产品决策」。剩余 5 项全部为外部依赖（AGC 材料/真机授权/离线介质/
  外部告警/可选 Redis 收卷 worker）——**工程欠账清零**。

## 仓库合规建设 —— 许可证组合声明 + 全套社区健康文件（#473）

- **许可证合规修复**：NOTICE.md 显式声明双许可结构——主体 MIT；
  `services/api` 因进程内链接 PyMuPDF（AGPL-3.0）承担网络服务组合
  义务（此前全仓 MIT 声明与 AGPL 依赖混布冲突）。
- **社区文件全套**：SECURITY（安全基线+私密漏洞通道）/ PRIVACY（自托管
  数据面清单）/ CODE_OF_CONDUCT（公约 2.1）/ CONTRIBUTING（CI 门+架构
  红线+证据文化）/ SUPPORT + issue 模板×2 + PR 模板 + dependabot×4
  生态 + CITATION.cff；README 补介绍层（徽章/特性/三端矩阵/文档导航）。
- **仓库设置**（GitHub）：About/topics×12/主页/Discussions 开启；secret
  scanning + push protection + dependabot security updates 三项安全
  扫描开启；main 分支保护（5 CI 必过 + 禁 force push/删除 + 合并后
  自动删分支）；社区健康档案 100%。（AtomGit：描述+主页已设；topics/
  licence 平台 API 不支持）

## 深开鸿端 HM-Parity v4-v5 —— 搜索全流程 + 语音陪练收官（一比一复刻完成）

- **v4 搜索 Tab 全流程**（#470）：SearchPane 只读列表（295 行）→ 完整
  工作流（962 行）——预览计划（6 槽位识别不虚报）→ 执行搜索（结果
  authority/rank_reason/skipped 原因）→ 按编号回查；providers 保留。
- **v5 语音陪练收官**（#471）：8 命令 FSM 命令集（按钮按状态显隐对齐
  Android）+ 会话恢复槽（preferences 两键，服务端唯一真相源）+ 状态
  文案；修复语音 API 鉴权缺失与 report 前置判次两隐藏缺口。
- **一比一复刻终态**：六 Tab 全对齐——首页/学习（v1-v2）/搜索（v4）/
  语音（v5）/设置（v3）/治理（勘察定论两端一致）。Android UpdateCheck
  对鸿蒙不适用（无发版渠道）；麦克风路径 VM 硬件豁免（生产 ASR 已验证）。

## 深开鸿端 HM-Parity v1-v3 —— 对齐 Android v0.5.1 三棒收官

- **v1 学习冲刺 + 教材工作台**（#466）：LearningSprintPage（11 阶段链/
  前后测作答）+ TextbookWorkbenchPage（目录搜索→导入→解析→开冲刺）；
  深开鸿 VM 签名装机链固化（API 24→23 重打包 + VM 侧 hap-sign-tool）。
- **v2 作答闭环 + 考试全流程**（#467）：迁移检验/定向练习/间隔复习三
  作答阶段（含 presentReview 409 修复 #468 前置）；ExamPage 开考→逐题
  →交卷→报告全流程。
- **v3 AI 密钥 + 定制课程 + 语音选卷**（#468）：AiKeysPane（BYOK 单 llm
  槽 last4 脱敏/Profile 管理）+ CreateCoursePage（goal 同步生成——契约
  对齐 course_workflow 真实实现，无轮询）+ 语音 Tab 选卷入口。
- 附带修复生产 LLM 断链：Ollama 死亡/自指 portproxy/出网隧道停跑三连
  根因，端口拓扑迁移 11436，LLM 动态课程生成恢复（8 章 13.5s 实测）。
- 开发模式：hmharness 执行棒 + Claude supervisor 指挥验收（契约以服务
  端代码为唯一权威，生产探针逐端点实证）。

已知缺口（后续轮次）：语音陪练完整交互、搜索全流程执行、治理 Tab。

## v0.5.1 —— 搜索修复 + App 作答信心补全

- **目录搜索中文分词修复**（#462）：搜「一年级数学」不再返回空——
  结构化抽词（学科词表 + 年级正则 → 元数据过滤）；grade 回退 path
  命中。服务端修复——Web/App 同时生效。
- **App 作答信心选择器**（#464）：迁移检验 / 定向练习 / 间隔复习
  三处作答面板补 1-5 信心选择（此前未采集——元认知校准数据完整化）。
- 学习效果审计管线（#463/#464，服务端治理面）：掌握度规则链模拟
  AUC 0.913 / 假阳性 0.000；随机作答 gamma=0.19 管线基线锚定。

versionCode 16 → 17 · versionName 0.5.0 → 0.5.1

## 修复 —— 目录搜索中文分词（用户实测：搜「一年级数学」返回空）

- **根因**：搜索是整串 LIKE——「一年级数学」在路径里隔着目录层级
  （数学/人教版/…/一年级上册.pdf）不连续，永远匹配不到；且中文查询
  没有空格，按空白分词也拆不开。
- **修复**：结构化抽词搜索——用目录归一化词表（学科最长优先 +
  年级正则）从查询中抽取结构词转元数据过滤，剩余文本做 title/path
  LIKE。「一年级数学」→ subject=数学 ∧ grade 含一年级 → 精确命中。
- **grade 回退**：归一化 grade 来自目录段——「七年级」常只在文件名
  （grade 字段空），抽词过滤回退 path 命中（否则搜「七年级」0 条）。
- 生产复验：「一年级数学」→ 数学一年级上下册 ✓；「数学」→ 仅
  subject=数学 的册 ✓。

## v0.5.0 —— 教材学习链路 + App/Web 全功能同步（M19-003/004 + M20-001/002）

**教材→学习一键化 + 三端功能对齐**：

- 教材→冲刺一键向导（M19-003）：单次调用完成 合同+来源桥+生成+发布
  +蓝图+冲刺——live：离散数学 3 概念 11 题一次调用
- Web 我的教材工作台（M19-004）：书架列表+分态操作（解析/OCR 分批/
  概念提取/一键开冲刺）
- **App 教材工作台**（M20-001）：目录搜索→导入→我的书架→解析/OCR/
  概念/一键开冲刺——与 Web 同步
- **App 作答闭环补齐**（M20-002）：迁移检验作答、定向练习逐题流
  （答对推进/答错重试+解析）、间隔复习作答——与 Web 同步
- 至此 App/Web 功能对齐：教材链路 + 11 阶段冲刺全部作答型阶段
  （前测/定向练习/迁移检验/后测/复习）

versionCode 15 → 16 · versionName 0.4.0 → 0.5.0

## M19-004 —— Web 我的教材工作台（审计 02 §7 课程页 UI）

- 学习库页新增「我的教材」区（Bookshelf 组件）：导入列表（教材
  标题/大小/解析态 parsed|needs_ocr|pending/概念计数 candidate·confirmed）
  + **分态操作按钮**（解析 / OCR 分批解析（15 页/批）/ 提取概念 /
  一键开冲刺）——教材→学习链路的普通用户入口。
- GET /api/v1/library/imports 书架端点（UI 字段聚合：标题/解析态/
  概念计数——一次请求全齐）。
- 生产浏览器：三本真实教材渲染（离散数学 已解析+概念 12 候选 3
  确认；概率论/体育 扫描书 OCR 按钮）。

## M19-003 —— 教材→冲刺一键向导（垂直切片用户面）

- POST /library/imports/{job_id}/create-sprint：已确认概念 → 建合同
  （教材标题+目标自动生成）→ 确认 → 来源桥（失败不阻断）→ 生成题
  （每概念 4——蓝图 complete 所需）→ 全部发布 → 蓝图 → 开冲刺——
  **单次调用完成 M19-002 八步的后六步**。
- 幂等：同 (owner, 教材标题) 合同复用；同合同最新冲刺复用；重跑
  不翻倍。前置不足（未解析/无确认概念）409 如实；LLM 不可用中止
  并透出原因（不虚构半成品）。
- 生产 live：离散数学 3 概念 → 11 题生成发布 → 蓝图 complete →
  冲刺 created，一次调用完成。

## M19-002 —— 垂直切片全链闭环（审计 02 §8 八步试点）

- **from-textbook 来源桥**：POST /contracts/{id}/source-refs/from-textbook
  ——教材解析 chunks（页锚点）→ 学习合同来源证据；概念匹配序：
  canonical_name → **concept_id slug**（中文概念名配英文教材的现实
  场景）；许可如实 user_private_import；幂等 (concept, hash)。
- generate-items 出题自此可引用**教材原文**（source_context 已有
  机制自动消费桥入库的来源）——题目可追溯到教材页码。
- **生产 live 全链**（审计 02 §8 推荐试点路径）：Rosen 离散数学 →
  目录→导入→解析→章节→概念→来源桥（2 概念命中教材页）→生成 10 题
  （题干引用教材语境）→发布→蓝图 complete（2 概念等值 2/2）→冲刺→
  前测 4 题作答 50 分→掌握度 practicing（证据从教材前测流入）。
- 内容供给侧与学习引擎正式连通：教材 → 可追溯题目 → 学习闭环。

## M19-001 —— OCR 后备：扫描教材文本化（审计 Prompt 4 收口）

- **RapidOCR**（onnxruntime 版 PaddleOCR 模型，Apache-2.0）——轻量
  CPU 推理（无 paddle 依赖），中文黄金样本逐字识别（判别式句）；
  镜像加装 opencv 运行库（libxcb/libGL/libglib——slim 缺库坑）。
- **OCR adapter**（parsing/ocr.py）：仅低文本页（扫描形态）识别；
  页均置信 <0.80 标 low_ocr_confidence（人工复核信号——审计红线：
  低置信不自动驱动题目生成）；页数上限防长书风暴；单页失败跳过
  （返回数缺页即信号）。
- **parse 端点 OCR 路径**：needs_ocr 书低文本页 OCR 补文本（页锚点
  保留）→ 重判解析态 → OCR 统计入 metrics（done/requested/低置信
  页清单/均置信）；`ocr_max_pages` 分批参数（62 页全量超网关 60s
  窗——分批重跑语义，未完成页保持 needs_ocr 如实）。
- **生产 live**：体育七年级扫描书 12 页 OCR 置信 0.987、chunks
  3→14、真实教材中文逐句入库（运动安全须知原文）。

## M18-007 —— 题目发布门（审计 Phase 5 / Prompt 6 红线）

- **练习/考试分离落地**（审计 04 §4.3）：生成题入池即 candidate——
  练习（practice/review/transfer）立即可用；**等值前后测蓝图只收
  published**——人工发布后才进正式考试（Prompt 6 红线：未通过验证
  的题目不能进入正式考试）。
- **question_lifecycle 表**（0043）：candidate→published→retired；
  **无行 = legacy published 语义**（公共 seed 卷与既有蓝图零破坏——
  门只对新生成题生效，生产连续性保持）。
- **publish/retire 端点**（owner 卷校验；retired 终态不可复活——
  重制生成新题）；**撤题全路径**：蓝图 build + 练习/复习/迁移三处
  选题统一排除 retired（Prompt 6 §8 撤题机制）。
- 冷启动链更新：生成 → 逐题 publish → 蓝图（发布门语义进入测试链）。

## M18-006 —— 概念候选与 DAG 桥（审计 Phase 4 后半 / Prompt 5 收口）

- **候选域层**（domain/concept_candidates.py）：概念 id 与既有
  ConceptNodeIn 同形态（^[a-z0-9_:-]+$——跨体系一致）；五类关系
  枚举（prerequisite_of/part_of/similar_to/often_confused_with/
  applies_to）；置信夹取；**幽灵端点拒绝**（边端点必须在概念集——
  防模型虚构概念连线）。
- **两表**（0042）：concept_candidates / concept_edge_candidates
  （自然键唯一；两态 candidate→confirmed/rejected——**重提取不覆盖
  已决**（确认不被静默丢失））。
- **端点**：POST concepts（LLM 从章节树+chunks 提取，prompt 限流
  6000 字；逐条校验丢弃如实计数）/GET 列表（按置信序）/confirm/
  reject/**dag-payload 桥**（确认候选→既有 M3-02 DAG admin 发布
  格式——候选永不直接进正式图）。
- **M18-006b 生产抓根因**：native /api/chat 分支忽略 max_tokens →
  Ollama 默认截断长 JSON（live 概念提取 4177 字符处截断）——
  options.num_predict 官方契约映射（与 M14-71 的 /v1 options 教训
  不同路径，/api/chat options 是官方支持）。
- **生产 live**：离散数学 → 15 概念/9 边 0 丢弃（质量：集合论/
  归纳法/命题逻辑/算法复杂度+合理先修边）→ 确认 3 → DAG 桥载荷。

## M18-005 —— 课程结构候选（审计 Phase 4 / Prompt 5）

- **章节树候选域层**（domain/course_structure.py）：PDF outline →
  嵌套单元树（**不依赖 LLM**——出版书签是排版数据，权威性高于模型
  猜测）；level 跳深收敛（1→3 折为 +1——出版 outline 常见跳跃不虚构
  中间层）；回浅按原层；非法条目拒绝。
- **course_units 表**（0041）：(resource, sequence) 唯一——重提取整树
  替换；页锚点与原始 toc level 保留；**两态**（candidate/confirmed
  ——候选不经人工确认不进正式路径，审计 Prompt 5 硬边界）。
- **端点**：POST structure（重跑幂等）/GET structure /POST
  structure/{id}/confirm；无 outline（扫描书）409 如实。
- **生产 live**：英文离散数学 → 115 单元（27 章+88 节真实章节树）。

## M18-004 —— 教材解析与页面锚点（审计 Phase 3 / Prompt 4 文本型 MVP）

- **PyMuPDF parser**（pymupdf>=1.24 依赖，延迟导入同 docling 模式）：
  文本层逐页抽取（ParsedBlock.page 页锚点）；PDF outline（get_toc）
  透出 metrics['toc']——**章节树候选的结构化来源**（Prompt 5 输入，
  不依赖 LLM）；数学符号不静默归一。
- **低文本页如实**：< 24 字符页计 low_text_pages（扫描候选——上层
  过半即标 needs_ocr，**不虚构文本**；OCR/PaddleOCR 评估属后续基建）。
- **导入→解析闭环**：导入 ready 即登记 resources 体系（内容寻址去重/
  parse_status 生命周期/chunks-evidence 挂载点——复用 M1 全套基建）；
  POST /library/imports/{id}/parse（重跑=整资源幂等替换；解析线程池
  执行；历史 job 兜底补登）；chunks 落库带页锚点+parser 版本+许可快照。
- **生产 live**：英文离散数学（1071 页文本型）→ parsed/1071 chunks/
  115 条 toc；扫描书（体育/概率论）→ needs_ocr 如实。

## M18-003 —— 用户私有导入与 PDF 分片组装（审计 Phase 2 / Prompt 3）

- **ingest 域层**（domain/ingest.py）：分片序号连续性（1..N 无缺无重，
  缺片/重复片拒绝）；SHA-256 逐片+整体双算；二进制拼接后 %PDF- 魔数
  校验（不可读=失败——不虚构）；大小上限；状态机 queued→downloading
  →assembled→ready + incomplete_parts/failed 终态（重试=新任务）。
- **两表**（0040）：ingest_jobs（(owner, resource) 唯一——幂等）+
  content_blobs（user_private——授权逐请求，不依赖 key 结构）。
- **API**：POST /library/imports（permission_statement 必填——Mode B
  权利声明；下载 URL 只由服务端从目录条目构造——SSRF 面收敛；分片
  数值序串行下载）；GET /library/imports/{id}（owner 隔离 404）。
- **绝不执行来源仓库的 EXE**；下载失败 502 如实。

## M18-002 —— Web 找教材入口（学习库页目录检索）

- 学习库页新增「找教材（ChinaTextbook 目录）」区块（审计 UX 三入口
  之一「找课程/教材」的 Web 面）：默认「数学」预览 + 主动搜索；
  每条展示 学段·学科·年级·册别·分片数 + 许可徽标（metadata_only
  如实标注「未验证许可——仅外链」）+ 来源外链（GitHub raw，pin
  commit URL）。
- Mode A 边界在 UI 文案明示：许可未逐册核验不镜像原文。

## M18-001 —— 课程资源目录（审计升级包 Phase 1 / Prompt 1）

- **catalog 域层**（domain/catalog.py）：git tree 路径归一化（学段
  别名规整/学科最长匹配不猜/年级册别启发/分片 .pdf.N 数值序归组——
  同名普通文件与分片组合并）；同步必须 pin commit（拒绝浮动分支）。
- **四表**（迁移 0039）：resource_providers（policy_default=
  metadata_only——审计 02 §3 未知许可不默认共享原文）/
  resource_records（(provider, source_path) 唯一，source_path 保真）/
  catalog_sync_runs（七态差量计数）/content_permissions（六态许可）。
- **API**：POST /catalog/sync-runs（require_admin；GitHub tree 抓取
  域 allowlist 固定；默认分支动态解析——live 实测 ChinaTextbook 是
  master）；GET /catalog/search（q/学段/学科/年级过滤）；
  GET /catalog/resources/{id}。
- **两阶段 flush**（生产实测修复）：records 落库后再挂 permissions——
  单阶段混插因 autoflush 时序触发 FK violation（2087 条真实同步抓出）。
- **生产 live**：commit 5a80345 → 2371 blob → 2087 条目；幂等重跑
  全 unchanged；搜索「同济」命中线代/高数；初中+数学过滤出人教版
  七年级上/下册。

## v0.4.0 —— 学习效果引擎（M16 + M17 全量）

**48 小时可验证学习闭环全链上线（升级方案 Phase 0-8 + Beta 放行 7/7）**：

- 学习合同与 11 阶段 Sprint 状态机（领域层独占推进；暂停/恢复/重计划）
- 等值前后测（同概念奇偶难度配平不重叠；答案服务端保管判分）
- 掌握度六态（unknown→…→mastered/at_risk；从作答证据实时重算，
  ≥3 独立对+≥2 上下文才 provisional；延迟/迁移对才 mastered）
- 定向练习微循环（最弱概念优先；答对推进 5 步、答错同步骤重试；
  策略决策域层独占）+ 迁移检验（未见情境应用题，迁移证据）
- FSRS 间隔复习（py-fsrs 6.3，记忆状态跨轮演化；算法版本可溯）
- 冷启动：合同目标→概念 LLM 推导（任意主题可开冲刺）
- 客观题生成器（LLM 出题逐条校验；来源证据可追溯）
- App 学习冲刺面板（学习 tab 入口：合同/阶段链/推进/前后测作答）
- Web 学习工作台（ndtool.cn/aios/learning 全流程）
- 双学科黄金集（SQL+Python 80 题）+ 离线评测 CI 门禁
- 生产修复：Web 镜像 API base 烘死回归、/papers 生成题 angles 500、
  复习/迁移选题稳定性（三项均生产实测驱动）

versionCode 14 → 15 · versionName 0.3.1 → 0.4.0

## M17-007/008 —— 黄金集第二学科 + 语音链路度量（持续迭代项收口）

- **Python 基础黄金集**（eval/golden_python_foundation.json，第二学科
  ——升级方案 Phase 7）：8 概念（变量类型/控制流/函数/列表/字典/推导
  式/异常/模块）× 4 题 + 迁移 4 + 延迟变体 4，人工标注答案核验。
- **离线评测双学科化**（run_golden_eval.py 重构）：学科评测（蓝图
  等值/判分一致——含三题池）逐学科跑；域规则评测（掌握度场景/阈值
  校准——学科无关）跑一遍。80 题/16 概念四项全 pass——**扩科结构
  可复制性验证**（试点 SQL 的评测形态对异构学科同样成立）。
- **语音链路延迟度量脚本**（scripts/measure_voice_latency.py，Phase 8
  自动化部分）：经生产 API 权威端点采样 TTS/ASR 往返 p50/p95 + 识别
  相似度（编辑距离比）。生产实测：TTS p50 3171/p95 3897ms（含 frp
  网路）、ASR p50 1087/p95 1309ms、相似度 0.737。**弱网/NAT/设备
  切换保持 not_executed**（运维显式分层验收——边界如实不虚报）。

## M17-006 —— 定向练习作答闭环（微循环落地 targeted_practice）

- **此前缺口**：targeted_practice 阶段是纯推进——微循环决策 API
  （M16-003）存在但没有出题作答闭环。
- **新端点**：GET /sprints/{id}/practice/session（最弱概念优先 +
  域层 next_step 决策透出（策略+理由）+ 一道题，答案隔离）；
  POST /sprints/{id}/practice/answer（判分落 practice attempt+事件，
  返回解析（判分后可见）；答对推进步骤、答错同步骤重试；全部概念
  5 步（first→recall→faded→independent→exit_ticket）通过 → 原子
  推进 transfer_check）。
- **策略单一事实源**：作答序→步骤序投影成 completed_steps 交
  domain/practice_loop 裁决——API 层不做策略决定。
- **M17-006b 生产实测修复**：无推导名概念的出题显示名从裸冒号后段
  改为完整 concept_id——裸「having」被 LLM 当英语词出了语法题
  （sql:having 完整 id 携带学科语境；推导路径的中文显示名不受影响）。
- Web：PracticeRunner（单题流+策略说明+判分反馈带解析+下一题）。
- 生产 E2E：答对推进/答错重试/概念轮转/解析反馈全链验证。

## M17-005 —— 迁移检验作答闭环（transfer_check 阶段落地）

- **此前缺口**：transfer_check 阶段是纯推进（名存实空）——迁移证据
  只能来自复习 delayed 对，「学习→迁移检验」链路没有真实作答。
- **新端点**：GET /sprints/{id}/transfer/items（蓝图每概念一道客观
  题，**排除前后测已用题**（不污染等值测评）+ 优先最近未做过）；
  POST /sprints/{id}/transfer/submit（判分落 **transfer=True** 证据
  ——掌握度 mastered 的迁移对来源；条件更新原子推进 posttest）。
- **M17-005b 生产实测修复**：提交校验改为按 item_id 合法性（题在
  题池+概念属蓝图+客观题+非前后测题）而非重新选题——GET/submit
  两次随机选题不同导致提交 422（契约测试 seed 池每概念仅 1 道剩余
  题未暴露，生产大题池实测抓到）。
- Web：迁移检验按钮 + AssessmentRunner 扩展（transfer 阶段走新
  端点）。
- 生产 E2E：未见情境应用题 2 道 → 作答 100 分 → 原子推进 →
  sql:select-basics 迁移对触发 mastered。

## M17-004 —— 黄金集扩充：迁移题、延迟变体与阈值校准

- **迁移题 4 道**（transfer_items）：JOIN + GROUP BY + HAVING 多概念
  综合应用（人工标注答案）——掌握度迁移证据的评测物料（不进前后测
  蓝图——迁移题是评测维度不是等值分配单元）。
- **延迟变体 4 道**（delayed_variants）：同概念同考点、换表层情境
  重述（记忆保留测试的标准形态——非原题复现，与「后测不复用前测
  原题」原则一致）。
- **掌握度阈值校准 4 边界场景**（离线评测第 4 项）：恰好 3 独立对
  +2 上下文=provisional（阈值恰好达标）；差一条=不 provisional；
  同题型重复 3 对（1 上下文）=不 provisional（「同一题型反复答对
  不能涨态」语义）；迁移对补齐=mastered。
- 判分一致性扩展到三个题池（items/transfer/delayed 全判对+错选判错）。

## M17-003 —— FSRS 真实算法接入（升级方案 Phase 6 收口）

- **py-fsrs 6.3.2 license 审查通过**（MIT，Open Spaced Repetition
  2022；纯 Python 无 C 扩展，Requires-Python>=3.10 兼容 3.12）。
- **FSRS 调度器为缺省**（settings.review_algorithm，env
  REVIEW_ALGORITHM 可回退 intervals-mvp 模板档）：记忆状态
  （stability/difficulty，Card.to_dict）跨轮持久在
  learning_reviews.memory_state（迁移 0038）并随滚动排期传递——
  状态追踪是 FSRS 的核心价值（非单次间隔查表）。
- rating 映射：答错=Again；答对按信心 Hard/Good/Easy。未判分不
  排期（诚实边界不变）。
- algorithm_version 随行记录（fsrs-py-6.3 / intervals-mvp-1）——
  方案验收「复习数据可重算与导出，算法版本清楚」。
- 生产 live：复习作答返回 algorithm_version=fsrs-py-6.3；答错回
  最短档 1 天 + 滚动排期新 scheduled。迁移 0038 已落生产 PG。
- 测试：域层 4（rating 映射/状态演化跨轮/失败重置/未判分）+ 集成
  （fsrs 落库断言）；既有生命周期测试显式锁模板调度器（语义回归
  保留）。

## M17-002 —— 延迟复测作答 UI 闭环（Beta 放行条件 6 收口）

- **复习出题端点**（GET /review-queue/{id}/item）：owner+公共题池中
  该概念的客观题，优先最近 20 条 attempts 未做过的，随机取一；
  answer/explanation 绝不下发（答案隔离不变式）；无可用题 409 如实。
- **attempt 回传判分**（ReviewOut.last_correct）：复习提交后 UI 显示
  答对/答错与下一轮间隔（此前只回状态——学习者看不到复习结果）。
- **Web ReviewPanel 完整作答流**：「开始复习」→ present → 取题 →
  选项+信心 → 提交（服务端判分）→ 结果徽标 + 滚动排期刷新（此前
  只有「标记已展示」——Beta 条件 6「7 天后真的能记录答题结果，
  而不只是安排提醒」由此收口）。
- 生产浏览器 E2E：sql:join 复习作答答对 → 间隔 1→2 天滚动排期，
  下一轮 scheduled 出队可见。

## M17-001 —— 全新概念冷启动：合同目标→概念推导

- **概念源三级缺省**（generate-items）：请求指定 → 蓝图概念 →
  **合同能力目标 LLM 推导**（`domain/concept_derivation.py`——目标
  拆解为可测试知识单元，concept_id 逐条校验/去重/上限 4，失败 422
  如实绝不虚构）。此前全新概念无源头（生成依赖蓝图、蓝图依赖题池
  的环死锁，M16-011 E2E 如实记录的缺口）。
- **live 契约回填**：qwen3.5 推导常产出无冒号 slug（sql-aggregation）
  ——校验放宽为冒号可选（概念 ID 本质是全链一致的稳定标识符：
  生成→入库 knowledge→蓝图聚合→掌握度均字符串匹配）。
- **生产浏览器冷启动 E2E**：全新概念合同（GROUP BY/HAVING）→ 生成
  （推导+出题 12.6s/201）→ 蓝图 complete（4 概念等值 2/2）→ 冲刺 →
  前测 UI 作答 8 题（含推导概念生成题）→ 提交 100 分 → 自动推进。
- 测试：域层 10（格式/去重/上限/失败语义/live 回填）+ 契约冷启动
  全链（stub 双调用：推导→出题→蓝图→前测答案隔离）。

## M16-012 —— App 学习冲刺面板 + /papers 生成题 500 修复

- **App 学习冲刺面板（App/Web 同步）**：学习 tab 入口卡 + 简版冲刺
  面板（合同列表/阶段链投影/推进/前后测作答与提交）。LearningGateway
  + 7 端点 DTO（kotlinx 契约一一对应）；8 个 ViewModel 守卫测试
  （确认/推进/作答/信心/提交校验/服务端分数投影/409 如实）。
- **DTO 契约坑（真机发现）**：服务端 time_budget_hours 是 float
  （48.0 形态），App DTO 声明 Int 反序列化炸 →「API 返回数据格式
  异常」；改 Double 修复（契约对齐服务端 Pydantic，不猜类型）。
- **/papers 生成题 500 修复（M16-012b，生产级回归）**：客观题生成器
  入库的题 angles 缺省 {}，/papers 列表 Angles(**{}) 解包 TypeError
  ——拥有生成题卷的用户试卷列表全 500（App 考场/Web 考场同灭）。
  修复：读侧 _angles_from_json 缺键容错为空占位（老数据兼容）+
  入库显式全键空串（新数据规范）；红绿验证回归测试。
- **真机验收（华为 EYFBB22923201473 连生产）**：入口卡 → 面板两合同
  渲染 → 推进到间隔复测（服务端 follow_up 确认）→ papers 列表
  修复后「我的课程（2）」恢复。

## M16-011 —— Web 学习冲刺浏览器 E2E + 生产 Web 镜像回归修复

- **生产 Web 镜像回归修复（关键）**：m16-production-v2 构建漏传
  `AIOS_PUBLIC_API_BASE_URL`，bundle 烘死 `http://127.0.0.1:8000`——
  登录态页面全部退化（登录卡「请稍候…」、工作台「前往登录」、学习页
  「加载失败」）。以 `=/aios` + `NEXT_PUBLIC_BASE_PATH=/aios` 重建
  m16-production-v4 并切生产（Git Bash 构建须 `MSYS_NO_PATHCONV=1`
  防 /aios 被 MSYS 转成 Windows 路径）；浏览器复核请求全部走
  `/aios/api/v1/*` 同源。
- **浏览器 E2E（生产真实 Chromium，ndtool.cn/aios）**：登录 → 新建
  学习合同 → 确认 → 冲刺推进×5（概念地图→…→后测）→ 后测 UI 作答
  4 题（选项+信心滑选）→ 提交服务端判分 100 分 → 自动进 report →
  报告面板（前测 0 → 后测 100，增益 +100；掌握度练习中/证据 4/
  独立对 2）→ 间隔复测队列 scheduled（+1 天档）——AGENTS.md 浏览器
  验收流全链通过，证据截图 artifacts/qa/e2e_01..13。
- **缺口如实记录（LEARNING_EVIDENCE_STATUS）**：全新概念 Web 冷启动
  ——generate-items 缺省取蓝图概念、蓝图缺省聚合题池，全新概念无
  源头（UI 生成先于蓝图会 422，有错误提示非静默）；留目标→概念
  推导设计。

## M16-010b/c/d —— 本地 LLM 链路三修复（生产实测驱动，PR #438）

- **部署超时传递**：出题/课程生成走 LLM_TIMEOUT_SECONDS（本地 Ollama
  冷启动 >30s 实测超时；BYOK 云端零漂移——None 回退 30s）。
- **thinking 模型 content 回退**：Ollama qwen3.5 在 /v1 下 content 空、
  正文进 reasoning_content——网关空 content 回退之。
- **Ollama native 模式（终解）**：/v1 实测 content/reasoning 双空（思考
  吃满 max_tokens；消息级 /no_think 不被模板消费）→ native /api/chat
  + think:false 0.1s 出正文；仅 llm_provider=ollama 启用。
- **生产实测**：ndtool.cn live 出题 201/16s（校验丢弃如实）；蓝图
  complete=true → 前测答案隔离下发 → 服务端判分 → 自动推进全链通过。

## M16-009 —— SQL 黄金集与离线评测门禁（升级方案 Phase 7）

- **试点学科黄金集**（eval/golden_sql_foundation.json）：SQL 基础 8 概念
  × 4 题 = 32 道人工标注 mcq（答案/难度/概念映射人工核验）——覆盖
  SELECT/WHERE/排序限行/内外连接/GROUP BY/HAVING/聚合函数。
- **离线评测脚本**（scripts/run_golden_eval.py，CI 可重复——纯本地无
  网络/LLM/DB）：蓝图等值性（全概念 complete、前后测不重叠、难度
  均值差 ≤1）；判分一致性（32 题黄金答案判对+错选判错=64 断言）；
  掌握度黄金场景（学成=mastered、复测失败=at_risk 两场景）。
- **pytest 门禁**（test_golden_eval.py 直接复用脚本 main）：任何蓝图/
  判分/掌握度规则回归在 CI 暴露。
- 方案对齐：LLM-as-judge 不作唯一评价者（黄金集人工标注）；阈值校准
  与扩科（延迟/迁移题扩充）记 EVIDENCE 后续项。


### M16-010 —— 语音学习事件闭环（升级方案 Phase 8，PR 内追加）

- 语音 live 会话终结（DELETE）落 LearningEvent（source=voice、
  event_type=voice.session_completed）——学习证据流可追溯语音学习；
  **隐私边界：只存统计摘要**（session_id/fsm 终态/事件数），不存
  原始音频与全文转写。
- GET /api/v1/learning/events：顶层学习事件流（类型/来源过滤——语音
  等无 Sprint 事件的回看面）。
- 分层验收状态（如实）：连接/ASR/TTS 实测 pass（M15 部署证据
  0.9s roundtrip）；判分→学习事件闭环 = 本次 pass（契约）；弱网/
  NAT/设备切换/打断重连 = not_executed（运维显式验收）。
- ruff 0.16.10 CI 适配（UP017/import 排序/EXE001 执行位——Windows
  git 不保留 +x 需 update-index --chmod）。

## M16-008 —— 来源证据骨架 + LLM 调用线程池化（升级方案 Phase 5）

- **来源证据表**（迁移 0037 learning_source_refs）：合同概念的检索片段
  （url/title/snippet/content_hash/license_hint/fetched_at）——许可不明
  如实标 unknown，不虚构开放许可。
- **检索 API**：POST /contracts/{id}/source-refs/search（经既有 search
  registry——local-searxng/cloud-web 多源容错，SSRF/许可边界沿用
  provider 既有防线；非法 url/空片段过滤；无可用源 503 如实）+ GET
  列表（概念过滤）。
- **出题附来源**：generate-items 调 LLM 前查概念来源，top 片段进
  prompt（题目可追溯）；无来源时如实不带引用。
- **M16-008b 安全修复（审查：event-loop starvation）**：LlmGateway.chat
  是同步 httpx——出题与课程生成两处统一 asyncio.to_thread 线程池执行
  （数十秒的 LLM 调用直调会阻塞事件循环饿死整个 API；课程生成为既有
  同款缺陷一并修复）。
- 验证：来源 API 4 测试（stub provider：入库/非法过滤/503 两路）；
  全量 6528 passed / ruff clean。

## M16-007 —— LLM 客观题生成器（打通蓝图内容层闭环）

- **域层 item_generator**：概念集 → LLM 四选一 mcq（BYOK active > 全局
  同款来源解析）；确定性校验逐条把关（选项 ≥3 且不重复、answer ∈ keys、
  题干去重、每概念数量上限、难度越界归 3）——非法题**逐条丢弃如实计数**，
  绝不让坏题污染判分（方案 Prompt 3 题目生成校验 MVP 集）。
- **API POST /contracts/{id}/generate-items**：生成题入「评估题池 ·
  {合同}」卷（每合同一卷，重复调用追加；answer 服务端权威不下发）；
  LLM 不可用 503 / 概念缺失 422 如实。
- **Web 合同卡新增「生成客观题」按钮**——题池不足时一键补齐再构建蓝图。
- **闭环验证**：生成 8 题（2 概念×4）→ 蓝图 complete=true → 前测下发
  4 题且答案隔离（LLM 打桩契约测试；live 供应商验证属运维 smoke）。
- 验证：域层 14 测试（含 stub 网关混合批丢弃计数）+ 闭环 API 测试；
  全量 6524 passed；Web typecheck/build + 334 测试。

## M16-006 —— Web 学习冲刺工作台 + 前后测提交原子化（用户入口）

- **Web /learning 页面**（导航「学习冲刺」）：合同创建（可观察能力目标
  每行一条）→ 确认 → 蓝图构建/覆盖缺口展示 → 开始冲刺 → 阶段时间线
  （推进/暂停/恢复）→ 前测/后测作答（选项点选 + 提交前信心 1-5，
  服务端判分）→ 学习报告（前后增益/概念掌握快照/未完成项诚实列出）
  → 安排间隔复测；掌握度面板（六态徽章 + 证据统计）与复习队列面板。
  Web 只提交意图——判分/状态推进全部服务端权威。
- **GET /contracts/{id}/sprints**（最新在前）——工作台按合同恢复冲刺
  面板。
- **M16-006b 安全修复（审查：race-condition/logic-bypass）**：前后测
  提交改条件更新原子绑定（WHERE 阶段匹配 AND 结果为空）——并发双
  提交仅一方生效；期间被推进/已提交一律 409，绝不绕过状态机硬改
  phase；冲突时 attempts 随事务回滚不留半截证据。
- 验证：API 7 契约测试（含 Sprint 列表序）；Web typecheck/lint/build
  + 334 测试全过；API 全量 6509 passed。

## M16-005 —— 间隔复习调度 + 判分题型解析差异修复（升级方案 Phase 6）

- **复习调度器**（domain/review_schedule.py + 迁移 0036）：默认间隔模板
  +1/+3/+7/+14/+30 天；表现调整（独立答对增长、高信心跳档 ×1.6、
  提示下答对维持、失败回最短档）；ReviewScheduler 协议留 FSRS adapter
  接入位（py-fsrs 依赖与 license 审查后）。
- **复习状态机**：scheduled→presented→attempted→completed——「展示」
  不等于「作答」，未判分作答不 completed（诚实边界）；completed 后
  自动排下一轮 scheduled（滚动复习）。
- **复习 API**：POST /sprints/{id}/follow-up/schedule（报告阶段对蓝图
  概念建队列，幂等——重复调用返回既有活跃队列）；GET /review-queue
  （到期/进行中）；present/attempt（attempt 服务端判分，落 delayed
  attempt——掌握度 mastered/at_risk 自然联动）。
- **M16-004b 安全修复（审查发现）**：题型白名单以 grading.normalize_type
  为单一事实源（归一后比对客观集）——修复 parser differential（此前
  "single"/"multiple" 入蓝图但判分器不认识 → return False 兜底 →
  「不可判题型被记为答错」的虚假证据）；前后测/复习提交前防御校验
  题型，不可判分 422 拒绝。
- 验证：调度域层 8 测试 + 复习闭环 API（建队→present→attempt 判分→
  completed+滚动排期；未复习概念可见/已复习按新间隔移出窗口）+ 幂等
  回归；全量 6508 passed / ruff clean。

## M16-004 —— Sprint 编排：评估蓝图 + 等值前后测 + 报告（升级方案 Phase 4）

- **评估蓝图**（domain/assessment_blueprint.py + 迁移 0035）：按概念从
  owner 题池（定制课程卷+公共卷客观题）分配前测/后测题——**等值不重叠**
  （难度奇偶配平；后测绝不复用前测原题，方案核心验收）；题量不足如实
  partial + gaps（不虚报完整）。API：POST /contracts/{id}/blueprint/build
  （幂等重建）+ GET blueprint。
- **Sprint 前后测**：GET /sprints/{id}/assessment?phase=baseline|posttest
  下发题目公开面（answer/explanation 绝不下发——答案隔离不变式）；
  阶段前置校验（不在对应阶段 409）。
- **提交判分编排**：POST .../assessment/{phase}/submit——服务端
  grade_answer 三态判分 → 每题落 LearningAttempt 证据（context=
  题型:阶段）→ 绑定 baseline/posttest_result → 自动推进阶段；重复
  提交 409（证据不可覆盖，重考=新 Sprint）。
- **Sprint 报告**：GET /sprints/{id}/report——前后测对比+增益、按概念
  掌握快照（attempts 实时重算）、未完成项诚实列出（报告未就绪 409，
  绝不虚构掌握结论）。
- 验证：蓝图域层 7 测试（等值不重叠/配平/不足如实/概念独立划分）+
  编排 API 5 测试（全链：蓝图→前测隔离下发→判分→推进→后测不重叠→
  报告增益）；全量 6498 passed / ruff clean。

## M16-003 —— 教学微循环与自适应练习策略（升级方案 Phase 3）

- **微循环策略引擎**（domain/practice_loop.py，纯函数无状态可复算）：
  8 步骨架 first_attempt→minimal_explanation→worked_example→
  contrast_case→recall_practice→faded_practice→independent_practice→
  exit_ticket——学生先尝试后解释（测试效应）；未判分不推进（诚实状态）。
- **六类错误标签定向再教学**：missing_knowledge→先决复查 / confusion→
  对比案例 / procedure_error→worked example / reasoning_gap→最小解释 /
  careless→自查清单（不重教内容）/ material_failure→换来源；反馈策略
  由域层独占，LLM 只产解释与题目内容。
- **有目的交错**（非随机）：仅达到基础掌握（practicing+）的概念参与，
  按易混淆关系交替出列（促「何时用哪个」判断）；未达标概念走各自
  微循环。
- API：POST /learning/practice/next-step（决策）+ /practice/interleave-plan
  （交错序）；步骤历史由调用方存 LearningEvent（可审计可恢复）。
- 验证：域层 17 测试（含完整微循环 E2E：先试→混淆错误→对比再教学→
  重试→独立→出口）+ API 契约 1；全量 6486 passed / ruff clean。

## M16-002 —— 作答证据 + 概念掌握度 MVP（升级方案 Phase 2）

- **Attempt 证据**（迁移 0034 learning_attempts）：判分三态（correct
  可空=未判分不折算）、提交前信心 1-5、耗时、提示次数、独立/延迟/
  迁移标记、错误类型标签、作答上下文（题型/阶段）。API：
  POST/GET /api/v1/learning/attempts。
- **掌握度证据状态机**（domain/mastery.py，可解释规则 MVP）：unknown →
  emerging → practicing → provisional → mastered；延迟/迁移复测失败 →
  at_risk。规则要点：同一题型反复答对不升 provisional（需 ≥3 独立正确
  + ≥2 不同上下文）；mastered 需延迟或迁移独立证据；提示作答与独立
  作答区分；高信心错误（confidence≥4 且错）可检测为误概念信号。
- **ConceptMastery 不落表**——派生视图由 derive_mastery 从原始 attempts
  实时重算（幂等：同证据恒同输出）。API：GET /api/v1/learning/mastery
  [/{concept_id}] 返回状态+关键统计（estimator_version 标注规则版本）。
- 阈值为 MVP 事先声明值（黄金集校准前，见 LEARNING_EVIDENCE_STATUS）。
- 验证：域层 11 测试（穷举状态链/时间序敏感降级/确定性）+ API 契约
  6 测试（三态落库/全状态链经 API/概览聚合）；全量 6468 passed / ruff
  clean。

## M16-001 —— 学习合同 / Sprint 状态机 / 学习事件（升级方案 Phase 1）

- **LearningContract**：可观察能力目标（1-8 条「给定 X 能在 Z 标准下完成
  Y」）+ 范围/排除项/先验/时间预算/通过标准 + 四模式（exam_sprint/
  intro/project/research）；确认仅经用户显式 /confirm（confirmed_at 唯一
  写入口，LLM 无权代确认，重复确认幂等）。
- **Sprint 状态机**：11 阶段单向链 created→…→follow_up（域层穷举 121
  组合，全非法跳段/回退拒绝）；同状态推进幂等 no-op；暂停/恢复独立于
  主线（进行中可暂停、恢复不丢证据）；REPLANNABLE 阶段外拒绝改范围。
- **LearningEvent**：幂等键全局唯一去重（重复提交返回既有事件）；source
  （api/llm/voice/system）+ trace_id + privacy_class 审计字段；Sprint
  事件流含合同级事件（contract.confirmed 等）。
- 迁移 0033 三表（owner_id 可空=本地模式无主写，与考试/草稿既有语义
  一致）；API /api/v1/learning/contracts|sprints|events（归属门与考试
  同款：auth on 严格 owner，本地无主可见）。
- 治理：新增 `docs/LEARNING_EVIDENCE_STATUS.md`（实现/验证状态分离）；
  ROADMAP 增 M16 节（Phase 0-8）。验证：域层+契约 13 测试新绿，全量
  6451 passed / ruff clean；PG 迁移 job 与生产部署 not_executed（按
  方案不自动部署）。
- **M16-001b 安全修复（提交前审查发现）**：学习事件幂等键改租户命名
  空间作用域（idem_scope_key = "{owner}#{用户键}" 承载唯一约束）——
  修复跨租户同键 IDOR（B 用 A 的键读到 A 的事件）与键预占压制（B 先
  占键吞掉 A 的事件）；补双用户同键隔离回归测试。

## M15-025 —— App 考场审阅独立入口 + 设置菜单化 + 多厂商密钥列表 + LLM 本机代理修复

- **App「考场审阅」独立标签**（用户实测找不到入口）：底栏新增第 6 个
  tab（首页/学习/考场/工作台/语音/设置，与 Web 考场审阅导航对齐）——
  全部考试记录（跨卷历次成绩 + 审阅报告回看）+ 选择试卷开考 + 未完成
  考试恢复提示；数据复用 StudyViewModel（papers + /exams/history）。
- **设置页菜单化重构**（用户反馈"应做成列表，点开再展开"）：根页 =
  账号卡片 + 设置菜单列表（每行标题 + 动态状态副标题 + › 箭头），点击
  进入子页（AI 密钥 / API 地址 / 隐私路由 / API 状态 / 治理发布 /
  应用更新 / 数据与安全），返回键回根页。
- **多厂商 AI 密钥列表**（用户核心诉求"支持多少列多少、配没配一目了
  然"）：预设厂商全列（DeepSeek/OpenAI/智谱 GLM/Kimi/Agnes Hub/硅基
  流动/自定义），每行状态徽章（使用中/已配置/未配置）；点开厂商展开
  配置表单（endpoint 预填 + 密钥 + 模型在线获取列表选择）；已配置可
  随时「切换/删除」，同厂商多配置并存；未匹配预设的自定义厂商单独
  分组。真机全状态流转实测（保存→使用中→第二家→切换→删除→服务端
  核对清空）。
- **修复：本机 LLM 端点被出网代理劫持**（生产实例）：LLM_OUTBOUND_PROXY
  经 httpx HTTPTransport(proxy=) 对 host.docker.internal 也生效——VPS
  隧道掉线时连本机 Ollama 都 ConnectError，无 BYOK 用户定制课程全灭。
  本机端点（loopback + host.docker.internal/gateway.docker.internal）
  现在直连（不读环境代理也不套出网代理）；补回归测试。
- **修复：切 API 地址后 tab 页残留旧错误态**：学习/考场页 VM 随
  backstack 复用不重跑 init，进入标签时主动刷新（LaunchedEffect）。
- **debug 构建包名后缀 .debug**：与真机已装 release 正式包共存（此前
  签名不同无法覆盖安装，只能卸正式包破坏登录态）。
- **部署事实记录**：公共入口迁移至 https://ndtool.cn/aios（VPS 同域
  并站，/aios 子路径经 frps 到家机；App 端 base URL 需填
  https://ndtool.cn/aios）；真机公网链路全功能验证通过（登录/考场
  历史/审阅报告/开考）。

## M15-022 —— App 端工作台 + 首页搜索框（与 Web 全面对齐）

- **App 新增「工作台」**（与 Web /progress 同口径）：底栏新 tab——
  三统计卡（今日任务/薄弱概念/可练试卷）+ 任务分组（新学/复习/错题
  重测，含每条原因）+ 空态引导；数据 /student/daily-plan +
  /student/states + papers 三源并行容错（单源失败不拖垮整页）。
- **首页搜索框**（与 Web 首页同形态）：底栏「搜索」移入首页搜索框
  （路由保留）。
- 契约坑（真实 payload 实证）：服务端 Python float 序列化
  `"priority": 2.0`——DTO 用 Int 解析必失败（同 M15-011 教训的数值
  变体）；新增真实 payload JVM 契约测试锁定。
## M15-021 —— Web 设置导航入口补齐（用户实测不可见）+ 学习库我的课程分组

- **Web 导航新增「设置」**：/settings 页面（多厂商 AI 密钥管理）早已
  存在但导航无入口——用户在网页端找不到配置 API 密钥的地方（用户
  实测反馈）。桌面 header 与移动底栏同步可见，与 App 端功能对齐。
- **学习库「我的课程」分组**：Web /library 与 App 学习页同口径——
  materialize 定制卷置顶分组（PaperSummary.mine），公共试卷随后。
- 教训入记忆：Web 新增页面必须同时加导航入口（页面存在 ≠ 可发现）。

## v0.1.9（versionCode 10）

- **修复云端 LLM 课程生成在 App 端必超时**（M15-019e）：OkHttp 读
  超时 20s→180s——真实云端模型生成完整课程需 30-120s（真机实测
  Agnes 8 章 ~60s，此前 App 20s 先于服务端失败）。

## v0.1.8（versionCode 9）

- **多厂商 LLM 密钥库**（M15-018）：设置页可保存多家厂商（DeepSeek/
  OpenAI/Agnes…各带名称/密钥/接口地址/模型名+获取列表）一键切换，
  判分即时走当前选中厂商；最多 8 家。
- **错误提示如实化**（M15-019b）：服务端具体错误文案直接透出（如
  「当前支持的主题：…」），不再一律显示「API 返回数据格式异常」。
- **任意主题定制课程**（M15-019，服务端已上线）：概念图没覆盖的
  主题由 LLM（你的厂商密钥）动态生成课程——App 定制课程页直接受益。

## M15-018/019 —— 多厂商 LLM 密钥库 + 任意主题 LLM 动态课程生成 + 全端同步

- **M15-018 多厂商密钥库**（回应「同时填几个厂商密钥自由切换」）：
  - 服务端 `user_llm_profiles` 表（迁移 0031，每用户最多 8 条、恰一条
    激活；存量单槽自动迁入为「默认」条）；`POST/PUT/DELETE
    /me/ai-keys/llm/profiles[...]` + `/{id}/activate`（审计脱敏）；
    判分 resolver 取 active 条；旧单槽 GET/PUT/DELETE 兼容封装。
  - **App**：设置页「我的 AI 密钥（多厂商）」——厂商列表（使用中/
    切换/删除）+ 添加表单（名称/密钥/接口地址/模型名+获取列表）。
  - **Web 新增 /settings 页**（两端同步——用户指令）：同口径多厂商
    管理 + 模型列表点选。
- **M15-019 LLM 动态课程生成**（回应「只有 SQL 一个概念图，其他主题
  全被 422 拒绝」）：goal 无概念匹配时走 LLM 兜底生成概念集+章节+
  评估（`llm_course_generator`——严格 JSON 解析、4-8 章校验、plan 与
  DAG 版同形态故 materialize/判分链零改动）；LLM 来源 **BYOK active
  条优先**、回落服务端全局；LLM 不可用才 422（附概念图主题引导）。
- **M15-019b Android 错误文案修复**（真机实测「填完密钥后定制课程报
  API 返回数据格式异常」根因）：HttpException 解析 `{"detail": "..."}`
  纯字符串形态透出为 userMessage（与 Web 同口径）——422 的「当前支持
  主题」引导、502「接口地址不可达」等不再被吞成通用文案；数组/非
  JSON 形态仍走固定脱敏文案（不泄漏 URL/header/底层异常）。

## v0.1.7（versionCode 8）

- **App 端定制课程闭环**（M15-017/017b/017c）：首页「定制课程（说出
  想学的）」→ 输入主题/学科/行业 → 章节方案 → 一键生成私有试卷开练。
  学科名自然表述直接命中（subject 匹配）；无匹配主题如实列出当前
  支持范围引导。
- **模型列表最新优先**（M15-016b）+ materialize DTO 对齐（017c）。

## M15-017c —— App materialize DTO 对齐服务端 paper_id（真机实测暴露）

materialize 响应真实字段为 {paper_id, question_count, title}，App DTO
误写 id——「生成试卷并开练」解析必失败（M15-011 同类：字段名必须以
服务端真实 payload 为准）。对齐后真机全链验证通过：定制课程 → 生成
4 章方案 → 一键开练 → 自动跳学习页「我的课程」出现私有卷。

## v0.2.1（versionCode 12）

- **考场审阅历史**（M15-023）：学习页每张试卷卡新增「历史成绩」区
  （该卷历次得分/日期）+「查看报告」直达审阅报告页——此前交卷即
  失联，现在随时回看（含得分/待复核/概念掌握）。
## M15-023 —— 考场审阅历史（两端）：历次成绩 + 随时回看审阅报告

- **服务端** `GET /api/v1/exams/history`：当前用户考试列表（含 submission
  摘要——分数/对错计数/提交时间；归属隔离与他人不可见）。
- **App 学习页**：每张试卷卡新增「历史成绩」区——该卷历次得分/日期 +
  「查看报告」直达审阅报告页（此前 App 只能在交卷瞬间看一次报告，
  Web 端也无处回看历史——两端同补）。
- 生产实证：probe 用户 3 条历史（1 份已交卷报告可回看）；真机全链
  「历史成绩（3）→ 查看报告 → 考试审阅页（得分/待复核/概念掌握）」。

# Changelog
# Changelog
## v0.3.0（versionCode 13）—— 学习模式 + 语音全链上线

- **学习模式（先学习再考试）**：试卷卡「学习模式」→ 逐章学习目标
  与练一练 → 学完去考试（M15-024）。
- **语音引擎上线**：TTS CosyVoice + ASR FunASR 全链打通（生产
  实测 roundtrip 0.9s）；provider 空串 422 根修。
- 迁移 0032（materialized_paper_id 反查学习材料）。

# Changelog
## M15-024/024b —— 学习模式 + 语音引擎上线（TTS 全链打通）

- **根因**（用户核心反馈「学习系统应该先学习再考试，不是只有考试
  系统」）：课程定制 materialize 直接产卷进考试，无学习阶段——学习
  材料已在课程 plan（章节目标/概念解释/评估要点）但两端都无消费视图。
- **服务端** `GET /papers/{id}/study`：学习视图——按章组织（标题/
  学习目标/评估要点/该章练习题归属），materialized_paper_id 反查
  课程 plan（迁移 0032 + 存量回填）；非材料卷 404 如实。
- **App 学习模式页**：试卷卡「学习模式（先学习）」→ 章节卡（目标+
  练一练要点）→ 上一章/下一章 → 学完「去考试」；「直接考试」按钮
  保留（两入口并存）。
- **Web /study/[paperId]**：学习库我的课程卷加「学习模式」入口，
  同款章节学习流。
- **语音引擎部署完成**（M15-024b）：
  - WSL systemd 服务（aios-funasr + aios-cosyvoice，恒存重启自愈）
    + netsh portproxy 转发（host.docker.internal 可达 WSL 引擎）；
  - **TTS CosyVoice 全链实测打通**（synthesize → 200 audio/wav 55KB
    真实音频）；ASR FunASR 模型下载中（SenseVoiceSmall ModelScope）；
  - 根修 provider 空串 422：compose 空串 → pydantic before-validator
    → None（用模式默认，不再被当未知 provider 名）。

## v0.2.0（versionCode 11）

- **App 端「工作台」**（M15-022）：底栏新 tab——今日任务/薄弱概念/
  可练试卷三统计 + 任务分组（新学/复习/错题重测含原因），与 Web
  工作台同口径。
- **首页搜索框**（与 Web 首页同形态）；底栏「搜索」移入首页。

## M15-016b/017 —— 模型列表最新优先 + App 端定制课程闭环（回归初衷）

- **M15-016b 模型列表最新优先**：/models 带 created 时间戳的平台按
  时间降序（无时间戳保持平台序——主流平台本身最新在前）；保持首见
  去重。
- **M15-017 App 端定制课程闭环**（回应「首页找不到定制课程入口，
  背离初衷」）：
  - 首页快速入口第一位新增「定制课程（说出想学的）」；
  - 新增定制课程页：输入学习目标（主题/学科/行业）→ 生成章节方案
    （章号/标题/难度/评估题干）→「生成试卷并开练」一键 materialize
    成私有练习卷并跳转学习页——核心循环「说目标→得课程→开练」在
    手机上完整闭环（此前仅 Web 端有入口）；
  - 服务端 422（目标无概念匹配）detail 附带当前概念图支持的主题
    列表，App 如实展示引导换可匹配目标（不虚构空课程）。
- **核对结论（如实）**：任意主题的 LLM 动态课程生成（goal→LLM 生成
  概念图+课程，摆脱「仅限已发布 DAG」约束）列入 M15-018——当前
  生成制为概念 DAG 匹配制，生产已发布概念图为「SQL 数据分析入门」。

## v0.1.6（versionCode 7）

- **模型名自动获取列表选择**（M15-016）：模型名输入旁「获取列表」
  按钮——服务端代理探测您自带 LLM 服务的模型列表（OpenAI 兼容
  /models），点选回填；未保存即可探测（取当前输入的密钥/地址）。

## M15-016 —— 模型名自动获取列表选择（App 端）

- **服务端** `POST /api/v1/me/ai-keys/llm/models`：服务端代理探测
  用户自带 LLM 服务的 OpenAI 兼容 `GET {endpoint}/models`（App 不直连
  ——endpoint 经同款 SSRF 校验/规范化；密钥只在本请求内使用不落库；
  401/不可达/非兼容负载如实脱敏透传；列表去重排序截断 100）。
- **App 端**：模型名输入旁「获取列表」按钮——取当前输入的密钥/接口
  地址（未保存即可探测）→ 列表按钮点选回填（>8 个折叠提示手动输入）。
- 测试：探测 3 契约（成功/SSRF 拒绝/缺输入 422）+ 全量 6446 passed；
  Android testDebugUnitTest + lintDebug 全绿。

## v0.1.5（versionCode 6）

- **个人 AI 密钥收敛为单主模型（LLM）槽位并真正生效**（M15-015/015b/015c）：
  - 本地语音已部署——移除个人云语音槽位，只保留「主模型（LLM）」
    （产品决策 2026-10-19）；
  - 判分即时生效：配了个人密钥，自己的答题判分走自己的云模型
    （UserAwareRubricJudge 请求级装配）；
  - 可选接口地址/模型名（指向 DeepSeek/OpenAI 等 OpenAI 兼容服务；
    不填沿用服务器网关）；
  - SSRF 三层防线：内网地址/域名拒绝（422）+ 请求时复验 + URL
    规范化重建。
- 服务端配套 M15-015 全量已先行生产上线（api m15-015）。

## M15-015c —— SSRF 纵深加固（TOCTOU 复验 + 规范化重建）

- **TOCTOU 复验**：`build_personal` 请求构建时经
  `normalize_personal_endpoint` 复验——库中 endpoint 被旁路改动（直改
  库/未来代码路径绕过 PUT）同样被拦（回落全局 judge，不阻断判分）。
- **parser-differential 根除**：校验通过即返回校验器重建的规范形态
  `scheme://hostname[:port]path`（剥 userinfo/query/fragment）——实际
  请求使用重建串，校验对象与请求对象严格一致。
- **异常层次**：`PersonalEndpointRejected`（领域级）+ PUT 转 422；
  llm 层直接复用领域函数（无 web 异常依赖）。
- 测试：规范化重建断言（userinfo 剥离）+ 旁路改动拒绝（mock 复验
  路径）——13 passed。

## M15-015b —— BYOK 安全修复（安全审查 4 项发现处置）

- **SSRF 缓解**（真实缺陷）：个人 LLM endpoint 为任一登录用户可填、
  服务端会主动请求的 URL——PUT 时结构化校验：仅 http/https、拒
  环回/私网/链路本地/保留/未指定 IP 直填、拒 localhost /
  host.docker.internal / *.local 恒内网域名（422 不落库）；新增
  SSRF 回归测试（8 非法 + 1 合法放行）。残余面 = 公有域名 DNS
  重绑定（低风险，注释明示）。
- **DoS 缓解**（真实缺陷）：per-config judge 缓存加 128 条 LRU
  上限（恶意换 key 刷缓存条目耗尽内存的路径封死）。
- **判分完整性明示**（架构语义）：UserAwareRubricJudge 注释明示
  BYOK 信任语义（自带模型判自己的卷=自担信任；判分管道与落库仍
  全程服务端；部署方可经 RUBRIC_JUDGE 关闭 llm 判分整体退出）。

## M15-015 —— 个人密钥收敛为单 LLM 槽位并真正生效（BYOK 判分）

- **产品收敛**（用户指令：本地语音无需密钥）：个人层只做主模型 LLM
  槽位（移除 asr_cloud/tts_cloud 个人槽——全局层仍三槽位）；App 卡片
  改「我的 AI 密钥（主模型）」。
- **个人 LLM 可选路由**：`user_ai_keys` 加 endpoint/model 明文列
  （迁移 0030）——自带密钥指向自己的 OpenAI 兼容云服务（如
  DeepSeek）；空 = 沿用服务端网关（同网关不同 key）。
- **判分真正生效**：`UserAwareRubricJudge` 包装器 + 请求级 contextvar
  ——submit 路由经 `personal_judge_scope` 解析个人配置并构建 per-key
  judge（per-config 缓存）；判分域（rubric_grader/judge_question）
  零改动。effect 由 saved → hot。
- App UI：单卡三输入（密钥必填/接口地址选填/模型名选填）。
- 测试：BYOK 契约 6 + 包装器 4 + Android ViewModel 5；全量
  services/api 6440 passed。

## v0.1.4（versionCode 5）

- **个人 AI 密钥（BYOK）App 端入口**（M15-014）：设置页新增「我的
  AI 密钥」卡——三槽位（云语音识别/云语音合成/LLM）加密保存（仅
  自己的请求使用，明文永不回显）；云语音密钥立即生效，LLM 密钥
  保存待后续判分惰性化生效。
- **更新下载双通道**（M15-013）：更新卡新增「备用下载地址」入口
  （主通道 ndtool.cn 国内直连，回退 AtomGit）。
- 服务端配套（M15-008/011/013/014 已先行上线）。

## M15-014 —— 个人 AI 密钥（BYOK）：App 端填写，仅自己的请求使用

- **定位澄清**（回应「个人 API 密钥不能在 App 端填吗」）：两层密钥
  ——全局部署密钥（M15-008，admin 网页治理页）与**个人密钥**
  （本批，学习者在 App 设置页填，只影响自己的请求装配）。
- **服务端**：`user_ai_keys` 表（user_id+slot 联合 PK，迁移 0029）；
  `GET/PUT/DELETE /api/v1/me/ai-keys`（require_user + 审计脱敏 +
  明文永不回显）；装配优先级 **个人 > 全局在线槽位 > 部署 env**
  （resolver 扩 user 维度，voice 云 ASR/TTS 请求级生效）。
- **Android 设置页**：新增「我的 AI 密钥」卡（登录后显示）——三槽位
  状态（尾 4 位）/加密保存/删除；LLM 槽位如实标注「保存待后续生效」
  （判分器为 app 级装配，per-user 判分随惰性化改造）。
- 测试：服务端 6 契约用例（门禁/归属隔离/不回显/审计/resolver
  优先级）+ Android ViewModel 5 用例；全量 services/api 6436 passed
  （注：test_draft_ownership 一用例存在既有顺序敏感 flaky，复跑绿，
  非本批回归）。

## M15-013 —— 双仓分发第二阶段：AtomGit 镜像 + latest-app 多通道 fallback

- **AtomGit 双仓**：hongfu/ai-learning-os 公开镜像仓（main + 全部
  v* tags fast-forward 推送）；v0.1.3 Release + APK/manifest 资产
  上线（匿名 GET 下载实测 sha256 一致；AtomGit Release 对 HEAD 请求
  401 属平台行为，GET 正常）。
- **latest-app 多通道**：新增
  `AIOS_LATEST_ANDROID/HARMONY_DOWNLOAD_URL_FALLBACK` env 槽位 +
  响应 `download_url_fallback`/`downloadUrlFallback`（可空 = 单通道
  语义不变；compose 两文件加槽位并按 M14-96 守卫更新 pin）。
- **Android 回退入口**：更新卡新增「备用下载地址」按钮（浏览器
  intent 无失败回执，双入口比假自动回退更诚实）；DTO/域模型/判定层
  fallback 全链 + 单测。
- 生产布局：主通道 ndtool.cn/android（VPS 国内直连）、回退 AtomGit
  Release（国内可达）、GitHub Releases 保留为开发主仓发布面。

## M15-012 —— 国内下载通道收束 + 生产 Web basePath 修复

- **国内 APK 分发**（回应「国内优先」需求，第一阶段）：生产
  latest-app `download_url` 切换至 VPS 既有公共下载面
  `https://ndtool.cn/android/...`（M14-176 通道，不经 frp 家机隧道，
  国内直连）；v0.1.3 APK 上线该通道（sha256 与 GitHub Releases 一致，
  全量下载复核）。所有已装客户端（v0.1.0~v0.1.3）检查更新即走国内源。
- **发布同步脚本** `tools/android_release/publish_to_ndtool.py`：
  gh 下载 Release 资产 → sha256 校验 → scp 上线 → VPS 端复算，
  fail-closed；每版发布后一键执行。
- **生产 Web basePath 修复（事故）**：滚动 m15-012 web 镜像时漏传
  `NEXT_PUBLIC_BASE_PATH=/aios`（Git Bash 下 MSYS 路径转换会吞
  `/aios`，须 `MSYS_NO_PATHCONV=1` 前置——PUBLIC_EDGE_DEPLOYMENT 文档
  的「Docker --build-arg 不受影响」断言在本机不成立，已实证并修正
  构建命令），致 `/aios` 页面 404；按文档参数重建后恢复（/aios、
  /aios/login、/aios/governance 全 200，治理页含 M15-008「AI 能力」
  tab 一并上线）。
- 第二阶段（待用户 AtomGit 仓库地址）：双仓镜像 + latest-app 多通道
  fallback 字段 + Android 客户端下载回退（v0.1.4）。

## M15-008 —— AI 能力密钥治理（admin-only 在线配置三槽位）

- **服务端**：`ai_provider_secrets` 表（AUTH_SECRET 派生密钥 HKDF+
  AES-256-GCM 加密落库，仅存尾 4 位脱敏）；`GET/PUT/DELETE
  /api/v1/admin/ai-providers[/{slot}]`（require_admin + 审计——载荷只含
  脱敏状态，明文/密文永不出现）；密钥全文任何响应都不回显。
- **装配热生效**：`resolve_provider_key(app, slot)` DB 在线密钥优先、
  回退 env；云 ASR/TTS 按请求装配（写入即生效）；llm judge 构建挪入
  lifespan（在线填写后重启容器生效，状态页如实标注）。
- **Web 治理中心**：新增「AI 能力」tab——三槽位状态/在线填写/删除回
  退 env + 生效语义说明。
- 测试：11 个新契约用例（加密往返/损坏 fail-closed/门禁 403/白名单
  422/不回显/审计脱敏/resolver 优先级）+ 全量 6404 passed。
- 依赖：services/api 增加 cryptography>=44。

## M15-011 —— 修复「检查更新」全系报「API 返回数据格式异常」（latest-app 字段名不匹配）

- **根因（真机 v0.1.3 复现）**：服务端 `/api/v1/meta/latest-app` 自
  M15-006 起响应字段为 snake_case（version_code/download_url），而
  Android 客户端 `LatestAppResponse` DTO 误写 camelCase 无
  @SerialName——v0.1.0~v0.1.3 全系「检查更新」反序列化必失败
  （BAD_RESPONSE）。此前 M15-006 的「闭环验证」只到 UpdateCheckEvaluator
  纯逻辑单测层，DTO↔服务端 payload 的契约级解析从未被测试覆盖。
- **服务端热修（救已发布包）**：`LatestAppOut` 同时输出 snake_case 与
  camelCase 字段（构造点保证等值）；旧客户端 kotlinx
  ignoreUnknownKeys=true 忽略多余字段命中 camel 字段，立即恢复。
- **客户端对齐**：DTO 加 `@SerialName("version_code"/"download_url")`
  对齐契约口径；新增契约回归（服务端真实 payload 双字段解析 + 纯
  snake_case 亦兼容——服务端未来撤兼容通道不破客户端）。
- 验证：pytest test_meta_latest_app 7 passed；Android testDebugUnitTest
  全绿。

## M15-010 —— v0.1.3：修复「记住密码」真机不落盘（caller-provided IV）

- **根因（真机 instrumented test 实锤）**：AndroidKeyStore 密钥不允许
  「加密时」由调用方提供 IV——`KeystoreCredentialVault.cipher()` 在
  ENCRYPT 模式预生成 IV 传入 `init()`，抛
  `InvalidAlgorithmParameterException: Caller-provided IV not permitted`，
  被 `catch (_: Throwable)` 吞掉 → `remembered_credentials.bin` 静默
  不落盘（v0.1.1/v0.1.2 真机「记住密码」全失效；JVM 单测走 FakeVault
  覆盖不到 Keystore 路径）。
- **修复**：对齐 `KeystoreTokenStore`——加密 `init(mode, key)` 由
  Keystore 生成 IV（`cipher.iv` 事后读）；解密才传 caller IV（允许）。
- **回归防线**：新增 instrumented 测试
  `CredentialVaultDiagTest`（真机 save→load→clear 往返——JVM 测不到
  的 Keystore 行为首次入防）+ androidTest 依赖。
- **真机验证（MGA-AL00，v0.1.3 debug）**：登录 → vault 落盘 61B ✓ →
  冷启动登录态保持（token 恢复）✓ → 退出重登后预填 ✓ → 预填凭据
  一键登录成功 ✓。
- versionCode 3→4 / versionName 0.1.2→0.1.3。

## M15-007 —— 产品审计二批（真机实测反馈四项整改）+ v0.1.1 发布

- **PR #388**（用户真机 v0.1.0 实测反馈）：
  - **首页信息架构**：技术卡（当前用户/API 状态/治理入口）收纳进
    「设置」页；首页 = 登录引导卡 / 三步上手引导卡（可关闭记忆）/
    我的学习 + 语音快速入口；移除开发期「当前边界」文案。
  - **记住密码**：登录页勾选（默认开）→ CredentialVault（Android
    Keystore AES-GCM 加密落盘）→ 下次预填；取消勾选即抹除；
    vault 故障 fail-open 不阻断登录。
  - **学习页「我的课程」**：服务端 `PaperOut.mine`
    （list_papers_with_owner 附带归属，可见性语义不变）；学习页
    mine 分组为主 + 空态引导去 Web 定制；公共试卷默认收起。
    生产种子卷（函数与导数基础/算法复杂度入门）随部署清理。
  - **上手引导**：移动端三步引导卡（定制课程→开练→错因报告）。
- **v0.1.1（versionCode 2）**：经 M15-006 流水线发布（Release
  pre-release）；tag↔版本一致性门禁**首次实战拦截错位 tag**
  （stale fetch 导致 tag 打在旧 commit——门禁拒绝后重打通过）；
  生产滚动 m15-007-production + latest-app 透出 v0.1.1。
- 验证：Android **360 tests / 0 failures** + lint；服务端 mine
  契约测试（materialize 闭环 + 双用户交叉）。
- **M15-008 计划**（API 密钥配置——用户两次提出）：治理中心
  「AI 能力与密钥」页（admin-only：状态脱敏展示 + 在线填写加密
  落库热生效）；Harmony 端对齐列 M15-009。全面对账见
  `docs/evidence/m15-007-product-audit2/README.md`。
## M15-006 —— 发布渠道 + 应用内更新检查（GitHub Releases 首发 v0.1.0）

- **应用内更新检查**（#382）：服务端 `GET /api/v1/meta/latest-app`
  （env 三项齐全才透出，缺任一 404 如实；认证豁免——登录前可用）
  + Android 设置页「应用更新」（手动检查 + versionCode 判定 +
  浏览器下载；无静默安装权限诉求）。356 tests / 0 failures。
- **CI 发布流水线**（#383-#386 四轮迭代）：tag `v*` → Secrets
  签名（四项前置守卫）→ verify_artifact fail-closed 门禁 →
  tag↔版本一致性门禁 → `gh release create --prerelease`。实证修复：
  CI apksigner 的 `V3.0 Signer:` DN 行格式兼容（安全语义不变）。
- **首发 v0.1.0**（2026-10-18）：Release 附签名 APK（v2+v3）+
  manifest.json；**下载回传 sha256 逐字节一致**（bfde3fa6…）。
  下载地址见 Release 页（prerelease——未经 M14-237 公网门禁，
  诚实边界保持）。
- **生产接线**（收尾 PR）：compose api env +6 槽位
  （LATEST_ANDROID/HARMONY_*）+ rc-smoke 键集同步 + pin 第七次
  显式更新；MOBILE_DISTRIBUTION.md 补 §4b 分发源决策。
- 证据：`docs/evidence/m15-006-release-channel/README.md`。
## M15 真机验证收口 + M15 产品审计系列（001~004）汇总补录

- **补录说明（诚实记录）**：M15-001~004（#371-#380）各切片的
  CHANGELOG 条目此前因锚点失配静默未入册（replace 无 assert，
  本切片已修复该写法缺陷）；系列详情以 PROJECT_STATUS 各任务
  快照与 `docs/evidence/m15-*` 证据目录为准。系列一览：
  Web 产品闭环（搜索/定制课程 CTA/materialize 成卷/三步引导，
  #371）→ Android 注册（#372/#374）→ Harmony 注册（#376/#377）
  → 两端首启连接引导（#379/#380）。
- **真机验证收口（本切片，Huawei MGA-AL00 adb）**：M15-002 注册
  六点全过（双模式 FilterChip / 引导文案 / 动态按钮 / **负例
  409「用户名已被注册」** / **正例注册 201→自动登录→首页身份**
  / 退出登录）；M15-004 首启四点全过（banner 渲染→跳设置→
  保存生效→回首页 banner 消失+健康正常）。此前仅有单测+编译
  验证——本切片补齐设备级实证（验收栈：隔离 PG 测试库 + 假
  AUTH_SECRET + LAN 18000）。
- **生产复核**（Docker 恢复窗口内）：彩排栈 7/7 healthy、镜像
  核实 m15-001-production（移动端改动无需重建）、recovery
  dry-run **OK**、双语音引擎恢复 HTTP 200；随后 Docker/WSL
  再次失联为既有基础设施问题（另一智能体域），非代码回归，
  recovery 工具可幂等收敛。
- **待查异常登记**：退出登录后首页「登录」按钮对 adb tap
  无响应（force-stop 后恢复）——未定位根因，后续切片排查。
- 证据：`docs/evidence/m15-realdevice-verification/README.md`。
## M14-272f — 服务端语音链路真实端到端验收（LiveKit+FunASR 实证 + 三处真实缺陷修复）

- **范围**：M14-272 验收批——本机真实端到端：发布者（LiveKit
  Python SDK，24 kHz 中文 WAV 样本）→ dev LiveKit（一次性容器）
  → 服务端订阅者（voice_entrypoint 管线，真实连接）→ 有界帧
  通道 → close 四段关停 → FunASR 真实 HTTP 转写 → 服务端权威
  transcript。**两次运行 verdict=PASS**（256 帧/245760 字节/
  转写文本「希望你以后能够做到比」——样本真实中文语音）。
- **验收中发现并修复三处 fake-only 盲区缺陷**：
  1. `voice_runtime.py`：livekit>=1.1 的 `AudioStream` 迭代产出
     `AudioFrameEvent`（帧在 `.frame`）——M14-256 适配层直转导致
     下游 `frame.data` AttributeError、帧全部被计为无效（零帧
     入界）。修复：适配层解包 `getattr(item, "frame", item)`
     （+回归测试，帧对象仍直转不复制）。
  2. `voice_frame_channel.py`：SDK 帧常为 **int16 memoryview**
     ——`len()` 是样本数、`bytes()` 归一后翻倍，入账/出账不对称
     出现**负缓冲字节账目**。修复：计账恒用归一后字节数
     （+int16 memoryview 回归测试）。
  3. `voice_pipeline_entry.py`：通道交付裸 PCM 而转写端点按 wav
     解析——发送前按 sample_rate/channels 包装 RIFF 容器头
     （参数可注入，默认 48k mono）。
- **契约一致性修正**：live 路由前缀统一 `/api/v1/voice/
  live-sessions`（与主 voice 路由同层——验收实测发现）。
- **新增 `tools/voice/e2e_voice_pipeline_probe.py`**：可复现验收
  harness（鲁棒 RIFF 解析含 float32→int16；发布-订阅-转写全链
  断言；JSON 证据输出）。
- 验证（canonical venv）：十九文件合计 **494 passed**（+2 真实
  形态回归，零回归）；审计 **93 passed, 1 skipped**；ruff/
  compileall/diff-check 全过。**端到端环境一次性**：dev LiveKit
  容器验收后删除、FunASR 受控停止、生产演练栈 8 容器零触碰
  （验收前后 API /health 200）。
- **诚实边界：本验收是服务端链路（SDK 发布者代浏览器麦克风）
  ——真实浏览器麦克风（Web UI 对齐 live 契约）与 Android/Harmony
  分批属后续；transcript 单段批式（流式 pump 调度需要时另切片）**
  ；验收用 devkey/dev 容器零真实凭据；计数不变 implemented 60 /
  partial 3；三 ready 标志均 false 不变。
## M14-272e — 部署入口升级为管线装配 + VOICE_ASR_ENDPOINT 槽位（fake-only）

- **范围**：M14-272 第五子切片——`voice_entrypoint` 内部从「受控
  工厂注册」（M14-267）升级为「管线装配」
  （`create_app_with_voice_pipeline`——M14-272a/c/d 组装器 +
  lifespan 安装 + live 路由数据面）；新增**语音管线专用 ASR 端点
  槽位** `VOICE_ASR_ENDPOINT`（与 M4-02 provider 面
  `ASR_LOCAL_ENDPOINT` 语义分离——provider 默认留空 = 降级替身
  契约原样保持）。compose command/镜像 CMD 零变化。
- **`voice_entrypoint.py`（升级）**：`VoiceEntrypointSettingsLike`
  扩为恰五属性（服务端 LiveKit 三件 + `voice_asr_endpoint`/
  `asr_local_model`）；`_ServerUrlSettingsAdapter` 映射
  `voice_asr_endpoint` → M14-272c `asr_local_endpoint`（浏览器面
  两字段仍结构性忽略）；包装改调 `create_app_with_voice_pipeline`
  （凭据/URL/ASR 校验全复用，fail-closed 链扩展至 ASR 端点）。
- **`config.py`**：Settings 新增 `voice_asr_endpoint: str | None
  = None`（env `VOICE_ASR_ENDPOINT`）。
- **compose/.env**：api env 新增
  `VOICE_ASR_ENDPOINT: ${AIOS_VOICE_ASR_ENDPOINT:-
  http://host.docker.internal:8010/v1}`（宿主 FunASR 拓扑默认；
  transcriber 惰性零 HTTP——真实转写在 live 会话 close 冲刷时
  发生）；`ASR_LOCAL_ENDPOINT` 默认留空零变化（M14-01 降级替身
  契约保持）；rc-smoke parity 同步 + 生产 pin 第六次显式更新。
- **测试**：`test_voice_entrypoint.py` 适配升级（20 项：五属性
  映射、包装目标改 pipeline 版、ASR 端点缺失三例 fail-closed、
  lifespan 双注册（工厂+管线）、compose VOICE_ASR 默认断言 +
  ASR 默认留空不变断言）。
- 验证（canonical venv）：focused **20 passed**；十九文件合计
  **492 passed**（M14-272d 基线 490，entry 测试改写后净增）；
  审计（含 M14-01 契约）**93 passed, 1 skipped**；ruff/
  compileall/diff-check 全过。
- **诚实边界：入口装配管线 ≠ 端到端已验收——真实 LiveKit +
  FunASR + 浏览器端到端属 M14-272 验收批**；零真实凭据；计数
  不变 implemented 60 / partial 3；三 ready 标志均 false 不变。
## M14-272d — Voice live 会话路由（服务端管线 HTTP 面，fake-only）

- **范围**：M14-272 第四子切片——把 M14-272a/c 管线暴露为
  **服务端权威** HTTP 面 `/voice/live-sessions`（Web/Android/
  Harmony 逐步对齐此契约——三端本切片零触碰）。fake runtime
  工厂 + fake transcriber——零真实网络零真实连接。
- **`services/api/app/api/routes/voice_live.py`（新增）**：
  - `POST /{session_id}/open` {room}——打开会话（identity 服务端
    生成 `server-sub-*`，绝不接受客户端指定；同会话幂等 200）；
  - `GET /{session_id}`——组合状态投影（FSM state/revision +
    ASR 状态 + 通道计数 + closed）；
  - `POST /{session_id}/events` {event, revision?}——FSM 事件
    （revision 乐观并发：不匹配/非法迁移 409）；
  - `POST /{session_id}/vad` {signal}——VAD 信号映射（M14-271）；
  - `GET /{session_id}/transcript`——服务端权威 transcript；
  - `DELETE /{session_id}`——确定性关停（M14-272a 四段序），响应
    携带 final transcript；幂等。
  - 错误面：管线未安装 503（默认入口——路由恒注册但数据面
    仅语音入口可用）；未知/已终结会话 404；迁移/revision 拒绝
    409；非法 session_id/room 422。全部响应无凭据/token。
- **domain 小扩展（零回归）**：`ServerVoiceSessionHandle` 记
  identity（property + state 投影含 identity/closed）；
  `ServerVoicePipeline.submit_vad_session` 薄方法；open 入参
  identity 复用工厂保守边界校验。
- **测试**：`test_voice_live_routes.py`（新增，11 项 fake-only
  契约测试）——503 门（6 端点参数化）、全流程（open→事件→VAD→
  transcript→DELETE：fake 房间断开、无帧零转写、终结 404）、帧
  路径（通道注帧→close 冲刷→transcriber 逐字拼接→文本映射）、
  revision 并发（应用/冲突 409 状态不变）、错误面（非法事件 409/
  未知 404 四端点/标识 422 四例）、幂等 open（订阅者恰一）、
  响应零凭据泄漏。
- 验证（canonical venv）：单文件 **11 passed**；十九文件合计
  **490 passed**（M14-272c 基线 479 零回归）；审计 **93 passed,
  1 skipped**；ruff/compileall/diff-check 全过。
- **诚实边界：HTTP 面就绪 ≠ 端到端已验收——三端接入与真实
  LiveKit+FunASR 浏览器端到端属 M14-272 验收批**；后台 pump
  循环未做（close 确定性冲刷已覆盖批式路径）；零真实凭据；
  计数不变 implemented 60 / partial 3；三 ready 标志均 false。
## M14-272c — 语音管线 lifespan 接线 + 同步 FunASR transcriber（fake-only）

- **范围**：M14-272 第三子切片——最终接线：`create_app` 新增
  `voice_pipeline_factory` 显式可选注入（M14-262 语义同构：缺省
  零变化、注册 ≠ 启动）；`create_app_with_voice_pipeline` 部署
  包装；本地 FunASR 同步 transcriber。**不做 HTTP 路由（三端
  API 契约对齐后另切片）、不切换部署入口（voice_entrypoint 仍
  M14-267 语义）**；测试 httpx MockTransport 拦截——零真实网络。
- **`app/main.py`（扩展）**：`create_app` 加
  `voice_pipeline_factory: Callable[[VoiceRuntimeManager], object] |
  None = None`——lifespan 在 manager 建立后调用安装
  `app.state.voice_pipeline`（共享同一 manager——单一管理面）；
  关停顺序：先关管线会话（确定性四段关停）再关 manager（既有
  M14-258/259 契约零变化）；缺省不安装该属性（零回归）。
- **`app/voice_pipeline_entry.py`（新增）**：
  - `VoicePipelineSettingsLike`（恰五属性：服务端 LiveKit 三件 +
    `asr_local_endpoint`/`asr_local_model`；ASR endpoint 缺失/
    空白 fail-closed——服务端订阅转写链必须有 ASR）；
  - `sync_funasr_transcriber`：本地 FunASR OpenAI 兼容同步调用件
    （multipart → `/audio/transcriptions`；api_key 空不发头；
    loopback `trust_env=False` 同 M14-106——系统代理不得劫持本机
    请求；失败统一净化文案链彻底抑制；transport 注入面供测试）；
  - `build_voice_pipeline_factory`：M14-266 校验先行 + 每会话
    `event_sink_factory` 绑定 split + FunAsrBatchAdapter 装配
    （transcriber 显式注入优先）；
  - `create_app_with_voice_pipeline`：受控工厂注册 + 管线注入
    （非法设置先于任何 app 创建失败——绝不半装配）。
- **`domain/voice_runtime_factory.py`（扩展，零回归）**：
  `build_room_aware_controlled_voice_subscriber_factory` 新增可选
  `event_sink_factory` 透传（缺省 None 行为零变化）。
- **测试**：`test_voice_pipeline_entry.py`（新增，17 项 fake-only
  契约测试）——lifespan 安装（注册 ≠ 启动：订阅者 0、零房间
  构造）、管线开会话/关闭经 manager、关停顺序（manager closed）、
  设置校验（非法 server URL 先于 app 失败透传净化、ASR endpoint
  缺失三例 fail-closed）、transcriber 六例（请求形状/无 key 无
  头/有 key Bearer/HTTP 错误净化/坏 JSON 净化/text 映射）、
  main 缺省零回归（无 voice_pipeline 属性）、源码卫生。
- 验证（canonical venv）：单文件 **17 passed**；十八文件合计
  **479 passed**（M14-272b 基线 462 零回归）；审计 **93 passed,
  1 skipped**；ruff/compileall/diff-check 全过。
- **诚实边界：接线就绪 ≠ 语音能力可用——HTTP 路由与部署入口
  切换属后续切片；本机真实端到端（LiveKit+FunASR+浏览器）验收
  待路由后进行**；零真实凭据零真实连接；计数不变 implemented
  60 / partial 3；三 ready 标志均 false 不变。
## M14-272b — FunASR 批式转写适配器（纯域层，fake-only）

- **范围**：M14-272 第二子切片——把本地 FunASR 的**批式**转写
  （整段音频 → 文本；M4-02 ``LocalFunAsrAsrProvider.transcribe``
  形态）适配为 M14-270 ``VoiceAsrAdapterLike`` **流式协议**。
  transcriber 为同步 callable 注入（真实 HTTP 客户端包装与
  线程池调度属接线层切片）——本切片零网络零真实 ASR。
- **`services/api/app/domain/voice_funasr_adapter.py`（新增）**：
  `FunAsrBatchAdapter`——`feed` 批式累积（零转写、无效 chunk
  跳过计数绝不抛）；`finish` 恰一次转写（拼接顺序逐字一致 →
  单一 final 段；幂等——二次 finish 空列表且 transcriber 仍恰
  一次）；**内存有界**（`max_buffer_bytes` 默认 8 MiB——超界丢
  最旧保最新、单 chunk 超总预算直接丢弃计审计、压力下上界恒
  成立）；失败净化（transcriber 抛错转通用净化错误 + 链彻底
  抑制，缓冲清空不重试）；`state()` 计数投影（无音频/无文本）。
- **测试**：`test_voice_funasr_adapter.py`（新增，14 项 fake-only
  契约测试）——结构协议、feed 批式语义（零转写/无效 chunk 三
  类/data 抛错）、finish 恰一次顺序一致单 final 段、幂等、缓冲
  上界（丢最旧/单 chunk 超预算/压力参数化）、失败净化（异常
  文本/端点词零泄漏 + 链抑制）、构造校验、与 M14-270 消费链
  全链集成（通道→会话→适配器→transcript）、源码卫生（AST 白
  名单 + 禁网络/HTTP client/文件/线程/asyncio）。
- 验证（canonical venv）：单文件 **14 passed**；十七文件合计
  **462 passed**（M14-272a 基线 448 零回归）；审计 **93 passed,
  1 skipped**；ruff/compileall/diff-check 全过。
- **诚实边界：适配器协议就绪 ≠ FunASR 已接线——同步 transcriber
  的真实 HTTP 包装、lifespan/路由安装属 M14-272c 前的最终接线
  切片；本机端到端验收属 M14-272c**；零真实凭据；计数不变
  implemented 60 / partial 3；三 ready 标志均 false 不变。
## M14-272a — 服务端语音会话管线组装器（工厂 sink 注入 + 纯域编排，fake-only）

- **范围**：M14-272（真实本机端到端验收）的第一子切片——把
  M14-267~271 五件纯域积木组装成一台「服务端语音会话管线」，
  并给受控订阅者工厂补**每订阅者独立 event_sink 注入面**（帧
  路径接入会话级通道的前提）。仍是 fake-only：不接 HTTP/
  lifespan、不实现 FunASR adapter（构造注入）、不连真实
  LiveKit——真实端到端属 M14-272b/c。
- **`voice_subscriber_factory.py`（扩展，向后兼容）**：
  `ControlledVoiceSubscriberFactory` 新增可选 `event_sink_factory`
  ——缺省保持既有内部 `BoundedVoiceFrameSink` 装配（零回归，
  sink_snapshot 语义不变）；给定时 create 用其产物作订阅者
  event_sink（产物 on_event/on_frame 结构面在装配期校验；
  无 snapshot 面时 handle.sink_snapshot 确定性净化拒绝）。
- **`domain/voice_pipeline.py`（新增）**：
  - `ServerVoicePipeline.open_session(session_id, room=,
    identity=)`：每会话组装 split（计量汇+通道）→ 经注入
    `factory_builder(split)` 构造绑定该 split 的受控工厂 →
    `VoiceSessionSubscriptionService.acquire`（订阅只能由
    manager 管理）→ ASR 会话 + 控制器；同 session 幂等返回
    既有句柄；
  - `ServerVoiceSessionHandle`：pump/submit/submit_vad/
    transcript/control/channel/state 组合投影；
  - `close_session`：确定性关停——停帧源（release）→ 消费
    残余帧 → ASR finish 冲刷 → 句柄转终态审计面（transcript
    仍可查、pump/submit 拒绝、幂等）；
  - 会话隔离：每会话独立通道/transcript/控制器。
- **测试**：`test_voice_pipeline.py`（新增，15 项 fake-only
  契约测试，全真实积木 + 最内层 fake 协作者）——工厂注入五例
  （缺省零回归/注入帧到达/无快照面拒绝/非 callable 拒绝/产物
  无结构面拒绝）、open 注册经 manager、pump 转写顺序逐字一致、
  控制+VAD、幂等 open、close 四段序（含残余帧进 transcript）、
  会话隔离、ASR 失败隔离存活、未知会话拒绝、源码卫生。
- 验证（canonical venv）：单文件 **15 passed**；十六文件合计
  **448 passed**（M14-271 基线 433 零回归——含被扩展工厂的两套
  既有测试）；审计 **93 passed, 1 skipped**；ruff/compileall/
  diff-check 全过。
- **诚实边界：组装器 ≠ 真实语音能力——HTTP/lifespan 接线与
  FunASR adapter 属 M14-272b，本机端到端验收属 M14-272c**；
  零真实凭据；计数不变 implemented 60 / partial 3；三 ready
  标志均 false 不变。
## M14-271 — VAD/barge-in/pause-resume 服务端权威会话控制（纯域，fake-only）

- **范围**：在 M4-03 VoiceSession FSM（既有权威迁移矩阵）之上包
  一层**服务端权威会话控制器**——打断（barge-in）与恢复
  （pause/resume）只经服务端 `submit` 发生；VAD 语音活动信号
  映射为 FSM 事件语义（检测器实现属真实接线切片）。**客户端
  只消费状态**（snapshot 投影——本模块零客户端概念、零 HTTP
  路由、不进 lifespan）；Web/Android/Harmony 对齐同一 API 契约
  属后续 HTTP 接线切片，三端零触碰。
- **`services/api/app/domain/voice_session_control.py`（新增）**：
  - `VoiceSessionController.submit(event, *, revision=None)`：
    迁移判据完全复用 M4-03 `transition`（零重复矩阵）；未知
    事件/终态封闭确定性拒绝（状态不变、零审计残留）；
  - **revision 乐观并发**：提交可带期望 revision——不匹配拒绝
    （状态/revision 均不变、零残留）；应用成功 +1；
  - **VAD 信号映射 `submit_vad(signal)`**：`speech_start` 播报期
    等价 barge_in（审计记录信号语义 `vad_speech_start`）、倾听期
    幂等自环；`speech_end` 恒零迁移只审计（答案提交属 ASR/
    transcript 链——VAD 不携带答案语义）；
  - **pause/resume**：任意非终态自环、重复幂等（状态稳定、每次
    记审计）；
  - **审计有界净化**：环形保留最新 N（全量计数含被淘汰）；事件
    白名单恰 {seq, event, from_state, to_state, revision}；seq
    单调；快照全新拷贝。
- **测试**：`test_voice_session_control.py`（新增，35 项 fake-only
  契约测试，TDD 先 RED 后 GREEN）——全链迁移冒烟、barge-in
  两播报态迁移/倾听幂等/三态拒绝（拒后零审计残留）、VAD 起止
  语义/未知信号/终态、pause-resume 四态参数化+重复幂等+终态
  拒绝、事件确定性、revision 正确/不匹配零残留/缺省/非正拒绝、
  审计环形全量计数/全新拷贝/白名单、终态封闭、源码卫生（AST
  白名单 + 禁网络/文件/asyncio）。
- 验证（canonical venv）：单文件 **35 passed**；十五文件合计
  **433 passed**（M14-270 基线 398 零回归）；审计 **93 passed,
  1 skipped**；ruff/compileall/diff-check 全过。
- **诚实边界：控制协议 ≠ 真实 VAD/语音能力——VAD 检测器与
  HTTP 接线属后续切片（M14-272 端到端）**；零真实凭据；计数
  不变 implemented 60 / partial 3；三 ready 标志均 false 不变。
## M14-270 — 流式 ASR 消费链（纯域层、可替换 adapter，fake-only）

- **范围**：把服务端订阅音频流（M14-269 ``drain``）交给**可替换
  ASR adapter**——本地 FunASR 是未来的一个 adapter 实现，本切片
  交付协议与消费链本体，全部行为用 fake adapter 确定性验证。
  **不回退浏览器语音识别（无任何 Web Speech API 路径——服务端
  消费链是唯一 transcript 来源）**；不做 VAD/barge-in（M14-271）；
  不加路由、不进 lifespan、不连真实 ASR、不落盘。
- **`services/api/app/domain/voice_asr_stream.py`（新增）**：
  - `VoiceAsrAdapterLike`（feed 增量 + finish 冲刷）与
    `AsrSegmentLike`（text/is_final）——结构协议，可替换；
  - `VoiceAsrStreamSession`：`pump(limit)` 从通道 drain → 逐
    chunk 顺序一致送 adapter.feed → 返回段进服务端 transcript；
    `finish()` 冲刷尾段并终结；
  - **transcript 权威来源 = 服务端会话**：`seq` 由会话单调分配
    （adapter 不参与编号）；有界环形（超上限淘汰最旧 + 全量计数）；
    快照全新拷贝、text 先 JWT 形态净化再截断；
  - **会话绑定**：`session_id` 复用 M14-268 保守边界（转本层
    净化错误，不另立宽松边界）；
  - **失败恢复（不扩大不吞错）**：单 chunk feed 抛错只计
    failed_chunk_count/error_count（有界环形错误事件，通用净化
    文案）——其余 chunk 照常、已交付段保留、会话保持 active；
  - **超时边界**：可选注入 clock + idle_timeout_seconds——pump
    开始检查距上次进度是否超窗，超窗则 expired（终结不再 feed；
    finish 仍幂等收尾）；未注入 clock 跳过检查；
  - 状态机：active → finished（finish）/ expired（idle 超时）；
    终结后 pump 确定性拒绝。
- **测试**：`test_voice_asr_stream.py`（新增，20 项 fake-only
  契约测试，TDD 先 RED 后 GREEN）——消费链顺序逐字一致、pump
  分批与空转、seq 单调与快照全新拷贝、环形有界全量计数、text
  净化截断、单 chunk 失败隔离/全失败会话不崩、finish 冲刷终结
  幂等、idle 超时 expired/进度重置窗口/无 clock 兼容、构造校验
  （8 例）、快照序列化无凭据、源码卫生（AST 白名单 + 文本禁
  SpeechRecognition/网络/文件/asyncio）。
- 验证（canonical venv）：单文件 **20 passed**；十四文件合计
  **398 passed**（M14-269 基线 378 零回归）；审计 **93 passed,
  1 skipped**；ruff/compileall/diff-check 全过。
- **诚实边界：消费链协议 ≠ 真实 ASR 可用——FunASR adapter 实现
  与真实接线属后续切片（M14-272 端到端）**；零真实凭据；计数
  不变 implemented 60 / partial 3；三 ready 标志均 false 不变。
## M14-269 — 有界音频帧管道（纯域层，fake-only）

- **范围**：把订阅者帧路径接入**有界可消费管道**——帧字节经
  分流汇同时进入计量（M14-260 `BoundedVoiceFrameSink` 纯计数）
  与有界缓冲（供 M14-270 流式 ASR `drain` 拉取）。**不是
  ASR/VAD/barge-in**，不加路由、不进 lifespan、不连真实房间。
- **`services/api/app/domain/voice_frame_channel.py`（新增）**：
  - `BoundedVoiceFrameChannel`：帧数/字节**双上限**缓冲（默认
    256 帧 / 512 KiB；**任一到顶即触发丢弃**；单帧超总预算直接
    拒绝——绝不为凑预算放宽上界）；丢弃策略 `drop_oldest`
    （默认——满时淘汰最旧，缓冲恒为最新 N）/`drop_newest`
    （满时拒绝新帧）；每次丢弃计数 + 有界环形审计事件（只含
    类型/原因常量/字节数——绝不含帧内容/凭据）；`drain(limit)`
    批量 FIFO 取走帧字节并归还预算（所有权移交，二次 drain 不
    重复交付）；无效帧与计量汇同口径（仅 bytes/bytearray/
    memoryview 有效，只计数绝不抛出）。**内存上界可证明**：
    任意时刻缓冲帧数 ≤ max_frames 且缓冲字节 ≤ max_bytes。
  - `SplitVoiceSink`：结构满足 `EventSinkLike` 的分流接线件——
    `on_event` 只路由计量汇；`on_frame` **fan-out**（计量计数 +
    通道入界同时发生）——可直接作为 `ServerVoiceSubscriber`
    的 event_sink 注入。
- **零落盘（不可落盘）**：无任何文件 I/O 代码面——内存明文
  音频只在缓冲与 drain 交付物中短暂驻留（比「隐私配置允许才
  落盘」更保守：根本不存在落盘路径）。
- **测试**：`test_voice_frame_channel.py`（新增，31 项 fake-only
  契约测试，TDD 先 RED 后 GREEN）——构造校验、FIFO 与字节
  计量、单帧超预算拒绝、帧数限/字节限任一触发、压力下上界
  恒成立（50 帧两策略参数化）、drop_oldest/drop_newest 语义、
  丢弃审计单调 + 环形有界、drain FIFO/部分取/预算归还/参数
  校验、无效帧四类、分流汇事件路由/帧 fan-out/构造校验、
  fake-only 集成（真实订阅者 + fake 房间/流：帧字节与顺序
  逐字到达通道、计量同步、drain 全量取回）、快照序列化无帧
  字节/凭据、源码卫生（AST 白名单 + 禁文件/网络/线程/asyncio/
  落盘）。
- 验证（canonical venv）：单文件 **31 passed**；十三文件合计
  **378 passed**（M14-268 基线 347 零回归）；m905+compose+
  rc-smoke 审计 **93 passed, 1 skipped**；ruff（两文件）All
  checks passed；compileall OK；`git diff --check` 干净。
- **诚实边界：帧管道 ≠ 语音能力——不做转写/VAD/打断，消费链
  属 M14-270**；零真实凭据；计数不变 implemented 60 /
  partial 3；`production_ready`/`release_ready`/`public_ready`
  均 false 不变。
## M14-268 — 服务端订阅生命周期编排（纯域服务，fake-only）

- **范围**：voice session **显式申请/释放**服务端订阅者的纯域
  编排层——叠加在 `VoiceRuntimeManager`（M14-257/258：每键去重/
  容量前置/排空关闭屏障/净化投影）与 `ControlledVoiceSubscriberFactory`
  （M14-261/264/265：受控装配）之上。**订阅者只能由 runtime
  manager 管理**：编排服务绝不直接构造/启动/停止订阅者。
- **`services/api/app/domain/voice_session_subscriptions.py`（新增）**：
  `session_key = "voice-session-" + canonical session_id`（同
  session 恒同键，manager 每键去重直接给出会话级申请去重；
  session_id 保守边界与 room/identity 同口径 `^[A-Za-z0-9_-]{3,64}$`
  ——复用工厂公开正则不另立宽松边界；键总长 ≤77 < 管理器
  `KEY_MAX_LENGTH` 128）+ `VoiceSessionSubscriptionService`：
  `acquire(session_id, room=, identity=)`（参数先行校验——任一
  非法在任何 manager 调用之前失败，不占容量预留、工厂零调用；
  零参闭包捕获**已校验** canonical 值恰一次交给 `manager.start`，
  工厂 `create` 只在管理器启动路径内、容量检查之后被调用恰一次；
  返回纯透传 manager 净化有界投影）+ `release(session_id)`
  （= `manager.stop(key)`，未知/已释放幂等 no-op；条目移除后
  同键可重新 acquire——非"重启"，manager 既有终态语义透传）+
  `snapshot()`（纯透传 manager 总投影——单一事实源 = manager，
  服务无自身 session→订阅者映射/计数/历史）+ 构造校验
  （manager/factory 结构面 `runtime_checkable` 协议检查）。
- **错误零包装**：manager/工厂错误原样透传——本层不包装、不改写、
  不拼接任何值/文本（既有净化消息唯一出口不变）；本层自身错误
  仅参数/构造校验白名单文案。
- **测试**：`services/api/tests/test_voice_session_subscriptions.py`
  （新增，32 项 fake-only 契约测试，TDD 先 RED 后 GREEN；真实
  manager + 真实受控工厂 + fake 最内层协作者三件套集成）——键
  规则与 session_id 边界（10 例拒绝）、参数先行（5 例双零计数）、
  申请编排（恰一次 manager.start + 闭包产物即工厂产物 + 投影
  纯透传）、所有权（条目在 manager/订阅者 active/token 只进
  连接局部 + AST 调用面白名单恰 {start, stop, snapshot,
  create-仅闭包内}）、会话级去重（重复 acquire 工厂 create 恰
  一次）、释放幂等与重新申请、失败透传净化（connect 抛错经
  manager 净化错误零泄漏、容量满/关闭透传）、构造校验、snapshot
  透传、源码卫生（AST 导入白名单 + 禁 LiveKit/FastAPI/HTTP/
  socket/asyncio 调度/文件/secret + 文本 forbidden 清单）。
- 验证（canonical venv）：单文件 **32 passed**；十二文件合计
  **347 passed**（M14-267 基线 315 零回归）；m905+compose+
  rc-smoke 审计 **93 passed, 1 skipped**；ruff（两文件）All
  checks passed；compileall（两文件）OK；`git diff --check`
  干净。
- **诚实边界：编排 ≠ 运行时能力——不连真实 LiveKit、不加
  HTTP 路由、不进 lifespan、不做流式 ASR/VAD/barge-in/
  pause-resume、不创建帧管道**；零真实凭据（测试全为显眼假值）；
  计数不变 implemented 60 / partial 3；`production_ready`/
  `release_ready`/`public_ready` 均 false 不变。
## M14-267 — 显式语音部署入口与服务端 URL 拆分（部署接线，fake-only）

- 动因：M14-266 能从设置对象显式装配工厂，但部署入口仍导入
  `app.main:app`（故意无订阅者工厂）——本切片补上窄部署入口。
  **这是部署接线 only：不使流式 ASR/VAD/barge-in 可用、不声明
  生产语音就绪；不加语音 HTTP 路由/readiness；不连真实
  LiveKit；不创建/启动订阅者；不改 Web/Android/Harmony/DB/
  迁移/recovery/edge/TURN 部署；不改既有 LiveKit 拓扑/端口
  绑定/凭据/生产恢复 pin；不启停任何 API/Docker/LiveKit/
  ASR/TTS/emulator/代理/生产服务（本地不跑 Docker——真实
  compose 入口冒烟属 Docker CI）；测试全用显眼假凭据与 fake
  runtime 协作者。**
- **`services/api/app/core/config.py`**：Settings 新增恰一字段
  `livekit_server_url: str | None = None`（env
  `LIVEKIT_SERVER_URL`）——服务端容器地址，与浏览器面
  `livekit_url`（token ws_url）/`public_livekit_url`（显式公开
  URL）语义分离、互不回退、互不改写；无 validator/回落/
  强制/secret 行为；既有设置零改名零改义。
- **新增 `services/api/app/voice_entrypoint.py`**：
  `VoiceEntrypointSettingsLike`（runtime_checkable 最小设置面：
  恰 `livekit_server_url`/`livekit_api_key`/`livekit_api_secret`
  三属性）+ `_ServerUrlSettingsAdapter`（slots 锁死属性面：恰读
  服务端 URL 映射进 M14-266 `VoiceAppSettingsLike.livekit_url`
  ——浏览器面两字段被结构性挡在装配面外，适配器根本不读取）+
  `create_voice_entrypoint_app(database_url, *, settings)` 纯包装
  （复用 M14-266 `create_app_with_voice_subscriber`——零重复
  凭据/URL 校验/token 签发/runtime 工厂/净化逻辑；映射先于
  工厂装配、非法值经既有 M14-265/266 校验路径在任何 FastAPI
  app 创建之前失败、绝不返回半装配 app）+ 模块级 `app`
  （`get_settings` 恰一次且仅此一处；fail-closed——server URL
  缺失/非法时导入即失败，绝不静默回退浏览器 URL/绝不返回
  无工厂 app；注册 ≠ 启动——import/lifespan 零签发/零订阅者
  创建/零房间流构造/零 LiveKit SDK 调用）。
- **`infra/docker-compose.yml`**：主 API 服务显式
  `command: ["uvicorn", "app.voice_entrypoint:app", "--host",
  "0.0.0.0", "--port", "8000"]` + 环境注入
  `LIVEKIT_SERVER_URL: ${AIOS_LIVEKIT_SERVER_URL:-ws://livekit:7880}`
  ——既有 LIVEKIT_URL/PUBLIC_LIVEKIT_URL/API 凭据/绑定/端口/
  profiles/健康检查默认零变化。**`.env.example`**：新增
  `AIOS_LIVEKIT_SERVER_URL` compose 插值键 + 服务端容器 URL
  （非浏览器 URL）区分注释。**`services/api/Dockerfile` 与
  `app/main.py` 零改动**（镜像默认 CMD 仍 `app.main:app`、
  模块级 `app = create_app()` 原样且不导入入口——测试锚定）。
- 新增 `services/api/tests/test_voice_entrypoint.py` **18 项
  fake-only 契约测试**（TDD 先 RED 后 GREEN；受控 env +
  `get_settings.cache_clear` + `importlib.reload` 驱动模块级
  app）：三 URL 显式不同恰 server 进入映射（浏览器/public 被
  忽略 + VoiceAppSettingsLike 结构兼容）；纯包装恰一次透传
  （database_url 原样 + 设置 keyword；不直接调 create_app——
  文本锚定）；非法 server URL（6 例）经 M14-265/266 净化先于
  runtime 工厂与 create_app 失败（三零计数断言、链彻底抑制）；
  `get_settings` 恰一调用节点且在模块级 app 行（AST+正则）+
  纯函数双守卫不触全局设置；fake-only lifespan×2（纯函数与
  模块级默认）——恰一工厂同实例、管理器 open、订阅者计数 0、
  /health 200、零签发/零房间/零流/零启动、关停 closed；源码
  卫生（AST 导入白名单 + 禁止调用含 build_voice_token/
  validate_livekit_url——不重复校验 + 文本级无 getenv/env
  文件/动态逃逸/创建启动形态）；main.py 与 Dockerfile 默认
  不变锚定；compose 渲染（yaml.safe_load）——command 恰为
  `app.voice_entrypoint:app`、LIVEKIT_SERVER_URL 插值默认、
  浏览器面三变量原样；.env.example 键与注释块区分断言。
- 验证（canonical venv，TDD：先 RED 后 GREEN）：三文件
  **44 passed**（18+14+12）；十一文件合计 **315 passed**
  （M14-266 基线 297 零回归）；m905+compose 审计 **34
  passed, 1 skipped**（compose 改动不破坏既有契约）；ruff
  （触及文件）All checks passed；compileall（触及文件）OK；
  `git diff --check` 干净。真实 compose 入口冒烟属 Docker CI。
  首轮 PR CI 后显式同步 rc-smoke 契约（API job 暴露部署面
  联动）：生产 compose pin 第五次显式更新（M14-100/148/159/
  160 先例；新 sha `8fb2aafc…fedfe8e`）+ rc-smoke compose
  api env 追加逐字一致 `LIVEKIT_SERVER_URL` 行（键集零增零删
  parity 保持；smoke 镜像默认 CMD 不变）；同步后
  `test_rc_smoke_rehearsal.py` **59 passed**、compose 套件
  （profiles/restart/m905）**44 passed, 2 skipped**。
- **诚实边界：部署接线零运行时声明——注册 ≠ 启动 ≠ 流式
  ASR/VAD/barge-in 可用 ≠ 生产语音就绪；零真实连接、零签发、
  零订阅者创建/启动、零 LiveKit SDK 调用、零真实凭据入库
  （compose 默认值为既有 dev 占位约定）**；未启停任何生产/
  运行时服务；矩阵计数不变 implemented 60 / partial 3；
  `production_ready`/`release_ready`/`public_ready` 均 false
  不变。
## M14-266 — 显式语音应用接线（适配+包装，fake-only）

- 动因：M14-265 能从显式凭据构造
  `ControlledVoiceSubscriberFactory`，本切片补上最后的窄显式
  接线路径——已加载设置对象 → M14-265 配置 → 工厂 → 既有
  `create_app` 显式 keyword 注入。**零隐式接线：不改
  `app.main`（模块级 `app = create_app()` 原样且不导入/不调用
  新包装器）、不改 `create_app` 签名/lifespan 实现、
  `create_app(None)` 与 `voice_subscriber_factory=None` 语义
  不变（M14-262 契约）；不新增环境设置项、不声明已配置生产
  语音；不改部署入口/compose/Docker/DB/迁移/Web/Android/
  Harmony；不启停任何 API/LiveKit/ASR/TTS 服务；测试全用显眼
  假凭据与 fake runtime 工厂。**
- **新增 `services/api/app/voice_app.py`**：①
  `VoiceAppSettingsLike`（runtime_checkable 最小设置协议）——
  恰三必读属性：服务端 `livekit_url`/`livekit_api_key`/
  `livekit_api_secret`（**故意不读 `public_livekit_url`**——
  公开地址非服务端订阅者装配面）；②`voice_app_factory_config
  (settings)`——属性访问全部在守卫内完成：缺失/抛错统一转
  `VoiceAppWiringError` 通用净化消息（守卫后 `raise ... from
  None`：`__cause__`/`__context__`/traceback 均无设置值/属性
  名/URL/凭据/协作者异常文本）；TTL 用 `DEFAULT_TTL_SECONDS`
  （无既有类型化设置，本切片不新增）；值级校验由 M14-265
  装配先行完成（不在本层重复）；③
  `create_app_with_voice_subscriber(database_url, *, settings)`:
  适配 → 复用 M14-265 `build_voice_app_subscriber_factory`
  （凭据/URL/runtime 形状/token/净化全部复用零重复）→ 恰一次
  以 keyword 参数把同一工厂实例显式传入既有 `create_app`；
  工厂失败（含设置值非法）先于任何 FastAPI app 返回；设置对象
  必须显式提供——模块绝不调用全局设置读取入口/读 env 文件/
  环境变量/secret 文件/全局态。
- 新增 `services/api/tests/test_voice_app_wiring.py` **14 项
  fake-only 契约测试**（TDD 先 RED 后 GREEN；签发器/runtime
  工厂对均 monkeypatch 记录）：适配器恰映射服务端三字段
  （public URL 被忽略 + TTL 默认）+ 零签发零协作者；
  VoiceAppSettingsLike 结构兼容；缺属性（3 例）/属性抛错
  （消息带 JWT 形态）/非对象设置（4 例）净化失败且链彻底
  抑制；非法 key/secret/URL（3 例）先于 runtime 工厂与
  create_app 失败（复用 M14-265/264 错误类型与消息）；包装器
  恰一工厂、恰一 create_app、位置参数原样透传、恰一 keyword、
  返回值直通、装配零协作者；fake-only lifespan 集成——
  `app.state.voice_subscriber_factory is factory`、管理器
  open、订阅者计数 0、/health 200、零签发零房间/流构造，
  关停 closed 零启动、退出后属性保留同实例；源码卫生（AST
  导入白名单 + 禁止调用含 get_settings/build_voice_token +
  文本级无配置/环境读取/动态逃逸/创建启动形态）；main.py
  默认不变锚定（裸 `app = create_app()` 存在、无 voice_app
  引用、M14-262 keyword-only 注入面保持）。
- 验证（canonical venv，TDD：先 RED 后 GREEN）：三文件
  **65 passed**（14+39+12）；十文件合计 **297 passed**
  （M14-265 基线 283 零回归）；ruff（两文件）All checks
  passed；compileall（两文件）OK；`git diff --check` 干净。
- **诚实边界：显式接线零隐式装配——main.py/create_app 零
  改动、零全局设置读取/零 env/环境变量、零真实凭据（全为
  显眼假值）、零 LiveKit SDK 调用、零网络、零流式 ASR/VAD/
  barge-in/pause-resume/转写、零数据库/迁移/容器/compose/
  部署/Web/Android/Harmony 改动**；未启停任何生产/运行时
  服务，未读/未存真实 secret；矩阵计数不变 implemented 60 /
  partial 3；`production_ready`/`release_ready`/
  `public_ready` 均 false 不变。
## M14-265 — 语音应用层工厂装配（纯域层，fake-only）

- 动因：M14-263 装配真实 runtime 工厂、M14-264 补上
  room-aware token-provider factory，但尚缺从**显式受控凭据**
  到 room-aware 服务端订阅者 token provider、再到
  `ControlledVoiceSubscriberFactory` 的纯域装配链。本切片补齐
  该链。**这不是应用运行时接线：不改 `services/api/app/main.py`
  /create_app、不调 get_settings、不读 .env/环境变量、不改
  路由/readiness/compose/DB/迁移/Web/Android/Harmony、不启动
  真实 LiveKit 连接或订阅；测试全用显眼假凭据字符串，绝不
  引入真实 secret/token。**
- **新增 `services/api/app/domain/voice_app_factory.py`**：
  ①`VoiceAppFactoryConfig`——frozen+slots 显式不可变配置，恰
  承载 LiveKit URL/API key/API secret/TTL 四项（TTL 默认
  `voice_tokens.DEFAULT_TTL_SECONDS`），构造后不可变、无字典
  属性面；凭据字段 `field(repr=False)` 抑制——repr 只含非秘密
  字段（类名/URL/TTL），绝不外泄 key/secret（Codex R1 修正，
  防意外日志泄漏）；②`build_room_aware_token_provider_factory(api_key,
  api_secret, ttl_seconds)`——先行校验凭据（非空普通字符串：
  非 str/bytes/空白拒绝）与 TTL（非布尔整数、30–86400 闭
  区间），构造期零签发/零 LiveKit 调用/零日志/零持久化；返回
  的 provider factory 恰以调用方传入的 (room, identity) 调用
  `build_voice_token(..., role=ROLE_SERVER_SUBSCRIBER)` 并只
  返回 `.token`（subscribe-only grants：join+subscribe、无
  发布/数据通道/管理面）；**凭据只作 provider 闭包捕获局部
  变量**——绝不成为返回工厂的公开属性/持久值；③
  `build_voice_app_subscriber_factory(config)`——纯组合：config
  类型校验 → 凭据/TTL 校验并构造 provider factory（不调用）→
  URL 校验**复用** M14-264 `validate_livekit_url`（错误类型/
  消息同源，绝不重复实现）→ 复用
  `build_room_aware_controlled_voice_subscriber_factory`（URL/
  runtime 形状/异常链抑制原样保持，绝不放宽）；装配期零签发、
  零 runtime 协作者调用、绝不触发订阅者创建/启动；④配置失败
  通用净化消息 + 守卫后 `raise ... from None`（`__cause__`/
  `__context__` 均 None——URL/key/secret/token/协作者异常文本
  绝不入错误或 traceback）；`build_voice_token` 运行期失败不在
  装配层吞掉——沿既有 M14-261/264 净化 failed-start 路径流转。
- 新增 `services/api/tests/test_voice_app_factory.py` **39 项
  fake-only 契约测试**（TDD 先 RED 后 GREEN；签发器 fake 记录
  全参数 + monkeypatch runtime 工厂对）：provider 构造零签发
  零协作者；config frozen+slots 不可变锚定 + **repr 凭据抑制**
  （repr 含类名/URL/TTL 非秘密字段、无 FAKE_KEY/FAKE_SECRET/
  JWT 形态，Codex R1 修正）；非法 key（7 例）/
  secret（6 例）/TTL（7 例 + 组合 3 例）/畸形 config（4 例）
  确定性失败且错误与 traceback 无敏感值、`__cause__`/
  `__context__` 均 None；fake 签发器断言恰确 (room, identity)/
  key/secret/ttl/`ROLE_SERVER_SUBSCRIBER` + 只返回 `.token`；
  不同 (room, identity) 对调用与 token 独立；真实离线签发
  路径 `verify_voice_token` 断言 identity/room/room_join/
  can_subscribe True、can_publish/can_publish_data False、管理
  面全 False（不持久化/不输出 token）；签发失败装配/创建期
  零触发、仅订阅者 start 时恰一次尝试并进入既有净化
  failed-start（`VoiceSubscriberFactoryError`、链抑制、状态
  封存）；组合凭据先于 runtime 工厂、恰一次原样 URL、返回
  `ControlledVoiceSubscriberFactory`、room-aware 行为保持、
  装配零协作者；非法 URL 复用 M14-264 净化（同源
  `VoiceRuntimeFactoryError` 消息、URL 值不入错误、runtime
  工厂零调用）；秘密不进返回工厂公开面（公开属性 repr/
  槽位字符串值/闭包代码常量三面断言）；AST+文本级源码卫生。
- 验证（canonical venv，TDD：先 RED 后 GREEN；Codex R1 repr
  修正已 amend 回本提交）：三文件
  **160 passed**；九文件合计 **283 passed**（M14-264 基线
  244 零回归）；ruff（两文件）All checks passed；compileall
  （两文件）OK；`git diff --check` 干净。
- **诚实边界：纯域装配层零接线——不改 main.py/create_app、
  零 settings/环境/.env 读取、零真实凭据（全为显眼假值）、
  零真实 LiveKit 连接、零网络、零流式 ASR/VAD/barge-in/
  pause-resume/转写、零数据库/迁移/容器/compose/部署/Web/
  Android/Harmony 改动**；未启停任何生产/运行时服务，未读/
  未存真实 secret；矩阵计数不变 implemented 60 / partial 3；
  `production_ready`/`release_ready`/`public_ready` 均 false
  不变。
## M14-264 — room-aware 受控订阅者工厂（纯域层，fake-only）

- 动因：M14-263 能装配真实 runtime 工厂，但 M14-261 的 token
  协作者是零参 callable——生产服务端订阅者 JWT 必须由传给
  `create(room, identity)` 的**恰确** room/identity 派生，零参
  直注入会有为错误房间签发 token 的风险。本切片补上
  room-aware provider 路径。**fake-only：不改
  `app.main.create_app`/FastAPI lifespan/app.state、不读
  settings/环境变量/LiveKit 凭据/API key/secret、不实现/不
  调用真实 `build_voice_token`（测试全用 fake provider
  factory）、零真实 LiveKit 连接/零网络、不加 HTTP/readiness/
  部署/公开暴露、不做流式 ASR/VAD/barge-in/pause-resume、
  不声明 M4-09 或缺口 3 关闭。**
- **`services/api/app/domain/voice_subscriber_factory.py` 扩展**：
  构造器 token 协作者**二选一**——既有零参 `token_provider:
  Callable[[], str]`（源/语义完全兼容）或新 room-aware
  `token_provider_factory: Callable[[str, str], str]`；两者
  都缺/都给确定性抛 `VoiceSubscriberFactoryError`（None 为
  「未提供」哨兵——`token_provider=None` 落配置错误，非 None
  非 callable 仍落协作者错误）；构造仍零协作者调用。
  room-aware 路径：`create()` 仍先校验 room/identity 再装配
  （零 provider/room/stream 调用）；以捕获**已校验**
  canonical_room/canonical_identity 的零参闭包适配
  `ServerVoiceSubscriber`——provider factory 仅在订阅者启动时
  被调用、收到恰确的该句柄 room/identity；返回 token 只进
  订阅者启动局部（经闭包直转 room.connect），绝不存于工厂/
  句柄/投影。
- **`services/api/app/domain/voice_runtime_factory.py` 增补**：
  `build_room_aware_controlled_voice_subscriber_factory(url,
  token_provider_factory)`——与零参版同一顺序契约：URL 校验
  （M14-263 语义原样复用）→ provider factory callable 校验
  （先于 runtime 工厂）→ `livekit_runtime_factories(
  validated_url)` 恰一次 → 引用透传构造 room-aware 受控工厂；
  装配零调用（provider/room/stream/create 全零）；runtime
  工厂对调用抽取为共享私有助手 `_runtime_factory_pair`（解包
  与 callable/None 形状验证在守卫路径内完成，任何畸形形状/
  抛错统一转净化错误且异常链彻底抑制）。既有净化/异常链抑制/
  每 create 独立
  sink/句柄投影/管理器兼容/关停语义全部保持。
- 测试更新（TDD 先 RED 后 GREEN）：
  `test_voice_subscriber_factory.py` **+9 项**（构造二选一
  拒绝且零协作者调用/非 callable room-aware 拒绝/create 零
  调用返回 idle 句柄/start 证明 provider factory 收到恰确
  room+identity 且 fake 房间连接收到返回 token（token 不入
  投影序列化）/双房间独立 provider 调用与 token 互不串房/
  provider 失败走既有净化 failed-start 路径且 __cause__/
  __context__/traceback 无泄漏/零参路径显式回归守卫）；
  `test_voice_runtime_factory.py` **+17 项**（room-aware URL
  先行拒绝/非 callable 先于 runtime/恰一次原样 URL+引用透传
  +装配零调用/装配出的工厂创建 idle 句柄且 provider 零调用/
  runtime 失败净化+链抑制/零参装配显式回归守卫；**Codex R1
  修正**——两个 builder 各 4 例畸形 runtime 返回形状（3 元组/
  1 元组/非可迭代/元素非 callable，携带假标记与 JWT 形态）
  全转通用净化错误且 `__cause__`/`__context__` 均 None、
  str/traceback 零泄漏、恰一次尝试）；既有非
  callable 构造测试按 None 哨兵新语义调整。合计双文件
  **121 passed**。
- **Codex R1 修正（已 amend 回本提交）**：
  `_runtime_factory_pair` 的解包与 callable/None 检查移入
  守卫路径内——此前畸形返回值（3 元组/非可迭代）会以
  ValueError/TypeError 从调用方解包处逃逸，回归 M14-263 的
  「任何失败统一净化」契约；修正后任何畸形形状（长度错误/
  非可迭代/元素非 callable/抛错）均转通用净化错误且异常链
  彻底抑制。
- 验证（canonical venv）：focused 双文件 **121 passed**；八
  文件合计 **244 passed**（M14-263 基线 218 零回归）；ruff
  （四文件）All checks passed；compileall（四文件）OK；
  `git diff --check` 干净。
- **诚实边界：纯域扩展零接线——不改 create_app/lifespan/
  app.state、零 settings/环境/凭据读取、不实现/不调用真实
  build_voice_token、零真实 LiveKit 连接、零网络、零流式
  ASR/VAD/barge-in/pause-resume/转写、零数据库/迁移/容器/
  compose/部署/Web/Android/Harmony 改动**；未启停任何生产/
  运行时服务，未读/未存真实 secret；矩阵计数不变
  implemented 60 / partial 3；`production_ready`/
  `release_ready`/`public_ready` 均 false 不变。
## M14-263 — 真实 LiveKit 工厂受控装配（纯域函数，fake-only）

- 动因：M14-262 打开了工厂的应用层注入面，但尚无一个受控的、
  经过校验的装配函数把真实 runtime 工厂装进受控工厂。本切片
  交付纯域装配函数。**fake-only：不改 `app.main.create_app`/
  FastAPI lifespan/app.state、不读 settings/环境变量/凭据/
  token 材料、不启动订阅者/房间/音频流/LiveKit 连接（装配即
  返回）、不加 HTTP 路由/readiness/公开暴露、不做流式 ASR/
  VAD/barge-in/pause-resume、不声明 M4-09 或缺口 3 关闭；
  测试 monkeypatch `livekit_runtime_factories`——零真实
  LiveKit 调用。**
- **新增 `services/api/app/domain/voice_runtime_factory.py`**：
  ①`validate_livekit_url(url)`——非空普通字符串；仅 `ws`/
  `wss` scheme；主机名存在且非空；userinfo（用户名/密码）
  缺席；query 与 fragment 缺席；端口可解析为 1–65535 整数
  （urlsplit 解析失败/越界/保留 0 均确定性拒绝）；失败抛
  `VoiceRuntimeFactoryError` 通用净化消息——**URL 原文绝不进
  错误文本**（URL 可携带凭据形态）；通过即原样返回。②
  `build_controlled_voice_subscriber_factory(url,
  token_provider)`——顺序契约：URL 校验 → token-provider
  callable 校验（均先于 runtime 工厂调用；绝不调用 provider、
  不存储/检视其返回值）→ `livekit_runtime_factories(
  validated_url)` **恰一次**（返回闭包对——调用本身零 SDK
  构造、零网络）→ room/audio-stream 工厂与 token-provider
  callable 以引用透传 `ControlledVoiceSubscriberFactory` →
  装配即返回，绝不触发订阅者创建/启动路径；runtime 工厂失败
  （含返回形状错误）统一转通用净化错误且**异常链彻底抑制**
  （except 块之外 `raise ... from None`——`__cause__`/
  `__context__`/序列化 traceback 均无协作者文本）。
- 新增 `services/api/tests/test_voice_runtime_factory.py`
  **37 项 fake-only 契约测试**（monkeypatch 为记录型 fake，零
  真实连接；TDD 先 RED 后 GREEN）：合法 ws/wss（含带端口）恰
  一次原样 URL + 结果为 `ControlledVoiceSubscriberFactory`；
  validate 原样返回；三 callable 白盒身份同一透传且装配零
  调用；装配出的工厂可用 fake room/audio 协作者创建
  `ControlledVoiceSubscriberHandle`（协议兼容、idle 未启动、
  token/room/stream 零调用）；非法 URL 24 例 parametrize
  （非字符串/bytes/空白/无 scheme/错误 scheme/缺主机名/
  userinfo/query/fragment/端口 0、99999、非数字、负数）确定
  性失败且 runtime 工厂与 token provider 零调用；validate
  直拒抽查；非 callable token provider（4 例）先于 runtime
  工厂失败；runtime 工厂异常（消息带 JWT 形态）转净化错误
  ——str 无原始文本、`__cause__`/`__context__` 均 None、
  traceback 序列化干净、恰一次尝试；源码卫生（AST 导入白
  名单 + 禁止调用清单含 connect + 无 app.main/settings/环境/
  凭据文本 + 无 __import__/eval/exec/create( 逃逸）。
- 验证（canonical venv，TDD：先 RED 后 GREEN）：focused
  **37 passed**；八文件（runtime_factory/subscriber_factory/
  frame_sink/subscription/runtime/runtime_manager/
  runtime_lifespan/subscriber_lifespan）合计 **218 passed**
  （37+58+14+21+26+44+6+12，M14-262 基线 181 零回归）；ruff
  （两文件）All checks passed；compileall（两文件）OK；
  `git diff --check` 干净。
- **诚实边界：纯域装配函数零接线——不改 create_app/lifespan/
  app.state、零 settings/环境/凭据读取、零真实 LiveKit 连接、
  零网络、零流式 ASR/VAD/barge-in/pause-resume/转写、零
  数据库/迁移/容器/compose/部署/Web/Android/Harmony 改动**；
  未启停任何生产/运行时服务，未读/未存真实 secret；矩阵计数
  不变 implemented 60 / partial 3；`production_ready`/
  `release_ready`/`public_ready` 均 false 不变。
## M14-262 — 受控订阅者工厂 lifespan 注册（显式可选注入，fake-only）

- 动因：M14-261 交付了纯域受控工厂，但应用层尚无显式所有权
  把它接进生命周期。本切片把 `ControlledVoiceSubscriberFactory`
  以**显式可选注入**接进 `create_app`。**fake-only：不导入/
  不调用真实 LiveKit SDK、不调用 livekit_runtime_factories、
  不在 main.py 读 LiveKit 凭据/构造 token provider、注册 ≠
  启动、不加 HTTP 端点/readiness 检查、不做流式 ASR/VAD/
  barge-in/pause-resume、不声明 M4-09 或缺口 3 关闭。**
- **`services/api/app/main.py` 保守扩展**：①`create_app` 新增
  keyword-only 可选参数 `voice_subscriber_factory:
  ControlledVoiceSubscriberFactory | None = None`——函数首段
  即校验：非 None 必须为 `ControlledVoiceSubscriberFactory`
  实例，否则在返回 app 之前确定性抛 `ValueError`（lifespan
  绝不半启动）；None/省略 = 不注册任何工厂（**绝不隐式构造
  生产默认工厂**——`create_app(None)` 继续只暴露管理器）；
  ②lifespan 启动期（管理器接线后、`yield` 前）：注入存在时把
  **同一实例**挂到 `app.state.voice_subscriber_factory`（期间
  `is` 注入工厂；退出后属性保留同实例供诊断、管理器照常
  closed）；未注入则不安装该属性；③管理器所有权与关停零变化
  （构造容量、close 即排空、先于 worker stop 与 engine
  dispose、幂等——既有 M14-258/259 契约与测试锚定保持）。
- 新增 `services/api/tests/test_voice_subscriber_lifespan.py`
  **12 项 fake-only 契约测试**（全合成 fake room/stream/track/
  frame，零真实网络/凭据；TDD 先 RED 后 GREEN）：非法非 None
  注入（object/str/int/lambda/类引用）在返回 app 前抛
  ValueError；省略/None 注入期间与退出后均不安装属性；注入
  工厂 lifespan 期间安装且身份同一（退出后保留、管理器
  closed）；两个独立 app/工厂互不共享；集成一——注册工厂可
  创建句柄（零连接零 token 调用）、管理器零参闭包 start 拥有
  并启动（净化投影无凭据键零 JWT）、帧到达有界汇（计数精确、
  序列化无 JWT/无帧字节）、显式 stop 移除条目、退出后 close
  成功且幂等；集成二——关停时仍活跃的订阅者被既有 close 路径
  恰排空一次（disconnect 恰 1、再 close 幂等返回首次排空记录
  结果）；源码卫生——无默认工厂构造、无 livekit 导入/调用、
  无新增环境读取、恰一个守卫式赋值、注入参数 keyword-only 且
  默认 None、管理器关停顺序不变。
- 验证（canonical venv，TDD：先 RED 后 GREEN）：focused
  **12 passed**；七文件（subscriber_lifespan/subscriber_factory/
  frame_sink/subscription/runtime/runtime_manager/
  runtime_lifespan）合计 **181 passed**（12+58+14+21+26+44+6，
  M14-261 基线 169 零回归）；ruff（main.py + 新测试）All
  checks passed；`git diff --check` 干净。
- **诚实边界：显式可选注入零隐式装配——零默认生产工厂、零
  LiveKit 导入/调用、零凭据读取、零 HTTP/readiness 变更、零
  真实网络、零流式 ASR/VAD/barge-in/pause-resume/转写、零
  数据库/迁移/容器/compose/部署/Web/Android/Harmony 改动**；
  未启停任何生产/运行时服务，未读/未存真实 secret；矩阵计数
  不变 implemented 60 / partial 3；`production_ready`/
  `release_ready`/`public_ready` 均 false 不变。
## M14-261 — 受控语音订阅者工厂（纯域装配层，fake-only）

- 动因：M14-260 补上事件/帧的有界计量归宿后，域内仍缺一个把
  注入协作者装配成订阅者+汇的受控工厂。本切片交付纯域、构造
  零副作用、参数先行校验的 `ControlledVoiceSubscriberFactory`。
  **fake-only：不导入/不调用真实 LiveKit SDK、不调用
  livekit_runtime_factories、不进 FastAPI lifespan/app.state、
  不加 HTTP 路由、不改 readiness 语义、不连真实房间服务、不做
  流式 ASR/VAD/barge-in/pause-resume、不声明 M4-09 或缺口 3
  关闭。**
- **新增 `services/api/app/domain/voice_subscriber_factory.py`**：
  ①构造注入 token provider / room factory / audio-stream
  factory 三协作者 callable + 正数 `max_events`（非 callable/
  非正上限确定性抛 `VoiceSubscriberFactoryError`）；构造零副作用
  ——不调用任何注入 callable、无网络/磁盘/进程/定时器/线程/
  事件循环操作（测试锚定三计数恒 0）；②`create(room, identity)`
  参数先行校验：room 与既有公开边界 `^[A-Za-z0-9_-]{3,64}$`
  同口径（非字符串/bytes/空白/长度 2 与 65/非法字符集/控制字符
  拒绝）；identity 采用**同一保守正则**——不放宽 room 语义且与
  `new_identity()` 的 `student-xxxxxxxx` 形态及 `server-sub-*`
  命名兼容；无效参数在任何协作者调用之前确定性失败（订阅者
  未构造，token provider/room factory/audio-stream factory
  零调用）；③每次 create 新建一个 `ServerVoiceSubscriber` + 一个
  **独立** `BoundedVoiceFrameSink`——token provider 以 callable
  引用透传订阅者（create 绝不调用它；token 只在订阅者启动局部
  变量短暂存在，绝不进工厂/句柄状态/快照/异常/证据）；无共享
  可变订阅者/汇状态；④`ControlledVoiceSubscriberHandle` 结构满足
  `ManagedSubscriberLike`（async start/stop + state 委托订阅者），
  另暴露 `sink_snapshot()` 有界净化汇快照；不暴露原始 sink 对象/
  订阅者内部/token/音频字节；`state()` 对订阅者投影再做 JWT
  形态递归净化（纵深防御）；⑤协作者失败统一通用净化消息且异常
  链彻底抑制——在 except 块之外 `raise ... from None`，
  `__cause__`/`__context__`/序列化 traceback 均不含原始异常
  文本；token provider 失败由订阅者转 failed 终态，句柄据此抛
  通用启动失败错误（fail-closed）；⑥fake-only 与
  `VoiceRuntimeManager.start()` 集成：`create` 直接作为管理器
  零参工厂闭包体（成功启动 active 投影、stop 移除条目并断开
  房间）。
- 新增 `services/api/tests/test_voice_subscriber_factory.py`
  **58 项 fake-only 契约测试**（全合成 fake，零网络/零运行时
  服务；TDD 先 RED 后 GREEN）：构造零副作用与零协作者调用；
  非 callable 协作者/非正 max_events 拒绝；room 校验成功/失败
  全集（与 API 房间正则同口径断言）；identity 校验成功/失败
  全集（保守边界文档化）；无效 room/identity 两组 parametrize
  三协作者零调用；每次 create 独立订阅者与汇 + 初始 idle 投影；
  双订阅者帧隔离与计数递增；ManagedSubscriberLike 结构兼容 +
  公开面无 sink/subscriber/token；VoiceRuntimeManager 集成
  （start active + stop 条目移除）；停止清理顺序保持订阅者拥有
  （stream_close×2 → room_disconnect）；快照有界净化（脏注入
  JWT 形态 sid——序列化无 JWT/无帧字节/无协作者异常文本/无
  绝对私有路径、events 截断、sink 顶层恰六字段）；token
  provider/room factory 失败通用错误 + 异常链三面抑制；
  AST 级源码卫生（运行时导入白名单 re/collections.abc/typing/
  两个同域纯模块；禁止调用清单；无 asyncio 调度；无
  __import__/eval/exec 逃逸口）。
- 验证（canonical venv，TDD：先 RED 后 GREEN）：focused
  **58 passed**；六文件（subscriber_factory/frame_sink/
  subscription/runtime/runtime_manager/runtime_lifespan）合计
  **169 passed**（58+14+21+26+44+6，M14-260 基线 111 零回归）；
  ruff（两文件）All checks passed；`git diff --check` 干净。
- **诚实边界：纯域装配层零接线——零 LiveKit 导入、零
  livekit_runtime_factories 调用、零 lifespan/app.state/HTTP/
  readiness 变更、零真实房间连接/网络、零流式 ASR/VAD/
  barge-in/pause-resume/转写、零数据库/迁移/容器/compose/
  部署/Web/Android/Harmony 改动**；未启停任何生产/运行时服务，
  未读/未存真实 secret；矩阵计数不变 implemented 60 /
  partial 3；`production_ready`/`release_ready`/`public_ready`
  均 false 不变。
## M14-260 — 有界语音帧计量汇（纯域层，fake-only）

- 动因：M14-259 把管理器接进应用生命周期后，`EventSinkLike`
  仍只有测试替身实现——订阅事件与音频帧缺一个有界、净化、
  可观测的默认归宿。本切片交付纯域层同步计量汇
  `BoundedVoiceFrameSink`（结构满足 `EventSinkLike`）。
  **fake-only：不注册生产订阅者工厂、不进 FastAPI lifespan/
  app.state、不加 HTTP 路由、不改 readiness 语义、不连真实
  房间服务、不做流式 ASR/VAD/barge-in/pause-resume、不声明
  M4-09 或缺口 3 关闭。**
- **新增 `services/api/app/domain/voice_frame_sink.py`**：
  事件面——白名单五字段（type/room/identity/category/detail）
  净化投影 + 环形最新-N（deque maxlen，默认 `max_events=64`
  与订阅域同约定）+ 全量 event_count 含被淘汰者 + 已知字段仅
  接受 str/None（其他类型统一固定占位 `[INVALID-FIELD]`，绝不
  str() 化 bytes——杜绝音频字节经字段值渗入，R1 修正 2）+
  str 先 JWT 三段形态正则替换 `[REDACTED-JWT]` 再确定性截断
  到 `MAX_FIELD_LENGTH`（512 字符显式常量，R1 修正 3）+ 原始
  事件对象绝不保留；帧面——仅 bytes/bytearray/memoryview
  视为有效载荷（R1 修正 1），只读 `len(frame.data)` 计
  frame_count/frame_byte_count，绝不复制/保留帧字节或帧对象，
  帧数据缺失/抛错/非有效类型（str/list/dict 等 len 可用亦
  无效）/不可计长/长度非法一律计 invalid_frame_count 且绝不
  抛出；`snapshot()` 恰六个有界字段（无音频字节/凭据/异常
  文本/路径/时间戳/无界历史），每次返回全新拷贝。
- **依赖极轻（源码卫生测试 AST 级锚定）**：运行时导入严格限定
  `re`/`collections`/`typing`，协议类型仅 TYPE_CHECKING 引用；
  无网络/磁盘/进程/线程/定时器/事件循环导入或调用，无任何
  async 节点——纯同步确定性模块。
- 新增 `services/api/tests/test_voice_frame_sink.py` **14 项
  fake-only 契约测试**：默认/自定义上限与非正上限确定性拒绝；
  最新-N 保留 + 全量计数 + 快照全新拷贝；投影白名单 + JWT
  净化 + 原始事件不保留 + 鸭子事件白名单外字段不进投影；已知
  字段 bytes/数值/列表映射 `[INVALID-FIELD]` 且序列化无 b'/
  原始字节表示（R1 修正 2）；>512 字符字段截断恰 512 且尾部
  不入快照（R1 修正 3）；有效帧计量（bytes/bytearray/
  memoryview 同等有效，R1 修正 1）；八种无效帧（缺属性/None/
  非 Sized/str/list/dict/属性抛错/__len__ 非数字）不抛出且
  计数；快照顶层恰六字段、序列化零帧字节/零 JWT/零异常文本；
  EventSinkLike 结构兼容；ServerVoiceSubscriber 集成契约
  （订阅者行为与清理顺序零变化，汇接住全部事件与帧）；源码
  卫生（AST 导入白名单/禁止调用/无 async 节点）。
- 验证（canonical venv，TDD：先 RED 后 GREEN；supervisor R1
  三项修正已 amend 回本提交）：focused **14 passed**；五文件
  （frame_sink/subscription/runtime/runtime_manager/
  runtime_lifespan）合计 **111 passed**（14+21+26+44+6，基线
  97 零回归）；ruff（两文件）All checks passed；`git diff
  --check` 干净。
- **诚实边界：纯域类零接线——零生产订阅者工厂、零 lifespan/
  app.state/HTTP/readiness 变更、零真实房间连接/网络、零
  流式 ASR/VAD/barge-in/pause-resume/转写、零数据库/迁移/
  容器/compose/部署/Web/Android/Harmony 改动**；未启停任何
  生产/运行时服务，未读/未存真实 secret；矩阵计数不变
  implemented 60 / partial 3；`production_ready`/
  `release_ready`/`public_ready` 均 false 不变。
## M14-259 — FastAPI lifespan 拥有 VoiceRuntimeManager（fake-only 接线）

- 动因：M14-258 交付了管理器的安全关闭/排空边界，但尚无所有者
  把它接进应用生命周期。本切片把 `VoiceRuntimeManager` 接入既有
  FastAPI lifespan——显式所有权、`app.state` 暴露、确定性关停。
  **仍为 fake-only 接线：不注册生产订阅者工厂、不连 LiveKit、
  不加 HTTP 路由、不改 readiness 语义、不做流式 ASR/VAD/
  barge-in/pause-resume、不声明 M4-09 或缺口 3 关闭。**
- **`services/api/app/main.py` 保守修改（+14/−1）**：既有
  `lifespan` 内、启动依赖装配后、`yield` 前——构造**恰一个**
  `VoiceRuntimeManager` 并赋值 `app.state.voice_runtime_manager`
  （快照状态经管理器自身 `snapshot()` 透出，不加包装状态）。
- **确定性关停**：`yield` 包进 `try/finally`，`await
  voice_runtime_manager.close()` 在 lifespan 关停时总是执行（应用
  阶段异常路径同样）；关停顺序——**manager close 先于 parse
  worker stop 与数据库 engine dispose**；既有数据库清理语义保持；
  绝不在 close 前另调 `stop_all()`（双排空接口）。
- **所有权显式**：每 `create_app()`/lifespan 恰一实例；无模块级
  实例/全局单例/线程/嵌套事件循环/`asyncio.run`/进程池/调度器/
  后台任务（源码卫生测试锚定）。
- 新增 `services/api/tests/test_voice_runtime_lifespan.py` **6 项
  fake-only 契约测试**（全合成 fake，零真实网络/凭据）：进入前
  未接线；活跃期 open、退出后**同一实例** closed；SQLite 启动
  模式同样接线并关闭；两个独立 app 实例互不相同；活跃期注册的
  fake 订阅者关停时恰停一次；对已关闭管理器再 close 幂等不双停
  （stop_calls 仍 1、返回记录的 {stopped:1, failed:0}）；源码
  卫生（无模块级构造、close→worker.stop→engine.dispose 文本序、
  无 stop_all 调用形态）。
- 验证：focused **6 passed**；四文件（lifespan/manager/
  observability/migrations）合计 **75 passed**（6+44+21+4，
  M14-258 基线 44 零回归）零回归；ruff（changed 路径）All
  checks passed；`git diff --check` 干净。
- **诚实边界：fake-only 接线——零生产订阅者工厂、零真实
  LiveKit 连接、零流式 ASR/VAD/barge-in/pause-resume、零 voice
  HTTP 路由与 readiness 契约变更、零 settings/容器/compose/部署
  配置改动**；未启停任何生产/运行时服务，未读/未存真实 secret；
  矩阵计数不变 implemented 60 / partial 3；
  `production_ready`/`release_ready`/`public_ready` 均 false 不变。
## M14-258 — 语音运行时管理器关闭/排空边界（fake-only；无 lifespan/路由接线）

- 动因：M14-257 的显式管理器缺少安全关闭/排空边界——未来 API
  lifespan 关停需要「排空中拒绝新启动、pending 一并排空、永久
  关闭终态幂等」的确定性语义。本切片在 voice_runtime_manager.py
  上**保守扩展**（订阅者控制器/LiveKit 适配层/HTTP 路由零触碰）。
  **fake-only：不连接 LiveKit、不接 FastAPI startup/lifespan、
  不新增/改动任何 HTTP 路由、不做流式 ASR/VAD/barge-in/
  pause-resume、不声明 M4-09 或缺口 3 关闭。**
- **显式生命周期状态**：`STATE_OPEN/STATE_DRAINING/STATE_CLOSED`
  + `snapshot()["state"]`（closed 一经开始即报——诚实终态，
  优先级 closed>draining>open）。
- **start() 排空/关闭屏障**：键校验后、任何 entries/starting
  查询与 factory 构造之前检查——`_closed` 永拒（「管理器已关闭
  （永久终态），拒绝新启动」）、`_draining` 临时拒（「管理器
  正在排空（stop_all/close 进行中），拒绝新启动（在构造之前
  拒绝）」）；屏障先于任何 await 生效（单线程事件循环无竞态）。
- **stop_all() 排空屏障**：置 draining → 共享排空任务
  （`_drain_task` + `asyncio.shield`——并发 stop_all/close 去重
  绝不双停，调用方取消只解除自身等待）→ 键排序遍历
  `entries ∪ starting`（pending 经 stop(key) 等待落定后清理）→
  **finally 恢复屏障**（清理抛错不卡 draining）；正常完成回
  open——仍可接受新启动。
- **close() 永久终态**：入口立即 `_closed=True`（屏障即刻生效）
  → 与进行中 stop_all 共享排空或新建 → `_on_drain_done` 归属
  清理（清映射 + 已关闭时记录 `_close_outcome` + 消费任务异常
  防 unobserved）。**幂等**（重复 close 返回记录结果，绝不重
  排空双停）；**并发去重**（三路 gather 共享一任务、订阅者
  stop 恰一次）；**无重开操作**。
- **确定性清理**：排空单项 stop 失败计数继续（fail-closed 条目
  仍移除）；结果恒纯计数 `{stopped, failed}`；关闭面错误与
  投影零泄漏（异常链 from None、白名单+JWT 正则投影保持）。
- M14-257 全语义保持：不透明键校验、容量含进行中预留、同键
  并发/取消调用方去重、pending-start 停止语义、有界净化投影。
- 新增 8 项 M14-258 聚焦测试（**44 项合计**，36 基线零回归）：
  stop_all 屏障拒构造（新工厂调用计数 0）/屏障恢复 open/close
  含 pending（等待落定停产物移除）/close 永久终态幂等（重复
  close no-op 绝不双停）/并发 close 去重（订阅者 stop 恰一次）/
  close 单项失败容错（其余照常停止移除、纯计数结果）/状态
  序列 open→draining→open→closed 全可见/关闭面净化（outcome
  与 snapshot 无 JWT 形态、拒绝错误 __cause__ 为 None）。三项
  RED 抽查：移除屏障块→3 项失败；移除 close 幂等守卫→终态
  测试失败；移除 finally 恢复→open 恢复测试失败；恢复后全绿。
- 验证：focused **44 passed**；五文件（subscription/runtime/
  manager/tokens/providers）合计 **136 passed** 零回归；ruff
  （changed 路径）All checks passed；`git diff --check` 干净。
- **诚实边界：fake-only 关闭/排空验证——零真实网络、零真实
  LiveKit 连接、无 FastAPI startup/lifespan/HTTP 路由/settings/
  容器/调度器变更、无流式 ASR/VAD/barge-in/pause-resume**；
  未启停任何生产/运行时服务，未读/未存真实 secret（测试 JWT
  均为合成假值）；矩阵计数不变 implemented 60 / partial 3；
  `production_ready`/`release_ready`/`public_ready` 均 false 不变。
## M14-257 — FastAPI 独立语音运行时管理器（fake-only；无 lifespan/路由接线）

- 动因：M14-256 交付了订阅控制器与 runtime 适配层，但缺少显式
  所有者为未来 API lifespan 管理订阅者生命周期作用域。本切片
  交付 **FastAPI 独立**的管理器/注册表并用 fake 全覆盖。**不
  连接 LiveKit、不接 FastAPI startup/lifespan、不新增/改动任何
  HTTP 路由、不做流式 ASR/VAD/barge-in/pause-resume、不声明
  M4-09 或缺口 3 关闭。**
- 新增 `services/api/app/domain/voice_runtime_manager.py`：
  `ManagedSubscriberLike` 协议（async-native 最小生命周期面：
  `async start/stop` + 已净化有界 `state()`——不要求继承
  ServerVoiceSubscriber，管理器不暴露房间/token/流内部）；
  `validate_key`（不透明键严格校验：非空 strip 规范、无控制
  字符、≤128，" a " 与 "a" 同键——绝不解释为路径/URL）；
  `VoiceRuntimeManager` 显式构造注册表（零全局态/零 asyncio.run/
  嵌套循环/线程/进程池，文本契约锁定）：`start(key, factory)`
  每键至多一实例——并发/重复调用经 `_starting` 任务复用首次
  结果（factory 恰一次）、**容量在 factory 构造之前检查**、
  factory/start 失败零注册残留（异常文本绝不透传）、在册终态
  键拒绝重启；`stop(key)` 成功即移除条目（释放容量）、幂等、
  订阅者 stop 抛错时条目仍移除（**fail-closed：清理状态未知
  绝不显示 active**）并抛通用净化错误；`stop_all()` 键排序
  确定性、单项失败不阻断其余（计数返回）；`snapshot()` 白名单
  键投影 + events 截断 + 全字符串 JWT 正则替换（纵深防御——脏
  fake 实证 error/token/frames/exception 键与 JWT 形态全部挡下）。
- voice_subscription/voice_runtime/voice_tokens/voice.py 路由
  **全部零触碰**（M14-255/256 语义零回归）。
- **supervisor R1 修正（amend 回原提交）**：①容量检查含进行中
  启动预留（`entries+starting >= max`）；②`stop(key)` 先等待该键
  pending 启动落定（成功停产物移除；启动自清失败则 no-op），
  `stop_all()` 覆盖 pending 键；③`_starting` 清理归属启动任务完成
  回调 + 调用方 `shield`——取消不破坏同键去重，回调兼消费任务
  异常；④包装错误一律 `from None`（__cause__/traceback 零异常
  文本外泄）。新增 6 项 R1 聚焦测试（四项 RED→GREEN 实证）。
- 新增 `test_voice_runtime_manager.py` **36 项 fake-only 契约
  测试**：键校验 9 组参数化；容量前置（RED 抽查 A：移除前置
  检查即失败）与构造校验；注册投影/events 截断/键排序；并发
  gather 三路同键恰一实例恰一次 factory（RED 抽查 B：移除
  `_starting` 复用即失败）；独立键；factory/start 失败零残留
  与错误净化；stop 幂等/stop_all 容错（单项抛错继续其余，
  全部条目移除）；终态拒绝重启；脏投影净化（非法键丢弃 + JWT
  [REDACTED]）；async-native 纪律文本契约；真实
  ServerVoiceSubscriber 集成式（结构等价迷你 harness——订阅者
  行为已由 test_voice_subscription 21 项锁定，此处只验管理面与
  真实 state 键域契合）。
- 验证：focused **36 passed**；五文件（subscription/runtime/
  manager/tokens/providers）合计 **128 passed** 零回归；ruff
  （changed 路径）All checks passed；`git diff --check` 干净。
- **诚实边界：fake-only 管理器验证——零真实网络、零真实
  LiveKit 连接、无 FastAPI startup/lifespan/HTTP 路由/启动钩子/
  settings/容器/调度器变更、无流式 ASR/VAD/barge-in/pause-
  resume**；未启停任何生产/运行时服务，未读/未存真实 secret
  （测试 JWT 均为合成假值）；矩阵计数不变 implemented 60 /
  partial 3；`production_ready`/`release_ready`/`public_ready`
  均 false 不变。
## M14-256 — LiveKit Python runtime 适配层（async-native，fake-only；无 FastAPI 接线/无端点变更）

- 动因：M14-255 订阅控制器是同步协议，与 livekit realtime SDK
  真实形态（`rtc.Room.connect/disconnect` 与
  `rtc.AudioStream.aclose` 均 async、AudioStream 为 async 迭代
  器）之间缺一座显式声明依赖的 async-native 适配层。本切片
  交付该适配层并用 fake 全覆盖（零网络/零真实服务）。**不接
  FastAPI startup/lifespan、不做 ASR/VAD/barge-in/pause-
  resume、不声明缺口 3/M4-09 关闭。**
- `services/api/requirements.txt`：新增 `livekit>=1.1,<1.2`
  （realtime 发行版——PyPI 包名就是 `livekit`，与 REST 签发
  包 `livekit-api>=1.0,<2` 并列；本地已装 1.1.16、最新
  1.1.20，pin 同 minor。零安装动作，仅声明）。
- `voice_subscription.py` **async-native 演进**（M14-255 语义零
  回归）：`RoomLike.connect/disconnect` 与 `AudioStreamLike.
  close` 协议改 Awaitable；`start/stop` 与全部清理/失败路径
  `async def`；事件回调经 `_dispatch`（`ensure_future` + 任务
  集追踪）调度为循环任务（SDK 同步事件分发由适配层桥接）；
  start 幂等升级为并发重复调用等待同一首次任务；stop 清理
  顺序扩为**残留事件任务 → 全部音频流 → 房间断开**
  （`_cancel_pending_tasks` 排除当前任务——失败路径可能正
  运行在事件任务里，取消自己会死锁）；token 只在内存局部
  变量、帧不缓存、fail-closed、有界净化 state、终态不可重启
  全部保持。**零 `asyncio.run`、零嵌套循环、零线程桥**（文本
  契约锁定，docstring 字样不算）。
- 新增 `services/api/app/domain/voice_runtime.py`（适配层）：
  `normalize_track_kind`（SDK 枚举 KIND_AUDIO=1/KIND_VIDEO=2/
  KIND_UNKNOWN=0、裸 int、str 输入统一映射 audio/video/
  unknown，未知值安全落 unknown、bool 显式拒绝）；
  `LiveKitRoomAdapter`（**URL 保存在适配器**——控制器
  `await connect(token)` 把 (url, token) 恰按序传
  `rtc.Room.connect`；`on()` 事件参数桥接：track-like 替换为
  `_NormalizedTrackView`——kind 归一化 + 其余属性
  `__getattr__` 代理直通原始 track，sid/frames/SDK 媒体句柄
  对下游工厂可达）；`LiveKitAudioStreamAdapter`（消费
  `rtc.AudioStream` async 迭代器：`set_frame_handler` 启动
  消费任务逐帧**原样**转发不复制不缓存；`await close()` 先
  cancel 任务等待真正退出再 `await aclose()`，幂等）；
  `livekit_runtime_factories(url)` 工厂对（测试 monkeypatch
  `voice_runtime.rtc` 命名空间即可零网络覆盖同一装配面）。
- **supervisor R1 修正（amend 回原提交）**：①事件 handler 意外
  异常由「只 emit cleanup failed 停留 active」改为
  `await _fail(CATEGORY_CLEANUP, 通用消息)`——清任务/流/房间进
  failed 终态；②流消费异常观察面——`AudioStreamLike` 契约新增
  `set_error_handler`，适配器 `_consume` 捕获非 CancelledError
  异常触发回调（不带异常文本），控制器注册后调度 `_fail`：消费
  任务死亡后绝不停留 active、流不再悬挂。两项各含聚焦/集成测试
  与 RED 抽查（还原旧实现即测试失败）。
- 测试：新增 `test_voice_runtime.py` **26 项**（依赖 pin/import
  面；RoomAdapter (url, token) 顺序——RED 抽查反转即失败；
  kind 归一化 15 组参数化；AudioStream 帧对象同一性直转与
  close 顺序幂等；控制器×真实工厂装配 3 项——happy path/
  connect 失败/AudioStream 构造失败，JWT 零泄漏；async-native
  纪律文本契约、流消费失败集成）；`test_voice_subscription.py`
  **21 项 async 迁移**（`asyncio.run` 驱动 + drain 排空 dispatch 链，语义
  零回归，新增并发幂等 start 断言）。
- 验证：focused **21 + 26 passed**；四文件（subscription/
  runtime/tokens/providers）合计 **92 passed** 零回归；ruff
  （changed 路径）All checks passed；`git diff --check` 干净。
- **诚实边界：fake-only 适配层/运行时验证——零真实网络、零
  真实 LiveKit 服务运行、无 FastAPI startup/lifespan 接线、
  无流式 ASR/VAD/barge-in/pause/resume、无公开端点变更**；
  未启停任何生产/运行时服务，未读/未存真实 secret（测试 JWT
  均为合成假值）；矩阵计数不变 implemented 60 / partial 3；
  `production_ready`/`release_ready`/`public_ready` 均 false
  不变。
## M14-255 — 服务端 LiveKit 订阅基础（域层 foundation，fake-only 行为覆盖；非流式 ASR、非运行时集成）

- 动因：M14-252/M14-254 打通了 Web 侧 LiveKit 管理输入，但服务端
  对学习者已发布音轨零订阅能力。本切片交付第一个窄后端基础件：
  subscribe-only 内部 token 角色 + 单房间订阅控制器（纯域层，
  全部行为用注入 fake 验证——零网络/零浏览器/零运行时服务）。
  **不声明运行时 LiveKit 连接、流式 ASR、VAD、barge-in、
  pause/resume 或缺口 3/M4-09 关闭。**
- `voice_tokens.py`：新增 `ROLE_SERVER_SUBSCRIBER =
  "server-subscriber"` 与 `_server_subscriber_grants`——**恰好
  join + subscribe**（`can_publish=False`、`can_publish_data=False`
  显式固定；管理/录制/agent/hidden 全部默认空）；签发域
  `VOICE_ROLES` 扩为两角色；新增 `PUBLIC_VOICE_ROLES=(ROLE_
  STUDENT,)`——公开 `POST /api/v1/voice/token` 改用后者校验，外部
  请求 server-subscriber 依旧 422「未知角色」（公开行为零变化，
  student grants 与端点行为零改动，邻居 test_voice_tokens 全绿）。
- 新增 `services/api/app/domain/voice_subscription.py`（域层
  控制器，零 FastAPI startup/lifespan 接线、零 HTTP 端点新增/
  改动）：`ServerVoiceSubscriber` 构造注入 room/identity/token
  provider/Room 工厂/AudioStream 工厂/事件汇；`start()` 幂等
  （active 期 no-op；终态重启抛 VoiceSubscriptionError——单实例
  单连接）；`stop()` 幂等且按**确定顺序**清理（先全部音频流按
  sid 排序关闭、后房间断开）；`state()` 有界净化投影（环形事件
  64 条 + 全量计数；无 token/帧字节/凭据字段）。安全契约：token
  只存在内存局部变量并直达 room.connect——绝不进入 state/事件/
  日志/错误（失败消息为白名单通用文案，不拼接 cause——注入异常
  消息携带 JWT 形态与帧字节亦无法穿透）；音频帧原样转发 sink，
  控制器不缓存不保留。失败契约：token/connect/audio_stream
  失败先清全部已获资源（流→房间）再 failed 终态 + 安全类别
  （token/connect/audio_stream/cleanup）+ 通用净化消息；cleanup
  失败尽力而为不阻塞 stopped；仅消费 `kind=="audio"` 轨，非
  audio 轨安全忽略（track_ignored 只记 kind 标签）；**supervisor
  修正（amend 回原提交）**：轨退订 close 失败由「仅发事件保持
  active」改为 fail-closed（清剩余流 + 断房间 + failed 终态 +
  通用净化消息）；远端断开后清空死房间引用；有界测试的恒真
  断言替换为严格滚动断言。
- `services/api/app/api/routes/voice.py`（一行集合切换）：端点
  角色校验 `VOICE_ROLES` → `PUBLIC_VOICE_ROLES`（server-
  subscriber 原本就不在旧集合中，422 语义逐字保持）。
- 新增 `services/api/tests/test_voice_subscription.py` **20 项
  fake-only 契约测试**：grants 边界（恰好 join+subscribe、管理
  七项全空、student 不受侵蚀、公开端点 422/200 零变化）；happy
  path（token 只作 connect 参数、帧直转不保留、非 audio 忽略、
  退订关流、stop 确定顺序（ops 序列断言）+ 幂等、远端断开自动
  清理）；失败路径（token/connect/audio_stream 零活资源 + 类别
  + 通用消息 + 零泄漏、cleanup 双失败仍达 stopped、终态不可
  重启）；幂等有界（active 重复 start 零新连接、事件环形 64）。
  有效性 RED 抽查：临时移除 `_fail` 清理两行即两项失败测试
  立即失败、恢复后 19 全绿。
- 验证：focused **20 passed** + 邻居 `test_voice_tokens.py` +
  `test_voice_providers.py` 合计 **65 passed**（零回归）；ruff
  （changed 路径）All checks passed；`git diff --check` 干净。
- **诚实边界：未交付运行时 LiveKit 连接（控制器未接 FastAPI、
  未连真实服务）、流式 ASR（帧只转发注入 sink，无消费者）、VAD、
  barge-in、pause/resume**；未启停任何生产/运行时服务，未触碰
  DB/凭据（测试 JWT 均为合成假值，签发纯本地不触网）；矩阵计数
  不变 implemented 60 / partial 3；`production_ready`/
  `release_ready`/`public_ready` 均 false 不变。

## M14-254 — VoiceStudio LiveKit 输入真实浏览器验收 harness（DOM 契约 + harness + 零网络契约测试；真实栈运行保留给 supervisor）

- 动因：M14-252 交付了 LiveKit 管理语音输入，但其证据明确说真实
  LiveKit 服务 + 真实浏览器麦克风 E2E 覆盖缺位（仓库测试口径为
  stub + 注入点行为断言）。本切片交付可重复的 supervisor 运维
  harness 与其零网络契约测试——**不新增服务端订阅、流式 ASR、
  VAD、barge-in、pause/resume 或任何用户可见语音功能，不声明
  M4-09 或缺口 3 关闭，不预声明任何真实运行结果。**
- `voice-studio.tsx`：新增非敏感 DOM 契约属性（根
  `data-voice-studio`、`data-mic-phase={micPhase}` 四态、
  `data-voice-session-id={view.session.session_id}`——权威 UUID），
  零视觉/行为变更；属性只绑定非凭据值（token/ws_url JWT/identity/
  控制器内部零暴露），hygiene 新断言钉住（data-* 绑定不得引用
  token/jwt/identity）。
- 新增 `infra/verify_voice_studio_livekit_input.py`（验收 harness，
  supervisor 显式运行）：经 importlib 复用
  `verify_web_livekit_client.py` 全部加固模式——API 只读 preflight
  + 契约派生 LiveKit 信令探测（fail-closed）、既有验收用户
  login-only 认证（只调业务登录端点，零注册零播种——access token
  只进内存请求头）、真实 node 直启
  next start + 精确 PID 树回收（绝不按端口/进程名扫杀）、
  Chromium fake 麦克风 + 免授权 UI + microphone permission、
  `AIOS_LIVEKIT_BROWSER_LOOPBACK` 严格开关、JWT 正则脱敏与登录/
  验证分窗 console 断言。验收流程：UI 登录 → `GET /api/v1/papers`
  确定性选卷（`AIOS_VOICE_PAPER_ID` 显式 override；空串/缺失/
  不存在全部 ENV-BLOCKED，零播种零数据变更）→ `/voice/<paperId>`
  → 等 `data-voice-session-id` 非空与语音按钮就绪 → **网络监听先于
  语音链安装** → 点语音作答 → 等 `data-mic-phase="recording"`
  （M14-252 语义下必经 token→Room.connect→麦克风轨→publish 全
  成功）→ 持续 1.5s → 点「停止录音并提交识别」→ 等回 idle →
  硬断言：token 恰一次且 room===`voice-<session_id>`、transcribe
  恰一次 HTTP 200 multipart（体内 audio/wav part 与 answer.wav
  文件名经内存子串断言布尔化、字节数 > 0）、验证窗 console/
  pageerror 零、DOM 与序列化报告零 JWT（递归脱敏 + 自检命中改判
  failed）→ 三张截图与 results.json（净化 network/browser/
  livekit_probe 段，无凭据字段）落 gitignored `.verify/` →
  finally 精确 PID 树回收。网络事实只记净化元数据（method/path/
  status/timing、token 请求 room、transcribe 的 multipart 字节数
  与顶层 content-type）；**token 响应体（房间 JWT）从不读取、
  原始音频字节绝不保留、Authorization/cookie 绝不入报告**。空
  transcript 或诚实 UI clarify/error 可接受——仅当 transcribe
  HTTP 链成功（不构成流式 ASR 成功声明）。autoplay flag
  （`--autoplay-policy=no-user-gesture-required`，让既有 TTS 朗读
  链在 headless 下真实完成）显式记录于报告 browser 段可审计。
- 新增 `services/api/tests/test_verify_voice_studio_livekit_input.py`
  **44 项零网络契约测试**（不发网络请求、不启动浏览器、不装依赖、
  不读 secret）：select_paper 五路径（override 命中/确定性首卷/
  空列表/空 override/缺失 id 全 fail-closed）、
  expected_token_room 派生与 token 摘要白名单键、transcribe 事实
  净化（计数/布尔保留、原始音频字节不返回）、verify_network_facts
  fail-closed 十路径（token 零次/重复/错 room/缺 room、transcribe
  非唯一/非 200/非 multipart/缺 wav part/空体/缺失）、JWT 防线
  （find_jwt/report_has_jwt 递归/sanitize_tree 不改写原值/不可
  序列化保守判脏）、MIC_PHASES 四态与 phase_valid 拒绝未知值、
  DOM 属性契约（三属性存在 + 绑定零凭据）、进程回收复用邻居
  stop_process_tree 且源码零 /IM/pkill/killall/netstat/
  Get-Process/wmic 扫杀模式、监听先于 /voice 导航、console 恰一次
  clear（分窗）、token 响应体零读取（`.body()`/`.text()` 不出现
  于源码）、autoplay flag 入报告、硬断言锚点齐全；supervisor
  两项修正随测：login-only 认证（login_verification_learner 只调
  /api/v1/auth/login、成功返回内存 token/失败 ENV-BLOCKED；源码零
  ensure_user 零注册端点——零播种边界）与落盘防线顺序
  （finalize_results 先对未脱敏报告 JWT 自检——脏报告以 failed+
  退出码 1+自检标记收场且原始 JWT 不落盘、后递归脱敏；函数体内
  检测先于脱敏的顺序由文本契约锁定）。
- 验证：Python focused 44 passed + 邻居 harness 测试
  （test_verify_web_livekit_client + test_livekit_lan_cutover）
  合计 **138 passed**；Web 全套 **18 files / 326 tests passed**
  （hygiene +1，M14-252 契约零回归）；typecheck 0 error；lint
  0 error / 0 warning；build 编译成功路由与基点一致；ruff（changed
  Python 路径）All checks passed；`git diff --check` 干净。
- **诚实边界：本提交只交付 harness 与 mock 契约验证——真实栈
  运行（对 live API/LiveKit + 真实浏览器 + 真实麦克风）保留给
  supervisor 显式执行，未运行未预声明**；未启停任何运行时服务
  （Docker/WSL/LiveKit/API/Web/ASR/TTS/代理/模拟器）、未触碰
  DB/凭据、零真实 secret/JWT 入库（测试 JWT 形态均为合成假值）。
  不声明服务端订阅、流式 ASR、VAD、barge-in、pause/resume、远程
  设备、跨 NAT、长时浸泡或生产就绪；M4-09 维持 partial，计数
  不变 implemented 60 / partial 3；`production_ready`/
  `release_ready`/`public_ready` 均 false 不变。

## M14-253 — CI Ruff 依赖稳定性（requirements-dev 锁 ruff==0.16.10）

- 动因：PR #339（零 .py 变更）API CI 仅 Ruff 失败——失败 run 38096599374
  安装 ruff 0.17.0，对存量代码新增 44 个发现；对照成功 run 37863737266
  安装 0.16.10 全绿。根因是 `ruff>=0.14,<1` 未锁 minor，上游新 minor
  使 lint 规则集传递性漂移。最小修复：锁回已知良好版 0.16.10；本切片
  不对存量代码批量改写 UP017。
- 变更：`services/api/requirements-dev.txt` 的 ruff 区间 `>=0.14,<1` →
  `==0.16.10`，附注释（lint 规则集只随显式升级变更，不随未锁传递性
  新版本变化；记录两次 CI run 对照）。生产 requirements.txt 零改动。
- 验证（worktree m14-253-ci-ruff-stability，基线 f8259b07）：
  - `uvx ruff@0.16.10 check services/api`（仓库根，与 CI 同命令）→
    All checks passed（0 发现，exit 0），与成功 run 一致；
  - `uvx ruff@0.17.0 check services/api --statistics` → Found 44 errors
    （41 UP017 / 2 I001 / 1 FURB162，exit 1），精确复现失败 run 的 44 项；
  - worktree `.venv`（uv CPython 3.11.15）安装 requirements.txt +
    修改后 requirements-dev.txt → 实装 ruff 0.16.10，`python -m ruff
    check services/api` 全绿（pin 解析与安装路径双重验证）；
  - 回归：`python -m pytest services/api`（无 DB 环境，DATABASE_URL 与
    AIOS_PG_TEST_URL 均空）→ **5841 passed, 36 skipped**（36 skipped 为
    真实 PG 集成项按 test_gate 设计跳过，本机未启动 Docker/PG；2
    warnings 为既有 aiosqlite 线程清理时序告警，与本改动无关）；
  - `git diff --check` 干净；新增行无敏感值/本机绝对路径/U+FFFD。

## M14-252 — Web VoiceStudio LiveKit 管理语音输入（apps/web only，零服务端/生产变更；输入传输切片，非流式）
## M14-252 — Web VoiceStudio LiveKit 管理语音输入（apps/web only，零服务端/生产变更；输入传输切片，非流式）

- 动因：M14-251 的浏览器录音桥接每次作答独立开关麦克风，LiveKit
  房间/轨道零接入。本切片把语音输入传输升级为 LiveKit 管理：首次
  语音作答懒获取一条本地麦克风音轨、连接房间、发布该轨，同一已
  发布轨贯穿整场练习的每段 utterance 录音与既有
  `POST /api/v1/voice/transcribe` 上送；房间/音轨跨题存活，完卷/
  unmount 清理。**不声明服务端订阅、流式 ASR、VAD、barge-in、
  pause/resume 或 M4-09/缺口 3 关闭。**
- 新增 `apps/web/src/lib/livekit-voice-input.ts` 控制器：
  `voiceRoomName`（session_id → `voice-<id>` 确定性房间名，请求
  token 前对照服务端 `^[A-Za-z0-9_-]{3,64}$` 契约校验，不安全
  id 零网络拒绝）、`connectVoiceInput`（token → `Room.connect` →
  `createLocalAudioTrack` → `publishTrack` 顺序编排；**token 只作
  connect 局部参数**——绝不进入控制器 state/DOM/日志/错误，错误
  经 sanitizeError JWT 脱敏 + 200 字符截断；token/connect/mic/
  publish/超时失败先释放已获资源（停麦克风、断房间）再抛；各步
  withTimeout 兜底 10–20s 绝不挂起；复用 livekit-check.ts 的
  超时/脱敏/常量，不重复造轮）、控制器三面（`recordWav`——从
  已发布轨的 mediaStreamTrack 构造流走提供流录音入口，不再
  republish；`state`——只读投影（status/room/identity/error，
  无 token）；`disconnect`——幂等收尾恰一次停麦克风+断房间，
  安全用于 finish/unmount；断连事件/轨 ended 即失效——recordWav
  如实拒绝要求显式重连，不静默复用 stale 控制器）、
  `getOrCreateVoiceInput`（existing 已连接原样复用零新请求；
  stale 先收尾再显式新建）。`createRoom`/`createLocalAudioTrack`
  为单元测试注入点（零真实 LiveKit 服务）。
- `wav-recorder.ts` 重构（M14-251 行为零改动）：拆出共享核心
  `recordStreamToWav` 与**提供流入口** `recordAndEncodeWavFromStream`
  （零 getUserMedia；音轨所有权显式化——`ownsTracks` 缺省
  false=调用方/LiveKit 拥有，utterance 完成不停轨；true=本次
  调用拥有恒停止）；直接路径 `recordAndEncodeWav` 仍拥有并恒停
  自己的轨；60s 默认/20MB 上限/PCM-mono-16bit/全部诚实错误保留；
  `stopActiveRecording` 对两入口共用同一模块级占用面照常生效。
- `voice-studio.tsx` 集成：语音按钮改走 `getOrCreateVoiceInput`
  （**首次点击懒连接，页面加载/渲染零麦克风请求**），
  `recordImpl: () => active.recordWav()` 注入既有
  `recordTranscriptViaServerAsr` 编排（WAV → /transcribe → 服务端
  transcript → /answers 权威链零改动）；micPhase 扩四态
  （idle/connecting/recording/transcribing——connecting 短暂且
  各步超时兜底**绝不永久禁用按钮**，recording 期按钮仍复用
  「停止并提交」保持可用）；LiveKit 失败/断连如实提示可重试
  （失败清 stale 引用，下次点击显式重连）——**绝不静默回退
  直接浏览器录音**；文字作答与选项点击零改动；完卷
  （completeExam）与 unmount（纯清理 effect：零 setState/零
  麦克风请求/零答案流——effect 集恰两个：启动链 + 本清理）双
  路径 `releaseVoiceInput` 幂等收尾；语音索引页文案如实更新
  （LiveKit 管理输入 + 服务端 ASR/TTS + 剩余流式边界）。
- 新增 `livekit-voice-input.test.ts` **19 项行为测试**（stub
  fetch + 注入 createRoom/createLocalAudioTrack + MediaRecorder/
  AudioContext/MediaStream 桩：房间名确定性/不同 session 不同名/
  不安全 id 拒绝；token → connect → localTrack → publish 顺序、
  token 恰作 connect 参数（state JSON 零 JWT）、单轨复用（二次
  utterance 零 token/connect/publish）、record 用已发布轨
  不 republish 且 utterance 完不停轨；token 失败/connect 失败
  （含 JWT 脱敏）/mic 失败/publish 失败/token 超时各自零活资源
  残留；断连事件/轨 ended 失效；disconnect 幂等恰一次；
  getOrCreate 复用/stale 重建/null 新建）。`wav-recorder.test.ts`
  增 **6 项**提供流行为测试（零 getUserMedia 录制上传既有字节、
  默认所有权不停轨、ownsTracks=true 恒停（成功/失败）、
  stopActiveRecording 生效与模块引用复位、超时自动停止不停
  调用方轨）。`react-hooks-hygiene.test.ts` voice-studio 段等价
  更新（effect 集恰两个：启动链 + unmount 纯清理——体内零
  setState/零 getUserMedia；M14-252 三项新增：语音按钮走 LiveKit
  控制器**零直接录音回退**、完卷/unmount 双路径收尾、失败如实
  不静默回退；既有权威链断言全部保持）。
- 诚实边界：**这是 Web 输入传输集成切片——服务端订阅、流式
  ASR、VAD、barge-in、pause/resume 均未接入**，utterance 仍整段
  录制上送 /transcribe（非流式）；不声明 M4-09 或缺口 3 关闭
  （缺口 3 收窄为「Web 输入传输已 LiveKit 管理、服务端订阅/流式
  链未接入」），M4-09 维持 partial，计数不变 implemented 60 /
  partial 3。真实 LiveKit 服务/真实浏览器麦克风端到端冒烟仍
  缺位（vitest node 环境 stub + 注入点行为断言）；零服务端变更
  （未启停 Docker/WSL/LiveKit/API/Web/ASR/TTS/代理/模拟器或任何
  生产服务，未触碰 DB/凭据——token 测试值为结构相同的假 JWT，
  真凭据零入库零打印）；`production_ready`/`release_ready`/
  `public_ready` 均 false 不变。

## M14-251 — Web voice-studio 服务端 ASR 听写通道（apps/web only，零服务端变更）

- 动因：M14-250 后 voice-studio 朗读已走服务端 TTS，但听写链仍是
  浏览器 SpeechRecognition 本地设备——服务端 ASR adapter
  （`POST /api/v1/voice/transcribe`，M4-02/M14-01 三模式路由 +
  fallback 头透出）在 Web 侧零消费者，浏览器识别结果无法进入
  服务端转写权威链。本切片把听写切换为服务端 ASR 通道：用户在
  浏览器录音，客户端编码真实 WAV 上送既有认证端点，服务端返回
  的 transcript 继续走既有权威 VoiceSession `/answers` 流。
  **这是浏览器录音上送桥接，刻意不是 LiveKit**。
- 新增 `apps/web/src/lib/server-asr.ts` 通道模块：
  `transcribeAudioWav`（multipart FormData POST
  /api/v1/voice/transcribe——file part 名 `audio`、filename
  `answer.wav`、MIME `audio/wav`；credentials include、cache
  no-store、不手写 Content-Type（multipart boundary 由浏览器
  生成）；错误语义与 request() 一致——401 跳登录、非 2xx →
  ApiError 携服务端 detail（detail 非字符串时落安全通用文案
  「服务端语音识别失败」）；服务端 TranscriptionOut
  （id/text/confidence/provider/latency_ms/audio_bytes/
  audio_stored/audio_object_key）忠实映射；X-Voice-Provider/
  X-Voice-Fallback 头原样透出，缺席不猜——provider 落
  "unknown"、fallback 落 false）。
- 新增 `apps/web/src/lib/wav-recorder.ts` 录音/编码模块：
  `recordAndEncodeWav`（`navigator.mediaDevices.getUserMedia`
  audio-only 约束 → `MediaRecorder` 采集 → Web Audio 解码浏览器
  容器 → 本地重编码 RIFF/WAV：PCM、多声道均值混缩 mono、16-bit
  小端；默认 60s 上限到点自动停止并产出有效 WAV；不支持 API/
  权限被拒/设备缺失/零数据/解码失败/超 20MB（与服务端 413 上限
  同口径，超限不出浏览器）均如实 reject，绝不静默回退浏览器
  识别）、`stopActiveRecording`（模块级活跃录音的手动停止面，
  幂等 no-op）、`encodeWavMono16`（纯函数 WAV 编码器）。资源
  诚实回收：超时定时器、recorder 监听、音轨/流、AudioContext
  在成功/失败/手动停止/超时四条路径上一律清理。
- `voice-session-flow.ts`：新增 `recordTranscriptViaServerAsr`
  （录音 → WAV → /transcribe → 服务端 text 唯一 transcript
  权威，本层不解析不猜答案；onRecorded 阶段回调供 UI 观察
  recording → transcribing 转换；recordImpl/transcribeImpl 供
  测试注入）；**`tracedListen` 删除**——asr 时延以服务端
  /transcribe 内自动埋点（`_record_trace stage="asr"`）为唯一
  权威，客户端听写链零 `/voice/trace` 请求（M14-250 R1 的 tts
  同口径，避免 /trace/summary 同 stage 双计数）。
- `browser-speech.ts` **整体删除**（listenOnce 无消费者，不留
  死回退）；`voice-trace.ts` 注释同步（客户端可上报边界归零——
  asr/tts 均以服务端自动埋点为唯一权威；通用模块为未来 vad/
  llm/first_audio 的真实可观测边界保留，行为零改动，
  voice-trace.test.ts 零改动全绿）。
- `voice-studio.tsx`：听写链重写——busy 单态改 micPhase 三态
  （idle/recording/transcribing）；录音期间麦克风按钮**保持可用
  并复用为「停止并提交」**（stopActiveRecording 触发录音收尾，
  promise 链自然继续转写；仅识别阶段禁用）；录音/识别/权限
  失败/不支持/服务端失败状态可辨（aria-label + 文案区分）、
  错误如实提示不静默降级；既有权威 `/answers`、event_id 重试、
  409 realign、澄清、文字作答、选项点击流零改动；M14-189 约束
  保持（唯一 effect 启动链、零 set-state-in-effect、朗读全程
  事件化）。
- 新增 `server-asr.test.ts` **12 项行为测试**（stub 全局
  fetch/window 实证：multipart 字段/文件名/MIME/init 语义、
  TranscriptionOut 忠实映射（含 audio_object_key=null 形态）、
  provider/fallback 头三态、422/502/413 → ApiError 携 detail、
  detail 非字符串落安全文案、401 跳登录（含登录页防循环）、
  网络失败原样透传、**零 /voice/trace**（成功/失败链均只发
  /transcribe）、无类型 Blob 入参 → 上送 File 恒 answer.wav /
  audio/wav 字节逐一致（MIME 不依赖入参——修正 2））；
  新增 `wav-recorder.test.ts` **22 项行为测试**
  （stub getUserMedia/MediaRecorder/AudioContext 实证：手动停止/
  超时自动停止/默认 60s 不缩水/onerror 如实 reject、资源恒清理
  （成功/解码失败/getUserMedia 失败/**MediaRecorder 构造失败
  ——已获得音轨仍恒停止、活跃引用不残留（修正 1）**/引用
  复位）、WAV 头
  完整性（RIFF/WAVE/fmt PCM/mono/16bit/byteRate/blockAlign/
  data 长度）、样本映射（0/±0.5/±1 精确 int16）、多声道均值
  混缩、容器字节透传解码、零 chunk/零帧/超限/不支持/权限/
  设备/解码引擎缺席的诚实拒绝）。
- **supervisor review 修正（两项验收缺陷，amend 回原提交）**：
  ① `recordAndEncodeWav` 中 `new MediaRecorder(stream)` 构造
  失败时 getUserMedia 已授予的音轨不会被停止（麦克风占用泄漏）
  ——构造调用纳入独立 try/catch，失败先 `track.stop()` 释放全部
  已获得音轨再抛「无法启动录音：…」；模块级活跃录音引用在赋值
  之前，构造失败不残留（`stopActiveRecording` 保持幂等 no-op）；
  ② `transcribeAudioWav` 的 `form.append("audio", wav,
  "answer.wav")` 会原样继承入参 Blob 的 MIME——无类型 Blob
  （type=""）上送 File 的 MIME 为空串，违反「恒 audio/wav」通道
  契约——先以 `{ type: "audio/wav" }` 重新装包再 append，MIME
  恒定不依赖入参、字节原样透传。两项各补一项行为测试
  （11+21 → 12+22），均 RED（临时还原实现实证新测试失败）后
  GREEN；全套 17 files/297 passed。
  `voice-session-flow.test.ts` 更新（tracedListen 两项由 M14-251
  判定废除，recordTranscriptViaServerAsr 四项新增——完整链
  multipart 上送 + 零 trace、onRecorded 时序、录音/转写失败
  原样抛出）；`react-hooks-hygiene.test.ts` voice-studio 段
  新增三项等价约束（零 SpeechRecognition/tracedListen/
  listenOnce 残留、录音期按钮保持可用仅识别期禁用、micPhase
  三态可辨）；`voice-session-api.test.ts` **零改动**（全绿）。
- 不声明 M4-09 或缺口 3 关闭：缺口 3 进一步收窄为「读与写均
  已走服务端 ASR/TTS（浏览器录音→WAV 上送桥接）、LiveKit 流式
  链（VAD/barge-in/pause/resume）未进 Web UI」；M4-09 维持
  partial（客户端已无可上报边界；vad/llm/first_audio 无 Web
  埋点），计数不变 implemented 60 / partial 3。真实 provider/
  真实浏览器麦克风端到端冒烟仍缺位；零服务端变更（未重跑
  pytest，服务端语义以既有 test_voice ASR 契约为准），未启停
  容器/服务，未触碰 DB/LiveKit/凭据，生产口径不变
  （production_ready=false / release_ready=false /
  public_ready=false）。

## M14-250 — Web voice-studio 服务端 TTS 通道（apps/web only，零服务端变更）

- 动因：M14-249 后 voice-studio 已消费服务端权威 VoiceSession，但
  朗读链仍是浏览器 speechSynthesis 本地输出设备；服务端 TTS
  adapter（`POST /api/v1/voice/synthesize`，M4-02/M14-01 三模式
  路由 + fallback 透出）与 providers 视图在 Web 侧零消费者。本切片
  把朗读切换为服务端 TTS 通道——与 Android M12-03 announce 链
  （synthesize → 播放 → 真实完成才发读题回执）同构。
- 新增 `apps/web/src/lib/server-tts.ts` 通道模块：
  `synthesizeSpeech`（POST /synthesize——credentials include、401
  跳登录、非 2xx → ApiError 携服务端 detail，错误语义与 request()
  一致；响应体为 WAV 字节非 JSON；X-Voice-Provider/
  X-Voice-Fallback 头原样透出；空字节如实拒绝，绝不把空合成当
  可播放语音）、`playWavAudio`（object URL + HTMLAudioElement：
  **ended 才 resolve**，error 事件/play() 拒绝（如自动播放策略）
  如实 reject，object URL 无论成败恒回收；新播放开始时切断上一段
  未完成播放——被放弃链的 promise 不再结算，对应读题回执事件
  不发不谎报）、`stopServerTtsPlayback`（收尾停止：pause + 回收，
  替代浏览器朗读时代的 cancel；未决播放不再结算）、
  `speakWithServerTts`（合成→播放组合，播放真实完成才 resolve）。
- `voice-session-flow.ts`：**R1 修正（supervisor Round 1）——移除
  客户端 tts 埋点**：`tracedSpeak`（withVoiceTrace("tts") 包装）
  整个删除，voice-studio speakPhase 直连 `speakWithServerTts`；
  成功/失败的服务端 TTS 朗读**只发 `/synthesize`、零
  `/voice/trace` 请求**——tts 时延以服务端 /synthesize 内自动埋点
  （source=server，仅合成耗时）为唯一权威，避免 /trace/summary
  同 stage 双计数。`tracedListen`（asr span）原样保留；
  `voice-trace.ts` 头注释同步（客户端可观测边界收窄为 asr 一处；
  TRACE_STAGES 仍完整镜像服务端白名单）。读题回执事件时序（各段
  真实完成才发 question_read/options_read，失败/中断不发）语义零
  改动。`browser-speech.ts` 移除已无消费者的 `speakUtterance`，
  保留 `listenOnce`（听写仍浏览器原生输入设备）。
- `voice-studio.tsx` 接入：speakPhase 直连 `speakWithServerTts`；
  启动链 promise 回调内尽力而为拉取 providers 视图（失败缺省——
  徽标缺席不阻塞作答不伪造通道），进度卡透出 TTS 通道徽标
  （`data-testid="tts-channel"`；tone 降级如实标注「降级替身，非
  真实语音」，照播不静默换回浏览器 TTS——通道事实不虚报）；
  `completeExam` 改 `stopServerTtsPlayback()`。M14-189 约束保持：
  唯一 effect 启动链（providers/徽标更新全在 promise 回调）、朗读
  全程事件化、零 set-state-in-effect。
- `types.ts`/`api.ts`：新增 `VoiceProvidersView`/`VoiceProviderView`
  契约类型与 `api.voiceProviders()`（GET /api/v1/voice/providers，
  snake_case 一一对应、provider/fallback 原样透出不虚报）。
- 新增 `server-tts.test.ts` **17 项行为测试**（stub 全局
  fetch/Audio/URL 实证：synthesize HTTP 契约（URL/method/body 恰
  text/credentials/JSON 头）+ provider/fallback 头三态、422/502 →
  ApiError 携 detail、401 跳登录、空字节拒绝、ended 才 resolve/
  error/play 拒绝/URL 恒回收/新播放切断旧播放、stopServerTts
  Playback 停止与幂等、合成失败零播放、api.voiceProviders 契约、
  **R1 零客户端 tts 埋点**（成功/失败均只发 /synthesize、零
  /voice/trace——迟到的 fire-and-forget 上报亦实证为零））。
  `react-hooks-hygiene.test.ts` voice-studio 段更新为等价约束
  （38→40：收尾改 stopServerTtsPlayback、朗读链零 speechSynthesis/
  speakUtterance 残留、通道徽标透出 providers）；
  `voice-session-api.test.ts` **零改动**（30 项全绿）；
  `voice-session-flow.test.ts` 随 R1 更新（27→26：删 tts span 两
  项、补听写失败零上报一项——M14-249 钉住的客户端 tts span 行为
  由 R1 判定废除，服务端埋点为唯一权威）。
- **边界**：不声明 M4-09 或 capability gap 3 关闭——缺口 3 进一步
  收窄为「朗读已走服务端 TTS、听写仍浏览器原生（服务端 ASR/
  LiveKit 未进 Web UI）」；M4-09 维持 partial（vad/llm/
  first_audio 无 Web 埋点），矩阵计数不变 implemented 60 /
  partial 3。服务端 TTS 在 local 未配置引擎时降级 tone 替身
  （headers/徽标如实透出；Web 照播不谎报，是否配置真实引擎为
  服务端部署决策）；真实 provider（local-cosyvoice/cloud-openai-tts）
  端到端音频质量未在本切片验证（无真实服务端/浏览器冒烟，与仓库
  测试口径一致）。零服务端/生产变更（未重跑 pytest，服务端语义以
  既有契约为准）、未启停容器/服务、未触碰 DB/LiveKit/凭据、
  `production_ready=false`/`release_ready=false`/`public_ready=false`
  不变。验证（2026-10-08 worktree 内真实执行，R1 修正后复跑）：
  focused 17+26+30+40 passed；全套 `npm run test --workspace
  apps/web` **15 files / 258 passed**（14 files/240 基点 +1 文件
  +17 通道测试 +2 hygiene −1 R1 移除的 tts span 测试净额，零回归）；
  typecheck 0 error；lint 0 error 0 warning；build 编译成功（13
  路由与基点一致）；`git diff --check` 干净；新增/改动行扫描
  0 secret / 0 绝对本地路径 / 0 U+FFFD。证据：
  `docs/evidence/m14-250-web-voice-server-tts/README.md`。单本地
  commit（supervisor R1 修正 amend 回原提交，仍恰一个），不 push、
  不开 PR。

## M14-249 — Web voice-studio 接入权威 VoiceSession（apps/web only，零服务端变更）

- 动因：M14-248 已备 Web 侧服务端 VoiceSession 契约层，但
  voice-studio 仍走本地自主流程——`api.saveAnswer` 直提（客户端自管
  序号）、本地 answers record 当权威、`parseSpokenAnswer` 客户端猜
  答案。本切片把 voice-studio 改为消费服务端权威 VoiceSession：
  浏览器 SpeechRecognition/speechSynthesis 只是输入输出设备，状态、
  题面、已提交答案、规范化结果、FSM、resume/report 全以服务端为
  唯一权威。
- 新增 `apps/web/src/lib/voice-session-flow.ts` 编排层：
  `startVoiceSession`（**启动顺序** startExam 成功 → create →
  resume；startExam 失败绝不创建 VoiceSession；404 如实失败不伪造
  可用）、`speakQuestionWithEvents`（朗读拆题面/选项两段，各段真实
  完成（resolve）后才发 `question_read`/`options_read`，失败/中断
  不发不谎报；还欠哪个回执由服务端已记录的 status 决定，已确认完成
  的部分纯重放零事件）、`submitAnswerForSession`（/answers 权威
  提交——transcript 原文上送由服务端解析+规范化；event_id 一次逻辑
  答案恰生成一次，5xx/网络错误**同键重试**至多 3 次、4xx 不重试）、
  `reconcileSession`（409 后 resume 重新对齐；终态 resume 409 → get
  会话本体分流收尾；404 原样抛出）、`advanceFlow`（推进命令按服务端
  status 选择 commit_confirmed/skip，下题 vs 全卷完成判定只用服务端
  question_index/question_total；REPORT_READY → submitExam +
  权威语音报告）、`finishVoiceExam`（先提交判分再取报告投影，不自行
  评分）、`tracedSpeak`/`tracedListen`（asr/tts 埋点携带 create
  回传的**真实 session_id**）。客户端不复制 FSM 转移表、不推演新
  状态——目标状态一律取自服务端响应。
- 新增 `apps/web/src/lib/browser-speech.ts`（speakUtterance/
  listenOnce 浏览器 IO 薄封装，可注入替换）；`voice-studio.tsx` 重写
  接入：权威 `VoiceFlowView` 驱动渲染（进度/状态徽标用服务端
  question_index/question_total/status，选项选中态用服务端
  committed_answer，澄清文案展示服务端 clarified_question）；语音/
  文字/选项点击统一 `submitTranscript` → /answers（选项点击转服务端
  可靠解析 transcript：mcq「选 {key}」、判断题选项文本）；accepted
  自动推进 + accepted=false 澄清停留（不猜答案）；409 → resume
  重新对齐后按服务端状态继续；REPORT_READY 收尾后权威报告进入
  state/视图模型（`data-testid="voice-report"`）并保留跳转
  `/review/{examId}` 既有体验。M14-189 约束保持：唯一 effect 为启动
  链（状态更新全在 promise 回调），朗读只在启动回调/切题回调/重复
  读题按钮发起，零 set-state-in-effect。
- `parse-answer.ts` 收窄：删除 `parseSpokenAnswer`+KEY_WORDS（客户端
  猜答案）与整段 `speakableQuestion`，新增 `questionHeadText`/
  `optionsTailText`（两段朗读文案）/`optionClickTranscript`；
  `optionLabel`/`answerLabel` 原样保留（review-view 在用）。
  `voice-trace.ts` 过时注释更新（session_id 不再恒缺省）。
- 新增 `voice-session-flow.test.ts` **27 项行为测试**（stub 全局
  fetch 实证 URL/method/body/顺序/时序，无源码字符串断言）：create→
  resume 启动顺序与 startExam 失败零创建、create/resume 404 如实
  失败、TTS 完成后才发读题事件（deferred 门控逐步实证，含失败不发）、
  /answers 重试 event_id 恒等（三次 body 逐键一致）/新逻辑答案新键/
  4xx 不重试/澄清透传、409 后 resume 对齐（active/终态分流/404）、
  REPORT_READY 先 submitExam 再 report（顺序实证）+ advanceFlow 三
  形态、trace asr/tts 携带真实 session_id、optionClickTranscript
  形态。`react-hooks-hygiene.test.ts` voice-studio 段更新为等价
  约束（37→38 项：唯一 effect 启动链/effect 体内零同步状态更新/
  首题朗读在启动回调/切题朗读在 advanceFrom 且完成分支不朗读/
  重复读题按钮直调/speaking 生命周期与 TTS 取消/started 守卫）；
  `voice-session-api.test.ts` 零改动 30 项全绿。
- **边界**：不声明 M4-09 或 capability gap 3 关闭——缺口 3 进一步
  收窄为「权威链已接、IO 仍浏览器原生（服务端 ASR/TTS/LiveKit 未进
  Web UI）」；M4-09 维持 partial（vad/llm/first_audio 无 Web 埋点），
  矩阵计数不变 implemented 60 / partial 3。播报期提交/跳过按服务端
  边界 409 如实提示并 realign（barge_in/pause/resume UI 入口为后续
  空间）；语音报告完整分层播报为后续空间。零服务端/生产变更（未重跑
  pytest，服务端语义以既有契约为准）、未启停容器/服务、未触碰
  DB/LiveKit/凭据、`production_ready=false`/`release_ready=false`/
  `public_ready=false` 不变。验证（2026-10-08 worktree 内真实执行）：
  focused 27+30+38 passed；全套 `npm run test --workspace apps/web`
  **14 files / 240 passed**（零回归）；typecheck 0 error；lint
  0 error 0 warning；build 编译成功（路由划分与基点一致）；
  `git diff --check` 干净；新增/改动行扫描（1316 行）0 secret /
  0 绝对本地路径 / 0 U+FFFD。证据：
  `docs/evidence/m14-249-web-voice-session-ui/README.md`。单本地
  commit，不 push、不开 PR。

## M14-248 — Web authoritative VoiceSession API contract / adapter（契约层；apps/web only，不接 UI）

- 动因：M14-245 矩阵缺口 3（Web UI 与服务端语音链未合并）的前置件
  ——服务端 VoiceSession 契约（M4-03/04/05/07/08）真实存在且
  Android 已接（M12-03），但 apps/web 零客户端契约面。本切片只补
  契约层（types + API 方法 + 契约测试），**不接入、不替换现有
  voice-studio UI 流程**。
- `apps/web/src/lib/types.ts` 新增与服务端 Pydantic snake_case 一一
  对应的 VoiceSession contract types：create/list/get/resume/
  command/intent/answer/report 全链（`VoiceSession` 七字段、
  `VoiceSessionResume` 当前题公开投影、`VoiceSessionReport` 播报投影
  等）；`status: string` 保留服务端 8 状态原词——客户端不定义状态
  集合、不推演转移，未知状态按 string 原样接收；请求可空字段与
  服务端 `str | None = None` 一一对应（显式传 null = 缺省语义）。
- `apps/web/src/lib/api.ts` 新增 `api.voiceSessions` 八方法：
  create（POST `/api/v1/voice/sessions`，body 恰 `exam_id`）、list
  （GET `?exam_id=`，必填 query 经 encodeURIComponent）、get/resume/
  report（GET 动态路径）、command/intent/answer（POST 动态路径，
  body 原样序列化零虚增字段）；全部经既有 `request()` 统一 client
  （credentials=include + JSON + no-store + ApiError 语义继承）。
  **R1**：六个动态路径统一经 `voiceSessionPath` 私有 helper——
  encodeURIComponent 恒单 segment，session_id 含 `/ ? # 空格` 等
  危险字符时不拆 route、不注入 query/fragment（契约测试用
  `sess/1?x#y`→`sess%2F1%3Fx%23y` 六路径逐一实证）。
  新增 `newVoiceAnswerEventId()`：answers 幂等键 helper——**R1
  运行时安全降级链**（`globalThis.crypto?.randomUUID` →
  `getRandomValues` 逐字节 + 版本/变体位置位 → `Math.random`
  fallback，恒合法 UUID v4 36 字符 ∈ 服务端 [4,64] 界内；非安全
  上下文（LAN/公网 HTTP——randomUUID 为 secure-context-only）与
  SSR/无 WebCrypto 环境不崩溃；与 Android 同策略）；
  **event_id 必由调用方传入**——API 层绝不隐式生成（隐式生成会让
  重试换键、破坏服务端幂等去重），一次逻辑事件生成一次、重试复用
  同一值（契约测试实证失败后重试 body 逐字节不变，降级环境同样
  实证）。
- 新增 `apps/web/src/lib/voice-session-api.test.ts` 30 项 vitest 契约
  测试（TDD RED 先行——首轮 26/26 失败实证 `api.voiceSessions`
  缺失；R1 追加 4 项先 4/4 失败实证缺陷后转绿）：每方法 URL/
  method/body（全字段 + 最小载荷键集恰等）、query 编码、八方法
  credentials/headers/cache 继承、响应 JSON 原样透传（含未知
  status 原词与 resume/report 投影）、helper UUID v4 格式/长度
  界内/200 次唯一/重试稳定、六动态路径危险字符单 segment 编码、
  getRandomValues-only（mulberry32 确定性 PRNG 模拟）与完全无
  WebCrypto 环境 200 唯一、载荷 deep equal 零添加键、非 2xx 经
  ApiError 原样抛出。不为 UI 行为写伪测试（voice-studio 零改动）。
- **边界**：不声明 M4-09 或 capability gap 3 关闭——缺口 3 仅收窄
  为「Web 契约层已备、UI 未接入」，M4-09 维持 partial（vad/llm/
  first_audio 仍无 Web 埋点），矩阵计数不变 implemented 60 /
  partial 3。零服务端/生产变更：未改任何 API 行为（未重跑 pytest，
  服务端语义以既有契约为准）、未启停容器/服务、未触碰 DB/LiveKit/
  凭据、`production_ready=false` / `release_ready=false` /
  `public_ready=false` 不变。验证（2026-10-07 worktree 内真实执行）：
  focused 30 passed；全套 `npm run test --workspace apps/web`
  **13 files / 212 passed**（零回归）；typecheck 0 error；lint 0
  error 0 warning；build 12 路由编译成功；`git diff --check` 干净；
  新增/改动行扫描（初版 201 + R1 增量 158 diff insertions）0
  secret / 0 绝对本地路径 / 0 U+FFFD。证据：
  `docs/evidence/m14-248-web-voice-session-client/README.md`。单本地
  commit（supervisor R1 修正 amend 回原提交，仍恰一个），不 push、
  不开 PR。

## M14-247 — Web 客户端语音时延埋点（M4-09 诚实可测切片：浏览器边界 asr/tts；apps/web only）

- 动因：M14-245 能力真相矩阵判定 M4-09（Latency tracing）为 partial——
  服务端 asr/tts/intent/fsm 自动埋点与 p50/p95 聚合视图已在，但
  `apps/web` 无任何调用 `POST /api/v1/voice/trace` 的代码（矩阵缺口 4），
  客户端时延闭环未打通。本切片只补 Web 浏览器**真实可观测**的边界，
  不虚报测不到的环节，也不声称完整 LiveKit/ASR/TTS 会话覆盖。
- 新增 `apps/web/src/lib/voice-trace.ts`：`TRACE_STAGES` 七阶段白名单
  （vad/asr/intent/fsm/llm/tts/first_audio，与 services/api
  `app/domain/voice_trace.py` 同口径）；`buildTraceSpanPayload` 纯函数——
  `duration_ms` 四舍五入为整数后必须落在 [1,600000]，**越界返回 null
  不截断不虚报**（与 Android 端 coerceIn 截断不同，为有意选择）；
  可选 `session_id/exam_id/question_id` 仅真实上下文可用时携带（空串/
  undefined 一律不进载荷）；`submitVoiceTrace` 专用 fetch POST
  `/api/v1/voice/trace`（credentials include + JSON，**不走 api.ts
  request()**——401 登录跳转语义对观测上报是错误行为；网络失败/非 2xx
  静默 resolve 绝不 reject）；`withVoiceTrace` 计时包装——成功完成后
  fire-and-forget 上报，业务异常原样透传且零上报（失败调用不构成时延
  样本），埋点永不改变主流程语义。
- `voice-studio.tsx` 仅两处真实边界插桩：`listenOnce()` 外围 `asr`
  （SpeechRecognition 听写耗时）、`speakLocal()` 外围 `tts`
  （speechSynthesis 朗读耗时）；`exam_id` 经 `examIdRef`/`session.exam_id`
  真实在位，`question_id` 为当前题；**`session_id` 不携带**——该流程走
  `/papers/{id}/exams`（mode=voice）不创建 VoiceSession（FSM），无真实
  来源。M14-189 契约钉住的三处 `speak(...)` 调用字符串零改动
  （`react-hooks-hygiene.test.ts` 全绿）。
- 不虚报 vad/llm/first_audio：三阶段发生在 LiveKit/服务端语音链与上游
  模型（矩阵缺口 3——Web UI 与服务端语音链未合并），浏览器流程测不到，
  本切片不为其提供调用面。**M4-09 维持 🟡 partial**（M14-245 矩阵
  M4-09 行不改判；缺口 4 的「apps/web 零调用」收窄为 asr/tts 已接、
  vad/llm/first_audio 仍无 Web 埋点），计数不变 implemented 60 /
  partial 3。
- 新增 `voice-trace.test.ts` 15 项 vitest（TDD RED 先行，先实证模块
  缺失失败再实现转绿）：载荷构造、七阶段白名单与非法 stage、duration
  取整/界内边界/越界拒绝、可选 ID 携带/省略/空串、POST 端点方法凭据、
  无上下文请求体恰两键、非法载荷零网络、网络失败与非 2xx 静默、
  withVoiceTrace 成功透传+上报、失败原错误引用透传+零上报、上报通道
  故障不影响业务结果。
- 验证（worktree 内真实执行，2026-10-07）：`npm run test --workspace
  apps/web` **12 files / 182 tests passed**；`npm run typecheck` 0
  error；`npm run lint` 0 error / 0 warning；`npm run build --workspace
  apps/web` 12 路由编译成功；`git diff --check` 干净；新增行扫描
  （361 行）0 secret / 0 绝对本地路径 / 0 U+FFFD。零服务端/生产变更：
  未改任何 API 契约（服务端行为以既有 `test_voice_trace.py` 契约为准，
  未重跑 pytest）、未启停容器/服务、未触碰 DB/凭据、未改 readiness
  标志（production_ready=false / release_ready=false / public_ready=
  false 不变）、未做生产/部署/真实浏览器级验证。证据：
  `docs/evidence/m14-247-web-voice-trace/README.md`。单本地 commit，
  不 push、不开 PR。

## M14-246 — API 可观测性（M0-03 缺口关闭：/readyz + 结构化 JSON 日志 + 全局异常处理）

- 动因：M14-245 能力真相矩阵判定 M0-03（FastAPI skeleton）为 partial，
  缺口为独立 readiness 端点、结构化（JSON）日志、全局 exception handler
  注册（矩阵 §5 缺口 6 / §7 切片 6）。本切片按切片候选 6 实施，三缺项
  全部补齐并以后述契约测试锚定；M14-245 矩阵 M0-03 行同步改判 ✅
  （现行口径 implemented 60 / partial 3，注记保留审计基点原判定）。
- `/readyz` readiness 端点（与 `/health` liveness 语义分离）：默认检查
  = 启动装配完成（repository 已接线，内存/DB 模式皆可判、不依赖外部
  服务）；依赖检查经 `app.state.readiness_checks` 注入（同步/异步均可），
  检查全过 200 `{"status":"ready","checks":{...}}`、任一失败 503
  not_ready；单项检查抛异常不炸端点，reason 只取异常类名（不透出异常
  文本/连接串）；**reason 安全面**（复审追加）：`sanitize_reason` 在
  readiness 边界净化一切 reason——安全文案与异常类名保留，含控制字符/
  URL/连接串形态（`://` 或 user:pass@host）/敏感标记（token/secret/
  password 等，裸 "key" 不算——KeyError 放行）/超长（>128）/不透明
  长串（无空白且 >48 字符，终审追加——随机凭据形态可不含敏感词或 URL
  语法，保守拒绝；含空白的人类可读长文案保留）的 reason 一律固定安全
  回退，部署检查误写凭据不会经未认证的 `/readyz` 泄出；**空注册表
  fail-closed**（终审追加）：检查注册表为空（`{}`/None）→ 503 + 固定
  安全诊断条目，绝不因 `all([])` 恒真虚报 ready；认证开启时与
  `/health` 同为豁免路径（探针无凭据）。
- 结构化 JSON 日志（bootstrap 路径 `create_app` 幂等安装，新
  `app/core/logging.py`）：单行 JSON 固定字段 ts/level/logger/message；
  请求关联 request_id（record 属性优先、request-id 中间件写入的
  ContextVar 兜底）；extra_fields 敏感键（authorization/cookie/token/
  secret/password/api_key/credential）脱敏为 `***`；**异常不落原始
  形态**（复审追加）：exc_info 只结构化为异常类型 + 净化栈位置（函数名/
  文件 basename/行号，栈帧上限 64），原始异常消息、完整 traceback 文本、
  源码行与完整路径一律不进序列化输出；不记录请求头/请求体/响应体；
  `LOG_LEVEL`（env，新 Settings 字段）未配置 = 不改变既有 logger 级别
  语义（零漂移），非法值拒绝启动；uvicorn 自身 logger 不在本切片范围。
- 全局异常处理（新 `app/api/error_handlers.py`，create_app 注册）：
  DomainError 族 HTTP 映射 NotFoundError→404、ConflictError→409、其余
  DomainError→400（响应体与 HTTPException 同形 `{"detail":...}`，此前
  这类异常以 500 逃逸）；未捕获异常 500 固定脱敏 detail，服务端结构化
  日志只落异常类型与净化栈位置（原始异常消息/traceback 不落日志），带
  request_id 关联，并回填 X-Request-ID（该响应由最外层
  ServerErrorMiddleware 生成、不经内层中间件）；HTTPException 与
  RequestValidationError（422）不重新注册——既有契约不变；处理后异常
  继续上抛（uvicorn/测试客户端仍可见）。
- 新契约测试 `services/api/tests/test_api_observability.py`（21 项）：
  /readyz 成功/未就绪/同步检查/检查异常脱敏/reason 不安全形态固定回退
  与净化面边界/不透明长串拒绝（自造无效哨兵端到端）/空注册表
  fail-closed/与 /health 语义分离/认证豁免；JSON 日志固定字段/
  request-id 关联（record+ContextVar）/敏感键脱敏/exc_info 结构化脱敏/
  安装幂等与级别保留/LOG_LEVEL 归一校验；DomainError 三态映射/未捕获
  异常 500 契约与日志关联（哨兵值不进响应与序列化日志）/既有 404 与
  422 契约不变。
- **边界**：仅为代码+仓库内测试口径，不等于、不可引用为
  `production_ready` / `release_ready` / `public_ready`；未做任何生产/
  部署级验证，未启停任何容器/服务，未触碰 DB/Redis/voice/LiveKit/
  凭据（测试中凭据形态字符串均为自造无效哨兵，仅用于断言脱敏/不泄出）；
  uvicorn logger 格式、部署级依赖检查（DB/Redis/voice/LiveKit
  连通性）为后续切片空间。验证：聚焦契约套件 21 passed、聚焦回归
  38 passed、全套 services/api 测试与 ruff 结果见
  `docs/evidence/m14-246-api-observability/README.md`（含分支级卫生
  扫描精确口径：真实/可生效凭据形态 0 命中；2 处良性 ContextVar
  句柄 + 3 处自造无效哨兵键值命中，均如实分类）；
  `git diff --check` 干净。单本地 commit（supervisor 复审修正后
  amend 原提交，仍恰一个 commit），不 push、不开 PR、不合并。

## M14-245 — 能力路线图真相对账（capability roadmap truth reconciliation；docs-only）

- 动因：Codex 评审发现 `docs/ROADMAP.md` 顶层 M3/M4/M5 勾选状态与
  当前实现明显脱节。对 `11_IMPLEMENTATION_BACKLOG` M0–M7 全部 63 项
  任务逐项审计（六路只读取证+关键推翻性结论亲验复核，以代码/测试/
  alembic/evidence 为准，不以 checkbox 或 ✅ 声明为准）。
- 矩阵总判定：**implemented 59 / partial 4（M0-01 monorepo 编排、
  M0-03 API 可观测性、M1-04 多 parser、M4-09 客户端时延埋件）/
  not-implemented 0 / externally-blocked 0（任务粒度；外部阻塞集中在
  生产验收层）**。发现并修正两处文档互相矛盾：ROADMAP 顶层大量
  已实现项未勾（远程仓库/CI/PostgreSQL repository/M1 四项/M2 两项/
  M3 四项/M4 四项/M5 三项），PROJECT_STATUS 旧里程碑行
  「M1 ✅ 8/8、M2 ✅ 11/11、M3 ✅ 7/7」为过度声明（M1-04 实为
  partial）。
- 新增证据 `docs/evidence/m14-245-capability-roadmap-truth/README.md`：
  63 项矩阵（判定+证据路径+测试计数+边界）、ROADMAP 顶层 21 行对账、
  产品能力三层口径（代码+测试/本地真实栈/生产公网真机）、12 项代码侧
  剩余缺口（MinerU/Marker/olmOCR parser、coding grader、Web 语音 UI
  与服务端链未合并、M4-09 Web 埋件、受控抓取管线、readiness/结构化
  日志、packages/schemas、rubric 异构双审、真实音频评测集、provider
  广度、后台超时 worker、exam 域 REPORT_READY 写路径）、6 项外部验收
  缺口（AGC 签名/真机、公网真机冒烟、provider-smoke 聚合三输入环境、
  release-approval human-only 门、公网分发、生产复验窗口）、7 个
  可执行代码切片候选。
- ROADMAP 顶层修订：改勾 13 行（远程仓库、CI、PostgreSQL repository、
  M1 Source Registry/License SM/hash 去重/Evidence、M2 PostgreSQL FSM
  持久化+数学/主观题 grader、M3 四项、M4 四项、M5 多源搜索/去重排序/
  导入审核）；2 行保持未勾并如实注明（M1 adapter 部分——MinerU/
  Marker/olmOCR 未实现；M5 受控抓取部分——预检门在、抓取管线未落地；
  M2 Redis timeout worker 未实现——由懒翻转+提交结算替代且 M2-04
  验收已满足）。已在勾选项行内保留关键边界。
- **边界不变**：一切 implemented/partial 判定仅为代码+仓库内测试口径，
  不等于、不可引用为 `production_ready` / `release_ready` /
  `public_ready`；provider-smoke 门仍 blocked（M14-209 聚合仍为最近
  完整聚合），M14-124 时点 release_ready=true 为历史时点证据不延续。
- docs-only：零 Python/TS/ArkTS/配置/CI 变更；未运行真实 provider、
  未启停 Docker/WSL/Ollama/ASR/TTS、未触碰 DB/MinIO/设备/模拟器/
  生产服务/凭据；gitignored artifacts 不删除不入库。验证：
  `git diff --check` 干净；新增 tracked 行卫生扫描 secret/token/
  password/key 赋值形态 0 命中、U+FFFD 0、绝对本地路径 0、Windows
  用户名 0；docs-only 无代码测试,如实说明不运行测试套件。证据：
  `docs/evidence/m14-245-capability-roadmap-truth/README.md`。单本地
  commit，不 push、不开 PR、不合并。

## M14-244 — Current main provider-smoke 新鲜刷新（preflight blocked；search 真实 pass；llm/local-voice/aggregate 诚实未执行）

- 在 current main `6756ba9b`（PR #330 merge）重跑 provider-smoke 刷新：
  全新 preflight（exit 1，overall blocked）——voice
  `not_ready/endpoint_absent`、search `ready`（200/9 结果，上游
  brave/duckduckgo/google cse unresponsive）、llm
  `not_ready/transport_error`（11434 `/api/ps` 传输层失败）。
- 按预检选择性执行：`provider-smoke-export search` 真实执行
  **pass**（exit 0，11037ms，5 条合法 http 结果，单次未重试）——
  **M14-207 以来 search 冒烟首次真实 pass**（M14-223 探针界 10s→30s
  对齐 + 上游部分恢复）；llm 与 local-voice 因预检 not_ready **未执行**
  （任务边界禁止启动 Ollama/ASR/TTS/WSL）；aggregate 因缺两份单步
  证据**未执行**（契约要求恰好三份输入），诚实落 failure-closeout。
- provider-smoke 门**仍 blocked**：本轮无新 `provider-smoke.json`，
  M14-209 聚合（voice pass / search fail / llm fail）仍是最近完整
  聚合与权威结论；`production_ready=false`/`release_ready=false`/
  `public_ready=false` 不变。
- 零代码/脚本/配置变更（docs-only）；未复用旧 JSON、未重试、未调
  预算/超时；真实 provider 请求只经仓库 provider-smoke 工具（search
  恰一次）。验证：聚焦 provider-smoke 契约套件 **202 passed**
  （M14-223 基线精确吻合）；ruff 无变更 .py 文件（0 个）；`git diff
  --check` 干净；新增行卫生扫描 credential 形态 1 命中（命令矩阵
  `LLM_API_KEY` 变量名接文档占位符，非真实值）、U+FFFD 0、绝对本地
  路径 0。证据：
  `docs/evidence/m14-244-current-provider-smoke/README.md`。单本地
  commit，不 push、不开 PR、不合并。

## M14-243 — CI runner/action 稳定性钉定（ubuntu-24.04 + wrapper-validation v6）

- 防平台漂移：GitHub 已公告 ubuntu-latest 于 2026-10-19 起向 Ubuntu
  26.04 迁移（actions/runner-images #14748 与 GitHub Blog 2026-09-17）。
  ci.yml 五个 job（web/api/docker/android/release-tools）与
  release-candidate.yml 单 job 的 `runs-on` 全部由 ubuntu-latest 钉定
  为 ubuntu-24.04，共 6 处。
- gradle/actions/wrapper-validation 由 @v4 升钉 v6（v4 为旧 node20
  runtime 主版本）。
- 契约测试 test_workflow_actions_runtime.py 同步扩展：新增
  test_all_jobs_pin_ubuntu_24_04（参数化两 workflow，断言 job 集合与
  全部 runs-on 恒为 ubuntu-24.04），WRAPPER_VALIDATION_MAJOR 升 6。
  全文件 **17 passed**（聚焦 3 passed）；ruff、compileall、
  `git diff --check` 通过；`rg "runs-on: ubuntu-latest"` 与
  `rg "wrapper-validation@v4"` 于 .github/workflows 均零命中；敏感值
  扫描 0 命中。证据：
  `docs/evidence/m14-243-ci-runner-pin/README.md`。本切片只动 workflow
  YAML、契约测试与 docs，不碰应用/运行时代码与生产面，不 push、
  不开 PR、不合并。

## M14-242 — Current main release evidence（M14-241 后代码绑定门刷新；docs-only；非生产就绪声明）

- 刷新代码绑定发布证据：M14-219 证据绑定 `df3d9969`，M14-241 合并后
  current main 为 `82a8d02a6fe0c45785c9464fdf394cdcb05061d0`，且发布
  工具与测试发生真实变更，因此 ci-main 与 release-check 必须 rebind。
- ci-main：main push run **37380086771**（run_number 796）5/5 jobs
  success；PR #328 head run **37379245926**（run_number 795）同样
  5/5 success；raw GitHub API 身份链 26/26 断言通过后派生 canonical。
- release-check：从零 Python 3.12 + Node 隔离环境真实重跑，exit 0 /
  all_green=true / **10/10 pass**；API 测试 **5812 passed / 42 skipped /
  1 warning**，migration、backup、本地语音、license 与 e2e 全部通过。
  canonical 与工具产物逐字节一致。
- 只读复用边界保持诚实：provider-smoke 仍为 M14-209 真实失败聚合
  （voice pass / search fail / llm fail）；long-soak 为历史 pass 窗口；
  六个 production-state 源仅按 bytes+SHA-256 原样 staging。复用校验
  **61/61 passed**。
- evidence-cockpit：current-head 与 release-check declared head 均为
  `82a8d02...`，10 个 staged 文件逐字节一致；结论
  `cockpit_ready=false`、blockers=`provider-smoke:blocked`、
  readiness pass=8 / blocked=1 / missing=2。`release_ready=false` 与
  `production_ready=false` 不变，不授权部署或公网分发。
- 验证与卫生：cockpit 14/14、最终契约 34/34、`SHA256SUMS` 57 文件
  全量 rehash bad=0 / coverage_delta=0；credential_hits=0、
  replacement_char_files=0。证据：
  `docs/evidence/m14-242-current-main-release-evidence/README.md`。

## M14-241 — Public device smoke HTTP 错误分类修复（最小闭环）

- 根因修复：`urllib.error.HTTPError` 是 `OSError` 子类，
  `public_device_smoke.py::_read_bounded` 的传输异常分类会抢先把真实
  404/503 误归为 blocked 的 `{stage}_network_unavailable`。现在请求返回
  与响应读取两个路径都优先捕获 `HTTPError`，映射既有稳定码
  `{stage}_http_error`；普通 `OSError`/URI 错误/`ValueError` 仍保持
  blocked 的 `{stage}_network_unavailable`。
- 新增两个纯离线注入测试分别锁定 `HTTPError -> http_error` 与
  `OSError -> network_unavailable`；零网络、零设备、零生产触碰。聚焦
  注入测试 **3 passed / 36 deselected**；目标测试文件全量 **39 passed**；
  ruff、compileall、`git diff --check` 均通过。证据：
  `docs/evidence/m14-241-public-device-http-error-classification/README.md`。
  本切片不 push、不开 PR、不合并，也不声明公网移动发布就绪。

## M14-240 — 当前公网移动证据缺口报告（M14-238 planner × 真实清单；docs-only；非就绪声明）

- 证据/缺口切片（worktree
  `ai-learning-os-worktrees/m14-240-public-mobile-evidence-gap`，分支
  `ops/m14-240-public-mobile-evidence-gap`，基于 current main
  `2005412c1be2085422196e3ad4f00ac6e33dd49c`（PR #326 merge，即
  M14-239），单本地 commit，不 push、不开 PR、不合并）：把已合并的
  M14-238 计划器（`tools/android_release/public_mobile_evidence_plan.py`）
  跑在**真实当前证据清单**上，对 M14-237 公网移动发布聚合门六个证据
  角色出**文件面**缺口报告。这不是 readiness 切片：`complete=false`
  与 blockers 是预期且如实的输出。
- 真实清单（gitignored
  `.verify/m14-240-public-mobile-evidence-gap/`）：源文件在场时逐字节
  拷贝（13 个文件源↔拷贝字节同一、SHA-256 双侧独立重算一致），
  manifest 只用相对 POSIX 路径。角色：restore_preflight **present**
  （M14-236 快照，3142 B，verdict=blocked）；edge_preflight
  **present**（2026-10-04 partial，3211 B，exit 1——**仓库级出处
  锚点缺失，歧义如实报告而非发明**）；device_smoke **present**
  （M14-229 run 2 report.json + 8 个同目录证据文件整目录拷贝，
  3979 B，status=blocked）；release_evidence **present**（M14-219
  release-check 导出，2489 B，all_green=true 本机隔离环境）；
  cloudflare_preflight **null**（可选，工具从未真实 execute）；
  attestation **MISSING**（人工签认从未产生；无占位内容，缺席保持
  缺席）。
- 计划器真实运行：**exit 1（BLOCKERS）**，`complete=false`，blockers
  恰 `['missing-file:attestation']`；五在场角色 bytes/SHA-256 与独立
  重算一致；出口语义复跑等价（同 blocker 集，角色事实与 replay 命令
  逐字段一致，仅 generated_at 随真实时钟不同）。报告与控制台转录
  均留 `.verify/`（不入 git）。
- 边界：**计划器只做文件面盘点，绝不解析子报告语义；权威语义门仍
  是 M14-237**——README 如实列出各在场角色的语义事实（restore
  blocked、edge exit 1 + mobile_attestation pending、smoke blocked
  且早于 generated_at 字段增补、attestation 缺席），M14-237 回放时
  均会 blocker；本切片不运行 M14-237 门，不授权任何生产/设备/发布
  动作。
- 下一步闭合形式四组：(a) 外部 Docker 数据面恢复（他处所有）→ 新
  只读 preflight 至 healthy；(b) 仅健康生产后可再生的证据；(c) 真机/
  公网/语音/TURN/APK 人工 attestation（不得代拟）；(d) 可选
  Cloudflare 真实 execute（凭据永不经 agent）。
- 验证（docs-only）：拷贝字节同一 + 独立哈希核验（exit 0）；生成
  JSON 37 项断言全过（含复跑等价与脱敏扫描，exit 0）；`git diff
  --check` 干净；变更行 secret/本地绝对路径/Windows 用户名/U+FFFD
  扫描零命中；仓库无既有 docs/markdown 校验命令，如实注明未运行；
  docs-only 不跑 pytest。变更面恰 4 个 Markdown 文件（新证据 README
  + 三台账）。

## M14-239 — Harmony 公开发布缺口证据回填（docs-only；非生产就绪声明）

- 纯文档证据回填（worktree
  `ai-learning-os-worktrees/m14-239-harmony-public-gap-evidence`，分支
  `harmony/m14-239-harmony-public-gap-evidence`，基于 current main
  `a0b5c6803105224f521c4c2d2929b0839c1cfe74`（PR #325 merge，即
  M14-238），单本地 commit，不 push、不开 PR、不合并）：把 2026-10-05
  M14-238H Harmony 公开发布缺口审计（基础提交 `d41c9bf`）的权威
  HMHarness 审计事实落入
  `docs/evidence/m14-239-harmony-public-gap-audit/README.md`。这不是
  生产就绪声明：`production_ready=false`（reason
  `gap_report_is_not_release_readiness`）不变。
- 缺口分级原样保持、不得弱化：**P0** AGC 证书/profile/密钥库缺失、
  无已签名 HAP、`signing_configs_count=0`（三材料环境变量全部
  `not_set`，`unsigned_boundary=true`，`signed_hap_generated=false`、
  `signing_performed=false`、`agc_access=false`）；**P1** Harmony HAP
  公共分发 / AGC 通道未验证（上传未尝试、release manifest 未下载、
  公共通道要求已签名 release HAP）；**P2** 真实设备与公共分发证据
  缺失（审计只读：无设备冒烟、无签名验证、无发布证据采集）。先前
  审计观察到模拟器 `127.0.0.1:15566` 在线仅作上下文，本轮未安装、
  未验证任何应用；M14-237 门禁面向 Android APK，不能替代 Harmony
  HAP 发布链路。
- 五份源工件（REPORT.md / summary.json / preflight_default.json /
  preflight_req.json / agc_gap.json）只读锚定 bytes+SHA-256，未拷贝
  入仓库；文档零本地绝对路径、零 Windows 用户名、零凭据（环境变量
  仅公开契约名，值本就全部缺席）；本切片不授权任何签名/上传/分发/
  发布动作。
- 验证（docs-only）：源工件哈希独立重算逐项核对；审计事实对照源
  JSON/REPORT 核验；`git diff --check` 干净；变更行 secret/绝对路径/
  用户名/U+FFFD 扫描零命中；仓库无既有 docs/markdown 校验命令
  （根 package.json scripts 仅 apps/web dev/build/lint/typecheck 与
  pytest，无 markdownlint 配置或依赖），该项如实注明未运行；
  docs-only 不跑 pytest。变更面恰 4 个 Markdown 文件（新证据 README +
  PROJECT_STATUS / ROADMAP / CHANGELOG 三台账）。

## M14-238 — 公网移动证据编排计划器（plan-only 缺口报告 + 精确 M14-237 回放命令；零代码改动面之外的新工具切片）

- 交付 `python tools/android_release/public_mobile_evidence_plan.py
  --manifest <manifest.json> --output <dir>`：读一份显式 manifest v1
  （角色路径一律相对清单目录），对 M14-237 公网移动发布聚合门所需六个
  证据角色（restore_preflight / edge_preflight / device_smoke / 可选
  cloudflare_preflight / release_evidence / attestation，另可选
  freshness_hours）做**文件面**盘点——present / basename / bytes /
  SHA-256——并产出脱敏 JSON+Markdown 缺口报告与一条可直接复制的精确
  引用（shlex.quote）M14-237 回放命令（freshness 取 manifest 值或 24，
  cloudflare 仅在提供时出现，`--output` 诚实占位）。
- 只读计划层边界（测试锁定）：**绝不解析子报告语义**——角色文件只按
  字节读做哈希锚定，非 JSON/二进制垃圾内容照样锚定且零 blocker；零
  子进程/网络/真机/容器/环境变量/凭据访问（ast 源码守卫 + 全文件敏感
  词扫描）；报告脱敏——只含 basename/bytes/SHA-256/角色名/固定词汇
  code，绝无绝对本地路径（sanitize 断言）；唯一写入为显式报告目录
  （同目录 tmp+fsync+os.replace 原子写 + 写后重读校验，拒绝零残留）。
- 校验分层：exit 2 invalid（manifest 契约违规——schema 不符/未知键/
  顶层重复键（object_pairs_hook）/缺或 null 必需角色/绝对、遍历、反斜
  杠、冒号、控制字符、>200 字符路径/两角色同目标/freshness_hours 非
  int（bool 拒绝）或越 [1,720]/输出写出或重读校验失败——零报告写入）；
  exit 1 blockers（文件面缺口——missing/symlink/reparse/directory/
  empty/unreadable per role；可选 cloudflare 缺席或 null 与 M14-237 一
  致**不算** blocker）；exit 0 complete。generated_at 来自注入时钟
  （CLI 真实 UTC，测试固定 2026-10-05T12:00:00Z）；文件面全经共享
  Store 协议注入。
- 验证：聚焦 `test_public_mobile_evidence_plan.py` **56 passed**；
  `tests/android_release` **354 passed / 4 skipped** 零回归；ruff 通过；
  compileall 通过；`git diff --check` 通过；新增行 secret/本地绝对路
  径/U+FFFD 扫描干净。真实 CLI 演示（合成数据，gitignored
  `.verify/m14-238-demo/`）：complete → exit 0；移除 attestation 后 →
  `missing-file:attestation`、exit 1，报告含完整 replay 命令。证据：
  `docs/evidence/m14-238-public-mobile-evidence-orchestrator/README.md`
  （6 工件 bytes+SHA256）。1 个本地 commit，不 push、不 PR、不合并。

## M14-237 — Public mobile release gate（公网移动发布聚合门：只读、fail-closed、聚合专用——把既有机器导出证据 + 受约束人工 attestation 合成为 public_mobile_ready 专门结论，替代人工拼装；含 supervisor Round-1 review 两项阻断缺陷修正：评估时刻时间锚 + release-evidence 权威白名单）

- 新增 `tools/android_release/public_mobile_release_gate.py`（单文件、
  纯标准库、Store 注入 I/O、原子写 + 写后字节级重读校验、零网络/零
  设备/零 Docker/零子进程/零 env）：显式消费六类输入——
  production restore preflight 报告（`verdict=healthy` 才通过）、
  public edge preflight 报告（`exit_code=0 ∧ summary.failed=0 ∧
  mobile_attestation=attested` 三者一致）、Android public device smoke
  报告（`status=passed` 且其自带 `evidence.files` 清单与同目录实际文件
  逐字节 SHA-256 复核）、cloudflare ingress preflight 已脱敏报告
  （可选；`status=pass` 且 zone 与 edge 端点 host 归属域一致；**本门
  绝不读凭据**）、release evidence（**仓库既有权威导出器精确白名单**，
  Round-1 缺陷修正：① `provider-smoke-aggregate`
  （`services/api/app/ops/provider_smoke_evidence.py`）：tool
  `provider-smoke-evidence` + schema_version `provider-smoke-evidence-v1`
  + gate `provider-smoke`，voice/search/llm 三槽位全部 executed=true 且
  result=pass；② `release-check`（`services/api/app/ops/release_check.py`）：
  tool/gate `release-check` + all_green=true——任意其他 tool 字符串一律
  拒绝，不发明未来导出器）、受约束人工 attestation（五项必需
  覆盖：4G/5G 实网、跨源 cookie、真实语音、TURN relay、APK 下载安装；
  结论=pass、有效期覆盖评估时刻、`evidence_files` 至少与本门实际消费
  的输入 (basename, SHA-256) 全等锚定——拒绝自声明）。时间语义
  （Round-1 缺陷修正）：评估时刻 `evaluation_time` 可注入（CLI 为真实
  当前 UTC、契约测试注入固定 UTC）；报告顶层 `generated_at` = 真实
  评估时间，`reference.evidence_frontier` = 机器报告 `generated_at`
  最大值，两者语义分离；三重新鲜度全部以评估时刻为锚——每份机器输入
  距 frontier ≤ freshness、机器时间戳 > 评估时刻+300s 即
  `future-timestamp` 拒绝、`评估时刻−frontier > freshness` 即
  `stale-frontier`（整批陈旧互相背书不放行）、attestation observed_at
  ≤ 评估时刻+300s 且距评估时刻 ≤ freshness、valid_until ≥ 评估时刻；
  malformed/缺失时间戳的机器输入自带 blocker，不参与前沿也不可能
  放行。缺失/损坏/schema 错/tool 错/哈希错/矛盾/过期/partial/blocked/
  白名单外 一律 **blocked**（exit 1，报告照写，blockers 与下一步
  只读命令逐条列出，命令参数取自既有报告；release-evidence 重建命令
  指向真实导出器 `python -m app.ops.cli provider-smoke-aggregate ...`
  / `release-check`）；symlink/reparse/目录/零时间锚/naive 评估时刻/
  写出失败 → **拒绝**（exit 2，零写入或清理半成品）。输出固定携带
  `release_authorization.human_release_approval="not-asserted"` 与
  `production_readiness="not-asserted"`——即使 ready 也不伪造人工
  发布批准或整体生产就绪。
- `tools/android_release/public_device_smoke.py` 最小增量：报告顶层
  新增 `generated_at`（ISO UTC）时间锚（+2 行；零探测/判定语义变化；
  旧证据不改写）。
- 新增 39 项契约测试
  `tests/android_release/test_public_mobile_release_gate.py`（全合成
  fixture、评估时刻注入固定 UTC；覆盖全 pass（generated_at/前沿语义
  分离）/缺输入/schema·tool 错/哈希错/机器未来时间戳/stale-frontier/
  malformed 时间戳不可绕过/naive 评估拒绝/attestation 未来·陈旧·过期/
  状态 blocked·pending·槽位 fail·all_green 非 true/release-evidence
  白名单（任意 tool 拒绝、schema·gate 错位、槽位未执行、release-check
  接受与拒绝、next-action 指向真实导出器）/跨报告矛盾/路径·symlink
  拒绝/输出 fail-closed/下一步命令/无副作用静态断言）。验证（修正轮
  全部重跑）：聚焦 39 passed；android_release 全包 298 passed+4
  skipped；ops 全包 229 passed；全 tests 树 1621 passed+6 skipped；
  ruff 全过；compileall 过；`git diff --check` 干净。证据与验证记录
  见 `docs/evidence/m14-237-public-mobile-release-gate/README.md`。

## M14-236 — 当前生产 preflight 证据（docs-only：PR #322 合并后 canonical checkout 上 supervisor 只读 preflight 快照——merged_at 后约 12m29s——verdict=blocked；仅证明 generated_at 时点状态，不授权恢复、不证明 production readiness）

- 纯文档取证切片（worktree
  `ai-learning-os-worktrees/m14-236-current-production-preflight-evidence`，
  分支 `ops/m14-236-current-production-preflight-evidence`，基于当前
  main `7ab13940bede10a3971ee07a3ca2b878d5b5249c`（PR #322 merge
  commit，parents `eac1e09` + `72c424d`），单本地 commit，不 push）：
  记录 supervisor 以 `tools/ops/production_restore_preflight.py`
  **只读模式**（`apply=False`）在 canonical checkout 新跑的机器快照，
  时点锚定（UTC）：PR #322 merged_at 2026-10-05T04:03:20Z → 快照
  `generated_at` 2026-10-05T04:15:49Z（晚约 12m29s）——**合并后当前
  机器状态证据，且仅截至 generated_at 时点；此后任何时点状态须以
  新一轮只读 preflight 重新确立，不得从本快照推断**。快照内容：
  schema `aios-production-restore-preflight/2`、Docker 29.8.1 可用、
  compose `config_ok=true` 零服务漂移、容器分类 **stack-absent**
  （必需在场 0/6、`optional_services` 空）、api `127.0.0.1:8000` /
  web `127.0.0.1:3011` 均 closed、本地镜像缺
  `aios/minio:RELEASE.2025-10-15T17-29-55Z` /
  `aios/api:m14-211-production` / `aios/web:m14-193-production`、
  持久卷缺 postgres-data 与 minio-data、缓存卷缺 searxng-cache、
  verdict **blocked**（blockers：local-image-missing、
  persistent-volume-missing:postgres-data / minio-data）。与 M14-235
  合并前快照逐字段一致（log 逐字节相同、JSON 仅 `generated_at`
  一字段不同）——blocked Docker 数据面状态跨 PR #321/#322 两次合并
  持续存在（仅就该时间区间的观察而言）；M14-235 仍是独立合并前
  快照，不改写、不弱化、不取代。
- 源工件只读锚定（canonical checkout gitignored
  `.verify/m14-236-current-machine-preflight/`，仅读取 + 切片时独立
  重算哈希/字节数，未重跑 preflight）：`machine-preflight.json`
  SHA-256 `4f3f4be1c39750c1e44b31c0d525e04638e7d94da9b5c9bf368c516eccd15113`
  （3142 字节）；`machine-preflight.log`
  `96b5dec1d08704020be0d70ff4f898ba73aa936f5fae8f8eab2aa555ce1e9b85`
  （1607 字节）。本切片零 Docker 突变（未 pull/build、未 compose up、
  未做任何卷操作）、零生产动作、零 frpc/WSL/公网边缘触碰、零代码/
  测试/workflow/infra/Docker 文件/`.gitignore`/旧任务 tracked
  evidence 改动；变更面恰四个 Markdown 文件（新证据 README +
  PROJECT_STATUS / ROADMAP / CHANGELOG 三台账）。
- 下一步指引：**本证据不授权恢复、不构成恢复进展、不证明
  production readiness**——生产恢复持续 blocked，直至外部 Docker
  数据面恢复完成（经校验备份恢复持久卷或显式全新安装决策留证；
  获准窗口重建 pin 自建镜像——工具与恢复路径绝不 pull/build）
  **且**新一轮只读 preflight 判 healthy；此前不得 compose up、不得
  生产恢复、不得做任何验收宣称；`production_ready=false` 不变。验证
  （docs-only）：源工件 SHA-256/字节独立重算并逐项核对 JSON/log
  事实；时间线锚点对照本地 git（`7ab1394` parents 与 committer 时刻）
  与权威 merged_at；`git diff --check` 干净；新增行敏感值/本机绝对
  路径/U+FFFD 扫描零命中，不跑 pytest。

## M14-235 — 生产状态漂移证据（docs-only：M14-234 feature worktree 上 supervisor 只读 preflight 漂移快照——feature commit 后、PR 合并前——verdict=blocked；非代码回归，亦非合并后机器状态证明）

- 纯文档取证切片（worktree `ai-learning-os-worktrees/m14-235-production-state-drift`，
  分支 `ops/m14-235-production-state-drift`，基于 PR #321 merge
  `eac1e09`（parents `2ad62a4` + `f5eea42`），单本地 commit，不 push）：
  记录 supervisor 在 M14-234 feature worktree 上以
  `tools/ops/production_restore_preflight.py` **只读模式**
  （`apply=False`）复跑的机器漂移快照，时点锚定（UTC）：feature
  commit `f5eea42`（committer 2026-10-04T12:19:18Z）→ 快照
  `generated_at` 2026-10-04T17:17:45Z（晚约 4h58m）→ PR #321
  merged_at 2026-10-05T03:29:01Z（权威 GitHub 合并时刻，再晚约
  10h11m）——**快照属合并前 PR 评审窗口观察，不证明合并后（当前）
  机器状态**。快照内容：schema `aios-production-restore-preflight/2`、
  Docker 29.8.1 可用、compose `config_ok=true` 零服务漂移、容器分类
  **stack-absent**（必需在场 0/6、`optional_services` 空）、api
  `127.0.0.1:8000` / web `127.0.0.1:3011` 均 closed、本地镜像缺
  `aios/minio:RELEASE.2025-10-15T17-29-55Z` /
  `aios/api:m14-211-production` / `aios/web:m14-193-production`、持久卷
  缺 postgres-data 与 minio-data、缓存卷缺 searxng-cache、verdict
  **blocked**（blockers：local-image-missing、
  persistent-volume-missing:postgres-data / minio-data）。定性：**外部
  Docker 数据面状态漂移，非任何已合并切片的代码回归**；历史 M14-234
  健康 evidence 随 `f5eea42` 入库、在其观察时点原样有效（快照晚于其
  入库时点，两次观察各自在其时点为真），不改写、不弱化。
- 源工件只读锚定（M14-234 feature worktree gitignored
  `.verify/m14-234-supervisor/`，仅读取 + 切片时独立重算哈希/字节数，
  未重跑 preflight）：`machine-preflight.json` SHA-256
  `5d59a343683a2bb24b95441746aa41881ccc35ca5333eca9868358bf14a6e91e`
  （3142 字节）；`machine-preflight.log`
  `96b5dec1d08704020be0d70ff4f898ba73aa936f5fae8f8eab2aa555ce1e9b85`
  （1607 字节）。本切片零 Docker 突变（未 pull/build、未 compose up、
  未做任何卷操作）、零生产动作、零代码/测试/workflow/infra/Docker
  文件/`.gitignore`/旧任务 tracked evidence 改动；变更面恰四个
  Markdown 文件（新证据 README + PROJECT_STATUS / ROADMAP /
  CHANGELOG 三台账）。
- 下一步指引：**生产恢复持续 blocked**——合并后机器状态未由本快照
  确立，须以新一轮只读 preflight 重新确立、不得从本快照推断；外部
  Docker 数据面恢复完成（经校验备份恢复持久卷或显式全新安装决策
  留证；获准窗口重建 pin 自建镜像——工具与恢复路径绝不 pull/build）
  **且**新一轮只读 preflight 判 healthy 之前，不得 compose up、不得
  生产恢复、不得做任何验收宣称；`production_ready=false` 不变。验证
  （docs-only）：源工件 SHA-256/字节独立重算并逐项核对 JSON/log 事实；
  时间线锚点对照本地 git（`f5eea42` committer 时刻、`eac1e09`
  parents）与权威 merged_at；`git diff --check` 干净；新增行敏感值/
  本机绝对路径/U+FFFD 扫描零命中，不跑 pytest。

## M14-234 — 恢复 preflight 可选 search-profile 服务契约修复（searxng 不再把七容器全健康误判 stack-partial/restore-required；必需六服务口径 + 未知多余服务照旧 fail-closed；真实机器只读复跑 verdict=healthy）

- `tools/ops/production_restore_preflight.py` 窄契约修复（M14-231 工具，
  零新增探测面）：线上生产彩排项目现跑**七个**健康容器——必需
  `--profile local` 六服务 + 可选 `--profile search` 的 searxng（同
  compose project label）。M14-231 五分类把**每个** project label 容器都
  计入 `EXPECTED_SERVICES` 比对，导致全七健康被误判 `stack-partial` →
  verdict `restore-required`，阻塞诚实的生产验收。
- 修复后契约：五分类**只按必需六服务锚点**（`recovery.
  EXPECTED_STACK_SERVICES` 原样）判定——新增
  `OPTIONAL_PROFILE_SERVICES={"searxng"}`（与 infra/docker-compose.yml 的
  `profiles: ["search"]` 声明源码契约交叉锁定，绝不挂 local），可选
  服务在 `containers.optional_services` 单独上报、其任何形态（健康/
  停止/不健康/缺席）都不改变必需栈分类，未达健康仅提示
  `optional-service-not-healthy:<name>`（永不阻塞、永不翻 verdict）；
  集外**未知多余服务无豁免**，照旧 fail-closed 归 `stack-partial`；
  必需服务缺失/不健康照旧 fail-closed（partial/degraded 原样）；
  `optional` 为空时判定与 M14-231 逐分支等价（单测锁定）。报告
  `containers` 新增 `optional_services`/`unknown_services`，
  `SCHEMA` 升 `/1`→`/2`。只读面/阻塞集/`--apply` 守卫链/env/compose/
  镜像/卷/监听保护全部不变（源码契约测试照旧锁定零
  stop/rm/kill/down/restart/reset/pull/build、卷面唯一子命令 ls）。
- 真实机器只读复跑（worktree 内以**相对路径**引用 canonical
  `infra/env.production-recovery`，原文件不复制、值不回显；本切片**零
  Docker 突变**——运行前后 `docker ps -a` 七容器 uptime 连续 38→39 min
  无重启、三命名卷齐在，工具只发 version/volume ls/ps -a/image inspect
  与客户端 compose config 渲染 + 回环 TCP/HTTP GET）：**exit 0 /
  verdict=healthy / blockers=[]**，必需六服务 6/6 running-healthy、
  `optional_services={'searxng': 'running-healthy'}`、unknown=[]、
  api 8000 /health=200、web 3011 open、卷/镜像/env 全就绪、公网边缘恒
  uncertain；报告 JSON 断言零 secret 零绝对路径（证据
  `docs/evidence/m14-234-restore-preflight-optional-search/README.md`，
  原始输出 gitignored `.verify/m14-234/`）。
- 测试：聚焦 `services/api/tests/test_production_restore_preflight.py`
  **47 passed**（M14-231 40 + 本轮 7：七容器全健康=healthy 线上误判
  形态、可选停/不健康/health-starting 仍 healthy 且显式提示、未知多余
  照旧 partial、必需缺失/不健康不因 searxng 在场放宽、纯函数边界
  （仅 searxng=partial、六停+可选跑=stopped、空 optional 等价性）、
  searxng↔compose search profile 双向锁定）；ops/release 邻居
  **719 passed / 1 skipped**（canonical venv Python 3.11.15）；
  ruff/compileall/`git diff --check`/新增行（170 行）敏感值·本机绝对
  路径·U+FFFD 扫描全净。

## M14-232 — 逻辑恢复前置检查（只读判定缺失持久卷能否安全由 M14-193 逻辑备份分阶段重建；无 --execute、零 Docker 变更；真实机器实证 blocked 于持久卷已在场）

- 新增 `tools/ops/logical_restore_preflight.py`（M14-232）：M14-231 实证
  `<project>_postgres-data`/`<project>_minio-data` 两持久卷缺失后，本工具
  只读回答「能否安全地用 M14-193 已验证逻辑备份（aios-backup-v1）分阶段
  重建」。**本切片无 --execute 模式**：输出分阶段 runbook 但永不执行；
  Docker 面仅三个只读命令（version/volume ls/image inspect，引擎与卷探测
  经 importlib 复用 M14-231 probe 函数），绝不创建/删除卷、绝不 compose
  up/down、绝不 pull/build、绝不覆盖任何现有数据（源码契约测试锁定）。
- 备份校验 fail-closed（任何漂移即 `backup-invalid`）：位置必须位于本
  checkout **与 canonical 主 checkout**（根由 worktree `.git` gitdir 指针
  运行时推导，源码零硬编码绝对路径）的 gitignored `artifacts/temp` 之下，
  未批准位置 fail-fast 连内容都不遍历；备份根/树内任何条目
  symlink/junction（reparse point）一律拒绝；schema 精确 `aios-backup-v1`；
  manifest SHA256 精确等于锚点 `381C4987…0612EC`（与 M14-193 证据字面量
  交叉锁定）；精确 30 表集合/计数（声明与 database.json 双侧）；精确
  4 文件集合/计数（树内多出未声明与声明缺失均阻塞）；逐表声明=实际行数
  且总数 41；逐文件 SHA256 字节复算一致。env/compose 备份文件**只做字节
  哈希永不解码**——报告仅含表名/文件名/计数/尺寸/SHA256，零 secret。
- 只读 Docker 语义：引擎不可用**或任何查询失败**（含 image inspect 传输
  失败）→ `docker-state-unreadable`（不下任何卷/镜像结论）；任一持久卷
  已在场 → `existing-data-must-not-be-overwritten`（重建绝不能演成对现有
  数据的覆盖；searxng-cache 可重建，缺失仅提示）；必需镜像 = 精确
  `aios/minio:RELEASE.2025-10-15T17-29-55Z` 自建锚点（复用
  production_recovery.LOCAL_BUILD_IMAGE_REFS）+ `postgres:17-alpine`（与
  M14-231/compose 锚点交叉锁定）缺失 → `required-image-missing`（绝不
  pull/build）；API/Web 全栈就绪委托 M14-231。唯一放行形态 = 备份有效 +
  Docker 可读 + 两持久卷均缺失 + 镜像齐备 → `ready-to-reconstruct`
  （exit 0），其余 `blocked`（exit 1）。
- 分阶段 runbook（仅输出永不执行、零 secret/零绝对路径、11 阶段）：备份
  复核 → 获准窗口镜像构建/采纳 → 即时复核两数据卷仍缺失 → **显式创建且
  仅创建**两个命名数据卷 → 仅启动 postgres/minio → alembic 迁移 → 既有
  `app.ops.cli restore` 恢复 DB/对象（其 manifest 完整性校验先行）→
  行数/文件/锚点/对象哈希对账 → 既有恢复路径拉全栈（或 M14-231 守卫
  --apply）→ M14-231 preflight + 本地/公网/语音验收。日志/报告零本机
  绝对路径（盘符/UNC 一律抹除为 `<path>`，URL 不误伤）。
- 真实机器只读 preflight（本切片**未执行任何 Docker/生产动作**）：备份侧
  有效——30 表/41 行/4 文件、manifest 锚点匹配、四文件哈希全过、位置
  批准；Docker 侧引擎可读（29.8.1），但 **两个持久卷现已重新在场**
  （M14-231 取证后机器状态已变化）、必需镜像均在场——终态 **exit 1 /
  blocked / blockers=`[existing-data-must-not-be-overwritten]`**：对在场
  数据的正确结论是「不要重建覆盖」；任务书预期的「Docker 不可用 →
  blocked」仅在实时状态仍如此时成立，本轮如实记录新状态，**绝不为凑
  ready 而改动 Docker**。
- 新增 41 项离线契约测试
  （`services/api/tests/test_logical_restore_preflight.py`，合成备份
  fixture + FakeRunner 全离线，零网络/零 Docker/零真实备份读取）：放行
  形态、缓存卷提示、批准基边界、未批准 fail-fast、目录缺失、
  junction/symlink（根/嵌套目录/嵌套文件，Windows mklink /J 实测）、
  schema/锚点/表集（多/少/计数）/行数（逐表+仅总数）/文件集（多出/
  缺失/计数）/逐文件哈希/manifest 非法全矩阵阻塞、引擎/卷/镜像传输
  失败与查询失败 fail-closed 不下结论、单/双持久卷在场阻塞且动作含
  卷名、必需镜像缺失、阻塞确定性排序、runbook 阶段覆盖（恰两次
  volume create、up -d --no-build postgres minio、alembic、cli restore、
  对账、既有恢复路径、M14-231+公网/语音验收）、marker secret（env 文件
  + database 行值）全链路零泄漏、报告零绝对路径、抹除器单测（URL 不
  误伤）、原子写抹除、parser 默认值与推导默认目录落在批准基内、退出码
  0/1、源码契约（docker argv token ⊆ version/volume/image 且子命令恒
  ls/inspect 含 M14-231 委托面、无破坏性子命令 token 字面量、无直接
  subprocess、自身无 --execute/--apply/--confirm-phrase）、常量与
  M14-231/production_recovery/compose/M14-193 锚点字面量交叉锁定、
  30/41/4 期望事实钉死。验证：聚焦 **41 passed**（canonical venv
  Python 3.11.15，worktree 既定模式；3.12.13 亦通过）；ops/release
  邻居（restore_preflight/recovery/production_preflight/web_gateway/
  public_edge/searxng/ops_snapshot/monitor/rc_smoke/soak/minio×3）
  **1010 passed, 1 skipped**；compileall/ruff/`git diff --check`/
  新增行敏感值·本机路径·U+FFFD 扫描干净。证据：
  `docs/evidence/m14-232-logical-restore-preflight/README.md`（原始输出
  在 gitignored `.verify/m14-232/`）。

## M14-231 — 生产恢复前置检查与受控执行计划（只读 fail-closed 分类 + 守卫式 --apply 纯委托既有恢复路径；真实机器 preflight 定位 stack-absent + 自建镜像全缺 + 持久数据卷全缺【Codex 评审修正轮】）

- 新增 `tools/ops/production_restore_preflight.py`（M14-231）：本机生产
  彩排栈（compose 项目 `aios-m14-03-production-rehearsal`、`--profile
  local` 六服务）的**恢复前置检查**——env pin 形状（九键
  `PIN_KEYS`/模板占位/compose 开发默认 secret 回落值，只报键名绝不报
  值）、compose config 有效性 + 渲染服务集对六服务锚点漂移（stderr
  摘要经 env secret 防御性脱敏）、镜像预检（env tag 派生
  `aios/api`/`aios/web` + `aios/minio` 自建锚点缺失 =
  `local-image-missing` 阻塞；postgres/redis/livekit registry 锚点缺失
  仅提示）、当前容器状态五分类（`stack-absent`/`stack-stopped`/
  `stack-partial`/`stack-degraded`/`stack-healthy`，`docker ps -a` 按
  compose project label 过滤）、API/Web 本地监听交叉分类（运行中而端口
  不通 = `listener-missing:<svc>`——web 动作指向 M14-157
  `production_web_gateway.py` stale 映射形态；未运行而端口被占 =
  `port-conflict:<svc>`，人工排查、绝不杀进程）、**持久数据卷预检
  （Codex 评审修正轮）**：`docker volume ls` 只读普查（绝不从容器状态
  推断）+ `compose config --volumes` 声明核对，compose 声明卷按持久
  （postgres-data/minio-data）与可重建缓存（searxng-cache）分类，全名
  按仓库实证约定 `<project>_<key>`（与 M14-41
  `minio_volume_adoption.VOLUME_NAME`、M14-46 证据卷名交叉锁定）；
  **持久卷缺失即阻塞**（`persistent-volume-missing:<key>`——compose up
  会为缺失命名卷静默创建空卷，空库绝不构成生产恢复），动作明确要求
  「不要执行 compose up/生产恢复；先从经校验的备份恢复数据卷，或完成
  显式全新安装决策并留证」，且任何阻塞在场时恢复命令建议被抑制；
  缓存卷缺失仅提示；卷查询失败 fail-closed（`volume-query-failed`，
  不下任何卷结论）；声明卷未分类或持久卷未被 profile 渲染声明同样
  fail-closed（`volume-classification-unknown:<key>`）；searxng-cache
  不随 `--profile local` 声明是预期（search profile 卷），非漂移。
  verdict：`blocked`（exit 1）/`restore-required`（exit 0）/
  `healthy`（exit 0）。
- 公网边缘恒 `uncertain`（不阻塞、不探测）：本地恢复不验证也不该验证
  `https://…/aios` 公网链路（frps/VPS Nginx/frpc 在本地 Docker 面外），
  动作指向 §9 `public_edge_preflight.py` +
  `frpc_windows_controller.py status`；本工具**绝不重启 frpc**、不触碰
  frpc 计划任务/进程。零 secret：env 值只进内存，一切回显经 secret 值→
  标签脱敏（含 `run_preflight` 自带脱敏，不依赖调用方配置）；JSON 报告
  原子写、不含本机绝对路径、不含非 loopback 绑定 IP。
- 守卫式 `--apply`：仅当 verdict=`restore-required` **且**精确短语
  `--confirm-phrase "APPLY PRODUCTION RESTORE"` 才动作，纯委托既有文档化
  恢复路径 `tools/ops/production_recovery.py`（先 `--dry-run` 只读计划门、
  非零即中止，后 enforce——幂等 `up -d --no-build` + 健康等待 + 语音
  受控调和，该脚本自身 pin check/镜像预检/fail-closed 语义原样生效）；
  blocked/healthy 拒绝执行零动作；本工具自身绝不构造任何
  up/stop/rm/kill/down/restart/pull/build argv（源码契约测试锁定），
  绝不删除卷/容器、绝不 factory reset、绝不触碰无关项目。
- 真实机器只读 preflight（本切片**未执行任何生产动作**：未起停/创建/
  删除任何容器、未创建/删除任何卷、未碰 frpc/uniterm-mysql）：任务上下文
  怀疑「AIOS compose 栈停止」，实证更严重——`docker ps -a` 仅 uniterm-mysql
  （AIOS 容器完全不在场）、`docker compose ls` 无项目、**全部 AIOS 镜像
  缺失**（`aios/api`/`aios/web`/`aios/minio` 自建锚点与 postgres/redis/
  livekit registry 锚点均不在本机）、**全部 AIOS 命名卷缺失**（
  `aios-m14-03-production-rehearsal_postgres-data`/`_minio-data`/
  `_searxng-cache` 均不在 `docker volume ls`，本机仅剩无关匿名卷与
  `freellmapi_freellmapi-data`）、8000/3012 无监听；canonical 的
  `infra/env.production-recovery` 在场且九键齐全（worktree 中被
  gitignore）。preflight 终态结论（修正轮后）：env 九键 OK（值不回显）、
  `stack-absent (0/6)`、listeners closed、**blockers=
  `[local-image-missing, persistent-volume-missing:postgres-data,
  persistent-volume-missing:minio-data]`（exit 1）**——若只重建镜像就
  up 会**静默创建空生产数据卷**（Codex 评审指出的生产安全缺口，已由卷
  预检闭合）；恢复前置 = 先对数据卷做「经校验备份恢复」或「显式全新
  安装决策留证」，再获准窗口重建三个自建镜像；公网 404 属公网边缘面、
  恢复后另走 §9 验收。
- 新增 40 项离线契约测试（
  `services/api/tests/test_production_restore_preflight.py`，全
  FakeRunner/FakeProbe 注入真实 Runner/Probe 协议，零网络/零 Docker/零
  真实 env）：env 四形态、compose 无效（stderr 脱敏）+ 漂移、镜像
  自建/registry 分流、**持久/缓存卷分类（持久缺失阻塞且抑制恢复建议、
  缓存缺失仅提示、volume ls 与 compose --volumes 查询失败 fail-closed、
  声明未分类/持久未声明 fail-closed、local profile 不声明缓存卷为预期、
  `<project>_<key>` 命名约定与 M14-41/M14-46 锚定、卷面源码契约——唯一
  卷子命令 ls、绝不 rm/prune/create）**、容器五分类、port-conflict vs
  listener-missing 交叉、公网边缘恒 uncertain、secret marker 全链路
  （日志/stdout/JSON 报告）零泄漏、报告零绝对路径、--apply 守卫链
  （confirm-gate/blocked/healthy 拒绝零动作、dry-run 门中止、argv 转发、
  enforce 失败传播）、源码契约（无破坏性子命令字面量、恢复只经
  RECOVERY_SCRIPT 委托）与 `production_recovery.py`/
  `infra/docker-compose.yml`/`minio_volume_adoption.py`/M14-46 证据常量
  交叉锁定。验证：聚焦 **40 passed**（首轮 31 + 修正轮 9）；ops/release
  邻居（recovery/preflight/web_gateway/public_edge/searxng/ops_snapshot/
  monitor/rc_smoke/soak）**712 passed, 1 skipped**（canonical venv
  Python 3.11.15——worktree 既定 `..\..\.venv` 模式；3.12.13 聚焦亦通过）；
  compileall/ruff 干净。证据：
  `docs/evidence/m14-231-production-restore-preflight/README.md`
  （原始输出在 gitignored `.verify/m14-231/`）。

## M14-229 — Android 公网真机冒烟 focus 探针修复（EMUI 10 双层取证缺陷；launch 门真机实证通过；链最终 blocked 于公网 API 面缺失）

- 修复 `tools/android_release/public_device_smoke.py` 焦点探针的两层
  EMUI 10（HUAWEI MGA-AL00，Android 10）取证缺陷（应用实际聚焦仍被
  确定性误判 `launch / stable_process_window_timeout` 的假阴性根因）：
  （1）`dumpsys window windows` 输出**完全省略**
  `mCurrentFocus`/`mFocusedWindow` 行——`focused_window()` 改为
  windows 优先，仅当焦点行全缺（新增存在性正则 `FOCUS_LINE_RE`）时回
  退一次完整 `dumpsys window`；外来包或 `null` 焦点行在场时不回退、
  保持 fail-closed 判负；（2）完整 dump 的焦点行**带前导缩进**（真机
  实测 `mCurrentFocus` 两空格、`mFocusedWindow` 四空格）——两个正则
  `^\s*` 容忍缩进，包归属过滤 `FOCUSED_WINDOW_RE` 仍要求 `Window{…}`
  载荷，缩进 `mCurrentFocus=null` 永不算包拥有。
- fail-closed 契约不变：通过仍要求三个连续非空且相等的 PID 采样
  （`STABLE_SAMPLE_COUNT=3`）**加**包名拥有的焦点行；PID 稳定 + UI
  dump 存在 alone 永不构成 pass。探测/采样/稳定性逻辑与
  `wait_for_stable_process_window` 零改动，仅真实适配器取证方式扩级；
  离线协议测试注入面（`AdbSmokeDevice` 协议）不变。
- 真机验证两轮（serial `EYFBB22923201473`，manifest
  `https://ndtool.cn/aios/download-manifest.json`，输出 gitignored
  `.verify/m14-229-android-public-device-focus-fallback{,-r2}/`）：
  run 1（17:52，第一层修复后）过设备预检 → manifest/APK（SHA256
  `1e2ebb33…`/`1246c3ef…`）→ `verify_artifact` → replace-install
  （M14-226 的 stale debug 包已被外部清除）→ launch 超时；只读诊断
  实证 PID `11590` 稳定、UI 层级全屏、logcat 零 FATAL、焦点行就在本
  包——失败纯为缩进锚定，据此做第二层修复（TDD 先红后绿）。run 2
  （18:04）**launch 稳定门在 EMUI 回退路径真机通过**：3 采样
  `package_window=[true,true,true]`、PID `13306` 稳定、UI/screenshot/
  logcat 齐备无阻塞；链随后 fail-closed **blocked / exit 2 /
  `health_network_unavailable`**——只读探测证实 `ndtool.cn` 只托管静态
  下载（`/aios/*` API 404；根 `/health` 为另一应用且
  `status="healthy"`≠契约 `"ok"`；auth 端点任何候选 base 均 404），
  外部 API 面未部署而非工具缺陷；门禁未放松，`public_ready` 两轮恒
  false。注：HTTPError⊂OSError 的既有分类语义使 404 归入
  `*_network_unavailable`（未改动）。
- 新增 8 项离线契约测试（`tests/android_release/test_public_device_smoke.py`，
  全量 argv 级 `FakePublicDeviceRunner` 驱动真实 `RealAdbSmokeDevice`，
  零网络/零设备）：windows 焦点行在场优先不回退（适配器级+e2e）、
  EMUI 缺行回退成功（e2e 回归主测试，fixture 为真机缩进格式）、缩进
  `null` 在场不回退（适配器级）、AOSP 外来焦点行判负不回退（e2e）、
  EMUI 回退后外来缩进焦点行仍判负（e2e）、双 dump 均无焦点行判负且
  两探针均被调用（e2e）；失败场景断言 PID 稳定 + UI dump 已采集仍判
  负，锁定"永不 PID/UI-only"。
- 验证：聚焦 `python -m pytest
  tests/android_release/test_public_device_smoke.py -q` **36 passed**
  （M14-226 基线 28+8）；android 邻居回归 `tests/android_release
  tests/android_smoke` **554 passed / 5 skipped**；
  `python -m compileall tools/android_release`、`ruff check`、
  `git diff --check`、新增 tracked 行敏感值/本地绝对路径扫描全部通
  过。证据（含两轮真机报告解读）：
  `docs/evidence/m14-229-android-public-device-focus-fallback/README.md`；
  状态同步 `docs/PROJECT_STATUS.md`、`docs/ROADMAP.md`。仅改 Android
  工具与其测试 + 文档；未触碰 Docker/生产/代理/Harmony，未 push、
  未建 PR。

## M14-226 — Android 公网真机冒烟重试（install 阶段 blocked，遗留 debug 签名安装冲突；零代码改动证据切片）

- 只读 adb 预检恰一台物理设备 `EYFBB22923201473`（HUAWEI MGA-AL00，
  Android 10，authorized/online）在线，满足 M14-214 冒烟链的设备门后，
  零改动重跑该链（分支 `ops/m14-226-android-public-device-retry`，基于
  main `92c80ad`，PR #312 merge）：显式 serial、公网 manifest
  `https://ndtool.cn/aios/download-manifest.json`、默认有界/无重试/
  fail-closed 门全部保持，证据入 gitignored `.verify/`。
- 相对 M14-214（offline 在预检即 blocked）实质推进：物理设备预检过 →
  manifest（1392B）契约校验过 → 公网 release APK
  `ai-learning-os-0.1.0-release-signed.apk`（8029570B）单次有界下载
  SHA256 `1246c3ef…` 匹配 → 完整 `verify_artifact` 门过（v2+v3、非
  debug 证书、badging 与 manifest 全等 `com.ailearningos.app`
  0.1.0/vc1）→ 真机 replace-install 失败，fail-closed 最终报告
  **`device / adb_command_failed`（blocked）/ exit 2**；未 launch、未清
  logcat、未做 UI/screenshot/logcat 证据与 `/health`、
  `/api/v1/auth/status` 探测，cleanup 如实 `not_requested`。
- 只读根因（`pm path`+`adb pull`+apksigner `--print-certs` 证书对比，
  零设备变更）：设备遗留 2026-09-08 安装、2026-09-19 更新的 debug 签名
  `com.ailearningos.app`（`CN=Android Debug`，cert SHA256 `740790e3…`，
  `pkgFlags=[DEBUGGABLE]`）与公网 release 签名
  （`CN=AI Learning OS Release`，`b583ed9e…`）证书不同——同包名不同
  签名者使 `install -r` 被 Android 确定性拒绝（UPDATE_INCOMPATIBLE 类）。
  判定为外部设备状态而非工件/校验器/harness 缺陷：工具分类与 fail-closed
  行为完全符合 M14-214 契约，本切片零代码改动、无 harness 修复；工具契约
  与任务边界均禁 uninstall/pm clear，未执行任何破坏性设备操作，运行后
  install 时间戳未变、设备仍在线，未重启 ADB、未触碰 Docker/WSL/生产
  容器/代理。
- 报告口径显式区分：实际结果 = blocked / exit 2（install 未成功，
  launch 与 API 证据不存在）；`public_ready=false` 为固定边界声明
  （即使 pass 亦恒 false，不构成额外失败项）；`cleanup.not_requested`
  仅反映未给 opt-in。
- 验证（零代码改动回归确认）：聚焦
  `python -m pytest tests/android_release/test_public_device_smoke.py -q`
  **28 passed**；`tests/android_release tests/android_smoke` **546
  passed / 5 skipped**；`python -m compileall tools/android_release`
  通过；`git diff --check` 通过；新增 tracked 行敏感值/本地绝对路径
  扫描干净。证据：
  `docs/evidence/m14-226-android-public-device-retry/README.md`（13 工件
  bytes+SHA256；console 日志因 `.verify/` 预不存在致 tee 失败，按字节
  级重建并附 provenance——stdout 与 report.json SHA256 全等可证）。
- 剩余阻塞：需用户批准 `adb uninstall com.ailearningos.app` 清除遗留
  debug 安装后重跑该链方可抵达 install/launch/API 段；设备连通性已不再
  是阻塞。1 个本地 commit，不 push、不 PR、不合并。

## M14-225H — Harmony AGC 签名/分发 gap report（read-only、机器可读、闭集词汇）

- 交付只读聚合器 `tools/harmony_release/agc_gap_report.py`（+25 项离线聚焦
  测试 `tests/harmony_release/test_agc_gap_report.py`）：五维 gap 报告——
  `signing_structure`（委托 `agc_signing_preflight` import 复用，零子进程）、
  `external_inputs`（材料/凭据 env 缺席如实呈现，只记 present/valid 布尔，
  绝不序列化值）、`signature_evidence`（仅 lstat 探测 signed/unsigned HAP
  占位，symlink 拒认，零 HAP 字节读取）、`agc_distribution` 与
  `public_channel`（固定边界 blocker，本工具零 AGC 访问）。全部闭集词汇
  （status/blocker code/next_action 常量表，测试锁定），
  `production_ready=false` 恒成立（`gap_report_is_not_release_readiness`）。
  退出码 0 结构性不可达 / 1 结构失败 / 2 存在 gap。
- **明确声明：当前没有任何 signed HAP**——`signed_hap_generated=false`/
  `signing_performed=false` 恒成立，presence 不是签名判定。真实 checkout
  报告（exit 1，如实）：结构失败（signing_configs_empty +
  product_binding_missing）、材料/凭据 env 全缺席、signed_hap_present=false、
  14 blockers、8 去重 next_actions。
- 硬边界全程遵守：零真实材料/凭据读取、零子进程、零设备/模拟器/Docker/
  WSL/生产/远端接触；唯一 I/O 是本地仓库文件只读解析与 lstat。
- rebase 更正（Round 2）：本切片 1 个本地 commit rebase 到 current main
  `92c80ad00be6b10b301a5d442e7b1e635fcf06fd`（PR #312 merge；原始
  authoring 基 `d8bb1729` = PR #311 merge，区间对 tools/harmony_release
  与 tests/harmony_release 零变更）。台账三本补齐 M14-225H 条目，保留
  M14-224/M14-223 全部行，最新在前。
- 验证：聚焦 `test_agc_gap_report.py` **25 passed**（含闭集词汇/排序去重/
  确定性/ASCII/无本地路径泄漏/真实 checkout 两次/CLI stdout JSON）、全套
  `tests/harmony_release/` **773 passed, 1 skipped**（回归零破坏）、
  `services/api/tests/test_voice_recovery_diagnostic.py`（M14-224 邻居面）
  通过、`ruff check tools/harmony_release/agc_gap_report.py
  tests/harmony_release/test_agc_gap_report.py`、`git diff --check`、
  secret/本地路径/U+FFFD 扫描干净。
  1 个本地 commit，不 push、不开 PR、不合并。证据：
  `docs/evidence/m14-225-harmony-agc-signing-gap/README.md`。
## M14-224 — local 语音恢复诊断切片（M14-222 voice 阻塞的 fail-closed 机器可读恢复指令面）

- 交付 `python -m app.ops.cli voice-recovery-diagnostic [--asr-endpoint URL]
  [--tts-endpoint URL] [--json]`：把 M14-222 实证的 provider-smoke-preflight
  输出缺口（voice not_ready 时只给泛化建议 `start_externally_then_rerun`，
  不告诉操作者走哪条既有生命周期路径、前置是什么、恢复后按什么顺序重跑）
  转换为确定性、fail-closed、机器可读的恢复诊断报告。
- 报告四要素（任务口径全覆盖）：每引擎 listener 状态（直接复用 preflight
  `_voice_health_check`——同 `/health` 契约、同 loopback `trust_env=False`、
  同 reason/recommendation 闭集，测试交叉锁定与 preflight voice checks
  全等，零第二套探测语义）；manifest 事实源只读快照
  （`artifacts/voice/<engine>/service/manifest.json` 在场/解析/端口匹配/
  PID/启动时间，引擎规格经 importlib 从 `voice_service_control.ENGINE_SPECS`
  派生——与 `production_recovery` 同款复用模式；工具缺席时 builtin 回退
  并如实报告 `engine_specs_source`）；选定恢复路径 + 必需下一步动作
  （闭集：stopped→`controlled_start`（先 status 权威核验再受控 start，与
  `production_recovery.decide_voice_action` 唯一放行动作同轨）/ manifest
  在场→`status_verification_required`（不盲目 start）/ 其余失败→
  `external_investigation_required`（+日志指引）/ ready→
  `rerun_provider_smoke_preflight`）；provider-smoke 为何仍被阻塞的固定
  因果链（预检 not_ready ⇒ local-voice export 前置不满足 ⇒ 聚合要求三份
  全新证据 ⇒ 无新 provider-smoke.json，M14-209 仍是最近完整聚合）+
  恢复后完整重跑序列（preflight → 三 export → aggregate，全新证据
  不复用旧 JSON）。
- 只读边界（全部测试锁定）：零子进程、零文件写入、零服务生命周期变更
  （Docker/WSL/ASR/TTS/Ollama/CC Switch/代理/生产服务均不触碰）、不读
  环境变量/secret（userinfo endpoint fail-closed 拒绝且凭据零泄漏）、
  不做 WSL `/proc` 探活（manifest PID 归属核验让渡给
  `voice_service_control status`）、stdout-only 不产生证据（报告恒带
  `production_ready=false`/`release_readiness_evidence=false` 自声明，
  release-readiness 门评估器拒收）；既有判定逻辑零改动——
  `provider_smoke_preflight.py`/`voice_service_control.py`/
  `production_recovery.py` 与三个冒烟脚本未动。
- 真实运行（默认 loopback 端点，2026-10-03T04:40Z，仅 `/health` 只读
  GET 非真实语音请求）：ASR 8010/TTS 8011 仍无监听、manifest 均不在场
  ——M14-222 阻塞形态仍在，双引擎 `controlled_start`、overall
  `voice_recovery_required`、exit 1（如实不通过）；本工具不执行恢复。
- 验证：新契约测试 `test_voice_recovery_diagnostic.py` **31 passed**
  （零网络/零子进程，含 ast 源码级只读守卫与 socket 拨号禁令）；邻居
  测试 preflight+production_recovery **118 passed**、evidence+两份 voice
  smoke 脚本契约 **136 passed**（零回归）；ruff 通过；`git diff --check`
  通过；新增 tracked 行敏感值扫描干净。证据：
  `docs/evidence/m14-224-voice-recovery-runbook/README.md`（11 工件
  bytes+SHA256，gitignored `.verify/artifacts/m14-224-voice-recovery-diagnostic/`
  + SHA256SUMS，含离线三形态演示与真实运行归档）。`release_ready=false`/
  `production_ready=false`/`public_ready=false` 不变。1 个本地 commit，
  不 push、不 PR、不合并。

## M14-223 — provider-smoke search 预检/冒烟差异根因切片

- 只读复核 M14-222 tracked + raw 证据后定位差异根因：**代码侧探针超时
  契约不对称（工具性假阴性），由外部上游引擎劣化触发**——preflight
  search 探针 30s 档对慢聚合 ready，冒烟路径 `CloudWebProvider` 默认
  10s 界同窗口必然超时（M14-209 10693ms / M14-222 11041ms 两次同构
  真实失败；SearXNG bing 引擎 timeout 20s、4 引擎 unresponsive）；
  M14-115 只修 preflight 侧，冒烟路径盲区未同步。
- 修复（最小）：`infra/smoke_search.sh` 探针超时 import
  `SEARCH_PROBE_TIMEOUT_SECONDS`（与 preflight 同源同值，防字面量漂移）；
  生产 `build_search_registry` 10s 默认不动（生产 API 响应上限是独立
  决策，不在本切片范围）。新增契约测试
  `test_script_probe_timeout_aligns_with_preflight_search_tier` 锁定
  import/传参形态、拒绝 `timeout_seconds=30/10` 字面量。
- 任务边界许可的单次真实 search 冒烟（2026-10-03T01:14:45.578Z–
  01:15:06.142Z，20604ms，零重试）：30s 界内等到完整聚合（~19.6s，
  修复前同请求必 10s 超时，直接实证根因），失败形态从「网络错误或
  超时」变为「0 条合法结果」——真实外部上游劣化，归因与 preflight
  `unresponsive_engines` 一致。剩余外部阻塞：SearXNG 上游引擎健康
  （CAPTCHA/SSL/限流/超时）需外部运维修复。
- 聚焦+邻居 provider-smoke 契约测试 **202 passed**（M14-222 基线 201+1，
  basetemp 仓库外）、`test_search.py` 25 passed、ruff、`git diff --check`、
  新增 tracked 行 secret/本地路径/U+FFFD 扫描全部干净。零服务
  stop/start/recreate、零生产接触、真实请求仅上列单次；无新的
  `provider-smoke.json`，`release_ready=false`/`production_ready=false`/
  `public_ready=false` 不变。1 个本地 commit，不 push、不开 PR、不合并。
  证据：`docs/evidence/m14-223-provider-search-failure-root-cause/README.md`。

## M14-222 — current-main provider-smoke 新鲜刷新

- 基于 current main `1971f2b7`（PR #309 merge）执行 M14-218 第 5 节
  预告的真实重跑：全新 preflight → 按预检就绪状态选择性 export →
  聚合（未达条件诚实不执行），全部证据落在 gitignored 新 UTC 目录
  `artifacts/temp/provider-smoke/m14-222/20261003T002318298Z/`。
- preflight `--voice-mode local --json`（默认 loopback 端点，零 secret）
  overall **blocked**：voice `not_ready`/`endpoint_absent`（ASR 8010/
  TTS 8011 health 无监听）；search `ready`（8878，200/8 结果，4 上游
  引擎 unresponsive）；llm `ready`（11434，`aios-qwen3.5-9b-4096`
  驻留）；ambient proxy pressure=false。
- 按预检就绪状态选择性执行：`provider-smoke-export search` 真实执行
  **fail**（exit 1，11041ms，脱敏文案「网络错误或超时」，单次未重试）；
  `provider-smoke-export llm` 真实执行 **pass**（exit 0，13043ms，
  12 chars 正文 + rubric achieved=[True,True]/confidence=1.0）——默认
  预算 1024（M14-218 256→1024 修复）在真实端点的首次验证，thinking-only
  误判未再现。
- 诚实未执行：`provider-smoke-export local-voice`（voice 预检 not_ready，
  任务边界禁止启动 ASR/TTS/WSL/voice 服务）与
  `provider-smoke-aggregate --voice-mode local`（聚合契约要求恰好三份
  单步输入，voice 证据未产生）；blocked 原因、编排层两次调用笔误
  （重定向 typo 未发出请求即被拒 / --output 落点 typo 字节原样迁移）
  全部留档 `failure-closeout.json`。无新的 `provider-smoke.json`，
  M14-209 聚合（voice pass/search fail/llm fail）仍是最近一次完整聚合。
- 零服务 stop/start/recreate（Docker/WSL/Ollama/ASR/TTS）、零 secret
  读取输出（LLM key 为非敏感非空占位符）、零生产 DB/状态接触、未重试
  把失败修成通过、未手工编辑 gate JSON、未复用旧 JSON。
- 聚焦离线契约测试（provider-smoke evidence/preflight + search/
  voice-local/llm 三个 smoke 脚本契约，basetemp 仓库外）**201 passed**；
  `git diff --check` 通过；新增 tracked 行敏感值扫描干净。
  `release_ready=false`/`production_ready=false`/`public_ready=false`
  不变。1 个本地 commit，不 push、不 PR、不合并。证据：
  `docs/evidence/m14-222-current-provider-smoke/README.md`。

## M14-221 — Harmony current-main 无漂移证据收口（docs-only）

- 新增 `docs/evidence/m14-221-harmony-current-main-no-drift/README.md`，
  把 M14-220H verification-only 会话的结论固化为仓库证据，并更新
  PROJECT_STATUS / ROADMAP / CHANGELOG 三本台账。
- 固化结论（写入前独立复核 gitignored 审计源）：Harmony 面
  （apps/harmony、tools/harmony_release、tests/harmony_release）在
  `b1f1a72..df3d9969` 区间 diff 为空，M14-213H 证据在 current main
  `df3d9969` 代码等价；区间 30 个变更全在 Harmony 面之外，748 测试
  套件与模拟器认证冒烟按规则不重跑。
- 固化的运行时快照：unsigned HAP 构建 exit 0、235176 字节、SHA256
  `3019D5D0C457AFAA7DAC35E54184BDF902261F4D0E3471ACCADB16E35A2C3A45`；
  预检默认 exit 0 / `blocked_by_external_materials`、
  `--require-materials` exit 2 fail-closed；`hdc list targets` 只读
  `127.0.0.1:5555`。
- 诚实边界：docs-only，不重跑构建/设备，不碰生产、Docker/WSL、ADB
  生命周期、secrets、AGC 材料；不声称 `signedness_verified`、signed
  HAP、真机/公开发布、`release_ready`/`production_ready`/
  `public_ready`。1 个本地 commit，不 push、不 PR、不合并。

## M14-219 — current-main release evidence refresh

- 在 main 前进 8 commits / 23 files（`dcb8d380..df3d9969`，承载
  M14-216 bash executor、M14-217 UTF-8 capture、M14-218 smoke_llm 预算）
  后真实刷新代码绑定发布证据。只读 GitHub API 复核 run **37070706211**
  （push@main@df3d9969）5/5 jobs success 与 PR #307 身份链（含 PR run
  37053544037 5/5），24 项断言全过后程序化派生 ci-main 证据。
- 干净 df3d9969 树从零隔离环境（uv venv CPython 3.12.14 + npm ci）
  真实重跑 `release-check-isolated`：**exit 0 / all_green=true /
  10/10 pass**，api-test 5698 passed / 36 skipped / 2 warnings，
  migration current==head==`0027_audit_chain`，local voice
  `audio/wav`（17324 bytes），e2e 5 steps；canonical release-check.json
  与工具产物逐字节一致。M14-215 api-test 的 WSL bash relay 失败面已由
  M14-216 在位修复。
- provider-smoke / long-soak / production-state 六源零重跑，复用前
  61 项校验全过；provider-smoke 仍为 M14-209 真实失败聚合（voice
  pass、search/llm fail），不因失败改写。
- evidence-cockpit 保持 fail-closed exit 1：cockpit_ready=false，
  唯一 blocker provider-smoke:blocked，readiness pass=8 / blocked=1 /
  missing=2，ci-main 与 release-check stale_status=current；
  release_ready=false、production_ready=false、public_ready=false
  不变。本切片不是发布审批。
- 只入库证据 README 与三份台账；canonical 契约断言 ALL 34 CONTRACT
  CHECKS PASSED，SHA256SUMS 49 文件索引，卫生扫描 credential hits 0 /
  U+FFFD files 0。未 push、未 PR、未合并，零生产/容器/设备/代理接触。
  证据：`docs/evidence/m14-219-current-main-release-evidence/README.md`。

## M14-218 — provider-smoke LLM 默认预算修复

- 把 `infra/smoke_llm.sh` 简单探针的默认输出预算从 256 提到 1024
  （仅当未显式设置 `LLM_SMOKE_MAX_TOKENS` 时生效）。256 有两次
  thinking-only 空 content 误判实证（M14-115 第 1 次、M14-209）；
  1024 是 rubric judge 一直走的 gateway 生产默认，M14-115 第 2 次
  显式 1024 得到非空正文并通过 rubric；2048 有饱和 GPU >30s 超时实证
  （M14-98），不采用。
- 探针语义保持单轮请求：不新增 retry/fallback/预算自适应二次请求，
  thinking-only 空 content 一律 fail。显式覆写、timeout、num_ctx、
  错误脱敏与两段 probe 结构不变。
- 契约测试更新：锁定默认 1024、禁止默认回退 256、禁止 2048/32 调用
  形态、新增禁止 retry/fallback 契约。离线验证：聚焦
  `test_smoke_llm_script.py` **8 passed**；邻居 provider-smoke 契约
  **163 passed**；Ruff（`services/api/app services/api/tests`）全绿；
  `git diff --check` 与新增行敏感值扫描通过。
- 本切片只解决 LLM 冒烟预算误判面：本轮零真实 provider 请求、零生产
  接触；search 仍按 M14-209 如实 blocked（根因在外部上游/网络/容器
  环境，本切片不处理 Docker/SearXNG）。真实重跑必须等外部环境修复后
  由显式切片单独执行。不表示 release readiness，
  `production_ready=false` 不变。证据：
  `docs/evidence/m14-218-provider-smoke-recovery-readiness/README.md`。

## M14-217 — release-check UTF-8 capture

- Added a shared `run_captured` helper for release-check subprocess output and
  pinned it to UTF-8 decoding with replacement. The helper preserves cwd, env,
  timeout, and unchecked-return semantics while preventing Windows cp936
  reader threads from turning captured output into `None` on invalid bytes.
- Moved command execution, migration-current checks, isolated Alembic runs,
  and uvicorn log inspection onto loss-tolerant UTF-8 capture. Evidence details
  now append an explicit replacement marker when U+FFFD is present, while
  secret redaction and temporary-API cleanup behavior remain unchanged.
- Made the two CLI subprocess tests that assert UTF-8 Chinese messages declare
  `PYTHONIOENCODING=utf-8` for those child processes only. No outer global
  encoding override was used.
- Verified Ruff, 8 new encoding contracts, and the three focused release-check
  suites (73 passed / 1 warning). The first full isolated run honestly failed
  8/10 and is preserved as evidence; after fixing the two test child encoding
  contracts, a fresh full run passed exit 0 with `all_green=true`, 10/10
  checks, and 5697 API tests passed / 36 skipped / 2 warnings. The final
  2489-byte JSON hash is
  `98a58ed4cb720b466767b086c25aa40a016688062a795f39b33ae3780943f990`.
  Neither full run printed a reader-thread `UnicodeDecodeError`.
- Kept the release boundary unchanged: this is local isolated evidence only,
  not production readiness. Provider-smoke search/llm failures, human-only
  release approval, optional turn-TLS, and the historical long-soak boundary
  remain unchanged.

## M14-216 — release-check bash executor

- Added a fail-closed product resolver for bash-dependent release tooling.
  `AIOS_BASH` is an explicit override and must reference an existing
  executable; invalid values fail before orchestration. POSIX keeps PATH
  lookup, while Windows excludes System32/Sysnative/WindowsApps WSL relays,
  scans the full PATH for a native bash, and can derive Git Bash from the
  located git installation without machine-specific paths.
- Moved the isolated release orchestrator's bash check ahead of workspace
  creation, migration, temporary API startup, and the ten gates. A missing
  executor now produces one clear exit-2 preflight error instead of 25
  downstream pytest failures. The resolved path is passed to `api-test`
  through `AIOS_BASH`, and the five affected test modules use the same
  resolver.
- Verified the selector matrix with 72 focused tests, reran the five formerly
  failing modules with 180 passed and 2 skipped, and reran the full isolated
  release check on the local fix branch: exit 0, `all_green=true`, and
  10/10 checks passed. API tests were 5689 passed / 36 skipped / 1 warning.
  The 2485-byte JSON evidence hash is
  `8a1747edfc2789f664c3cd00bb98842afb97f509e0b65d5e5792192945446299`.
- Read-only GitHub API checks confirmed base main `8d39772` and CI run
  36998129756 completed successfully with all five jobs successful. The fix
  branch itself was not pushed, so no remote CI claim is made for it.
  Provider-smoke search/llm failures, human-only release approval, optional
  turn-TLS, and the historical long-soak boundary remain unchanged.

## M14-215 — current-main release evidence refresh

- Refreshed the code-bound evidence at main `dcb8d380` after provider-smoke,
  API runtime, Docker packaging, and Android smoke tooling changes made the
  M14-206 gates stale. Read-only GitHub API queries verified run
  `36989559053` as push/main/head-SHA-bound and completed successfully with
  all five jobs successful.
- Reran `release-check-isolated` in a fresh isolated environment on the clean
  base tree. The result is honestly blocked: exit 1, 9/10 checks passed, and
  `api-test` failed with 25 failed / 5643 passed / 47 skipped tests. Focused
  reproduction points to the host WSL bash launcher being unable to execute
  `/bin/bash`; no WSL, Docker Desktop, local container, or production-code
  change was made.
- Reused provider-smoke, long-soak, and six production-state snapshots only
  after source hash, commit-chain, and time-window assertions passed. The
  provider aggregate remains a real failure (voice pass, search/llm fail);
  long-soak and production-state results remain historical snapshots rather
  than new executions.
- Aggregated with evidence-cockpit and preserved the fail-closed exit 1:
  `cockpit_ready=false`, blockers are provider-smoke and release-check, and
  readiness is pass=7 / blocked=2 / missing=2. `release_ready=false`,
  `production_ready=false`, and `public_ready=false` remain unchanged.
- Added the evidence README and status/roadmap/changelog records only. Focused
  offline contract tests passed 444/444 with one warning. No push, PR, merge, release, local
  Docker/container operation, or ADB/device/emulator operation occurred.

## M14-214 — Android public physical-device smoke chain

- Added `tools/android_release/public_device_smoke.py`, a fail-closed single
  attempt orchestrator for an explicit physical adb serial and public HTTPS
  manifest/APK. It bounds manifest/APK/API reads, verifies size and SHA-256,
  requires the signed manifest contract and existing `verify_artifact` gate,
  then captures installed package identity, stable process/window state, UI,
  screenshot, logcat, and unauthenticated public health/auth-status evidence.
- Added fully injected offline tests for HTTP, verifier, ADB, timing, and
  filesystem behavior; no test requires network, Android SDK tools, or a
  device. Focused coverage is 28 tests, and the Android release/smoke
  regression is 546 passed / 5 skipped.
- Recorded the honest real-device boundary: `EYFBB22923201473` remained
  offline at precheck, so the final run was blocked with no download, install,
  launch, or API probe. `public_ready=false` remains unchanged.

## M14-213H — Harmony current-main regression evidence

- Added the repository evidence record for the completed Harmony emulator
  regression at verification commit `b1f1a72`, bound to evidence base
  `070b1f1` by the fact that `apps/harmony` has no diff between those commits.
  The evidence scope is therefore Harmony-tree-equivalent current-main
  regression, not full-stack current-main retesting.
- Recorded the successful unsigned HAP build (573148 bytes), expected unsigned
  preflight exit 0, expected signing-material exit 2, and successful
  simulator/loopback auth smoke. The auth launcher exited 0 with 11 steps ok,
  one expected auth-phase skip, and zero failures.
- Recorded the environment root cause for the earlier continuation failure:
  the auth-smoke child backend needed `AIOS_AUTH_SMOKE_PYTHON` pointed at the
  repository virtual environment. This was not a product regression.
- Kept the boundary explicit: unsigned only, simulator/loopback only, no AGC
  signing or physical device, the 748-test result was reused rather than rerun,
  and `production_ready=false` remains unchanged.

## M14-212 — 打包后的 local-voice 探针导入路径修复（双布局兼容）

- M14-211 把 `tools/voice/smoke_local_voice.py` 打进 API 镜像
  `/app/tools/voice/`，但探针自身的 `sys.path.insert` 单候选硬拼
  `REPO_ROOT / "services" / "api"`（源码 checkout 布局）——容器
  `/app` 布局下该目录不存在（app 包在 `/app/app`），探针启动即
  `ModuleNotFoundError: No module named 'app'`，provider-smoke
  local-voice 轨道在容器内未跑任何探针即崩溃。本切片修复探针导入
  路径的布局假设（M14-211 打包面的补全，不触碰 Dockerfile）。
- 探针导入路径改为双候选标记探测（仓库既有模式，与
  `app.ops.version.locate_repository_root` / `production_preflight`
  同口径）：候选依次为 `<根>/services/api`（源码布局）与 `<根>`
  （容器布局），按 `app/voice/providers.py` 存在性判定；两候选均
  落空时抛明确 RuntimeError（fail-closed，不再 ModuleNotFoundError
  含混失败）。
- `services/api/tests/test_provider_smoke_container.py` 新增两个契约
  测试锁死防回退：
  - `test_probe_imports_app_package_from_container_layout`：沙箱复刻
    容器 `/app` 布局（M14-211 Dockerfile COPY 面全量：VERSION +
    infra/smoke_*.sh + 探针 + app.voice.providers）真实运行探针
    （零网络：ASR 样例指向不存在文件、端点钉 127.0.0.1 discard
    端口、剥 PYTHON/PYTHONPATH）——断言导入成功、探针进入正常
    判分路径（不可达端点 => 干净 FAIL exit 1），而非
    ModuleNotFoundError traceback。
  - `test_probe_no_pinned_source_layout_import_path`：ast 守卫——
    探针源码的 `sys.path.insert/append` 实参不得再拼接
    `services/api` 固定子路径（空白重排也抓，容器布局下不存在）。
- 验证（本地，未推送）：聚焦面 `pytest tests/test_provider_smoke_container.py`
  → 25 passed（含两个新增）；更广冒烟面（container + voice_local +
  voice_cloud + llm + search + voice_local_scripts）→ 90 passed,
  1 skipped（既有 skip）；provider-smoke 编排/preflight/voice 面 →
  221 passed；`ruff check app tests` 与探针单文件 → All checks
  passed!；`py_compile` 探针 OK；`git diff --check` → clean。源码
  checkout 与容器沙箱两种布局下探针真实运行均为「不可达端点 => 干净
  FAIL exit 1」（零真实 provider 请求）。
- 本切片只改探针导入路径与测试，不触碰 Dockerfile、编排层与任何
  生产服务；不构成 production readiness 宣称，`production_ready=false`
  不变。

## M14-208 — provider recovery（SearXNG 直连恢复 + Ollama 驻留，preflight ready）

- 在 base `9ffe7232075419030c0aee282e04003b8f56a556` 的独立 worktree 收口
  已执行 supervisor 恢复：恢复前 main CI run **36823521906** 为同 head
  5/5 success；canonical recovery env 先备份再由 M14-148 helper 禁用
  第 12/13 行两个激活代理槽位，九个 `PIN_KEYS` 保持，复查无激活非空槽位
  （备份/恢复后 SHA256 与命令形状见证据，值零回显）。
- 一次遗漏 `-p` 的 compose 尝试只留下从未启动的 `Created` 容器
  `a1f821c42dfb...` 与 `ai-learning-os_searxng-cache` volume，均已清理；
  修正 `-p aios-m14-03-production-rehearsal` 后仅 recreate searxng
  `8228aa70... → a2ebab6e...` 并达到 healthy。Ollama 0.33.2 的
  `aios-qwen3.5-9b-4096`（base `qwen3.5:9b`，`num_ctx=4096`）幂等
  verification PASS，随后以 24h keepalive 驻留，`ollama ps` 显示 5.5 GB /
  100% GPU / context 4096。
- 两次 preflight 工件已按 bytes+SHA256 锚定：SearXNG 恢复后 exit 1 /
  `blocked`（voice+search ready，search 9 results，llm `model_absent`）；
  Ollama 恢复后 exit 0 / `pass`（三槽位 ready）。preflight pass 不是
  provider-smoke export/aggregate 证据，`production_ready=false` 与 release
  readiness 语义不变；M14-209 必须执行 fresh 三 export + aggregate。
- API/Web/DB/MinIO/voice 容器未被 recreate 或 stopped。本 docs-only 回合
  不读取 env 值、不触碰 secrets/容器/Ollama。证据：
  docs/evidence/m14-208-provider-recovery/README.md。本地 commit 后，
  supervisor 审查与 remote 发布（push/PR/合并）在其后进行。

## M14-207 — current provider-smoke refresh（preflight blocked，诚实失败收口）

- 在 base `32b15be61646416cfa553cc62b9066659610636b` 的独立 worktree 执行
  只读 `provider-smoke-preflight --voice-mode local --json`：
  2026-10-01T05:41:59Z–05:42:19Z，20663ms，exit 1，overall `blocked`。
  voice ready；search `upstream_failure`；llm `model_absent`。
- 按任务书在 preflight blocked 后停止：search/local-voice/llm export 与
  aggregate 均未执行，无新 `provider-smoke.json`，无 provider corrective
  rerun，零生产或 provider 生命周期变更。
- 旧 M14-148 聚合经 exact-schema 与时间边界复核：三 pass，窗口
  2026-09-26T01:12:09Z–01:13:56Z、聚合 01:14:14Z；仅作历史对照，不复用
  为当前证据。
- 验证：七套件离线契约测试 **306 passed**；preflight raw/stdout 逐字节
  一致；新增 tracked 行泄漏扫描与 `git diff --check` 见证据 README。
  证据：docs/evidence/m14-207-current-provider-smoke-refresh/README.md。

## M14-206 — current-main 发布证据刷新（PR #294/M14-205 后；ci-main + release-check 真实重跑 + 只读复用 + cockpit 聚合）

- 背景：M14-205 变更 release-tooling 代码与测试（tools/ops + tests/ops），
  自 M14-185 基点 `8d52f00` 起 43 commits/58 文件还含
  `services/api/tests/` 三文件净增 19 测试与 web 面变更，代码绑定门
  （ci-main/release-check）非 docs-only 漂移，须在当前 main `e14d3f0`
  真实重执行；`services/api/app/`、requirements、alembic 区间零变更
  （head 仍 `0027_audit_chain`），本切片不声称运行时生产代码变化。
- ci-main：只读 `gh api` 双查询（stderr 空）归档 run **36814009797**
  （run_number 725，push@main@e14d3f0，completed/success，五 job 精确
  集合 5/5 全绿）raw 响应，11 项断言驱动派生 canonical
  `ci-main.json`（`8679c34b…`）；不复用 M14-185 run 36570439902 或
  M14-190 run 36655040106 产物。
- release-check：从零隔离环境（uv venv CPython 3.12.14 + npm ci
  411 packages）在干净 `e14d3f0` 执行树 full 重跑 **all_green 10/10**；
  api-test **5650 passed / 36 skipped in 296.11s**（较 M14-185/190 恰
  +19：新 7 def + parametrize 10 参数展开 9 + argv 追加 3，逐文件
  diff 精确对账）；canonical `release-check.json`（`3f60fbee…`）与
  isolated 报告逐字节一致。
- 复用纪律（零重跑零生产接触）：provider-smoke 同哈希 `d589181e…`
  只读复用——本轮原始输入目录在场（7 文件逐份核验，三失败 attempt
  未改写），复用时龄 **5 天 3 小时**如实披露，窗口早于 M14-193 生产
  滚动（滚动仅 recreate API+Web 容器，provider 容器未触碰，复用三
  支柱论证如实更新）；long-soak 同哈希 `d939c652…`（窗口
  2026-09-22→23，早于切换与滚动，不制造新窗口）；六源
  production-state sha256 6/6 MATCH 后原样 staging（呈现非重执行）。
- evidence-cockpit（tracked docs 编辑前、干净 e14d3f0，双 head 显式
  声明）：**cockpit_ready=true、blockers=[]、pass=9/missing=2、
  staged 10/10 IDENTICAL**，ci-main（embedded）/release-check（flag）
  均 current；not_pass_required 恰 [release-approval]（human-only
  缺席）、not_pass_optional 恰 [turn-tls]；
  **release_ready=false / production_ready=false 不变**，本切片不是
  部署/审批/生产变更。
- 验证：聚焦九套件 **444 passed**（与 M14-185/190 恰同，工具面零
  漂移互证；basetemp 须仓库外——仓库内 artifacts/ 路径被
  check-ignore 放行致 7 项守卫测试失败，已定位修复如实留痕）、契约
  断言 57 项全过、ruff（api 基线 + 5 证据脚本）+ py_compile、
  canonical 31 文件五类秘密模式 + U+FFFD 扫描 0 命中、
  `git diff --check` 干净。
- 交付：单 local commit，不 push、不开 PR、不合并；合并与发布决策
  归 supervisor。no-infinite-refresh：docs-only 入库不触发下一轮刷新。
  证据：docs/evidence/m14-206-current-main-release-evidence/README.md。

## M14-205 — Cloudflare ingress 凭据/zone 只读 preflight 工具（实现+测试+docs，零真实云请求）

- 背景：补齐 M14-203 E1 执行前"凭据与 zone 可用性无法安全验证"的
  缺口。交付 `tools/ops/cloudflare_ingress_preflight.py`（fail-closed、
  value-free、默认零网络）+ 65 项契约测试（含 rework round 1 的 4 项
  畸形 2xx 边界回归）；本切片零真实 Cloudflare
  API、零 DNS 变更、零生产 manifest 请求、零凭据接触（本机无任何
  CLOUDFLARE_*/wrangler/cloudflared 凭据环境，execute 全部走
  FakeTransport 注入点，零网络零子进程）。
- 契约要点：配置仅显式 `--config` 或 `AIOS_CLOUDFLARE_CONFIG`（皆无
  → blocked/missing-config exit 2，无默认凭据路径）；配置文件常规
  文件硬校验（lstat 拒 symlink/reparse point/目录）+ 8 KiB 硬顶 +
  严格 JSON（重复 key 拒绝）+ schema 固定（schema_version=1/
  zone_name/api_token，可选 execute_timeout_s/user_agent，未知字段
  拒绝）；zone_name 仅公网 DNS 形态（禁 IP/保留域）；api_token 值
  绝不进入任何输出/日志/异常。
- 模式：plan（默认）零网络——只本地校验，输出 config_present/
  zone_name 形态与 ready-to-execute 或 blocked（测试以哨兵工厂钉死
  "plan 零 Transport"）；execute 需 `--execute` + 精确短语
  `EXECUTE CLOUDFLARE INGRESS READONLY PREFLIGHT` + 可用配置，缺一
  exit 2 且零网络。
- execute 只读序列（恰 4 GET、单次、零重试、固定超时）：token
  verify（要求 active）→ zones?name=（恰 1 条；zone id 只进请求
  路径绝不进输出）→ settings/ssl（API `strict` 归一 `full_strict`，
  M14-204 V5a；未知/失败记 unknown 且 FAIL）→ dns_records?per_page=
  100（只记计数与 candidate hostname 首页存在性，绝不输出 record
  content；zone 失败后续显式 skipped+FAIL）。方法白名单三层（编排
  只发 GET / RealTransport 拒绝非 GET / FakeTransport 逐请求断言
  method+path+query）。输出确定性 JSON：无时间戳、无 token、无
  zone/account id、无 record value、无本机绝对路径；HTTP 错误只给
  status+error code 数字，不回显 body。
- rework round 1（supervisor 审计）：修正 HTTP 2xx + 畸形 JSON 曾以
  JSONDecodeError 裸逃逸的缺陷——`_parse_json_body` 归一不可解码/非
  JSON 为 body=None（状态保留、零重试零额外请求）；同族 `_result_object`
  None 解引用（HTTPError 空 body 潜伏路径）改为恒返回 dict。新增 4 项
  真实 RealTransport 边界回归（monkeypatch opener 零外网）：2xx 畸形
  归一、合法 JSON 控制组、端到端全 FAIL 无逃逸（真实 open 恰 2 次，
  ssl/dns skipped 不发请求）、main 级 fail JSON（exit 1）。
- 验证（rework 后第二轮全量）：聚焦 65 通过；`pytest tests/ops -q`
  229 通过（含既有 164）；
  `services/api/tests/test_versioning_rollback.py` 9 通过（主仓库
  venv python——worktree 离线 uv 无 sqlalchemy，如实记录）；ruff
  check/format 通过；py_compile/--help/无配置 blocked 冒烟通过；
  `git diff --check` 干净；泄漏扫描 0 命中。退出码 0/1/2
  （通过/FAIL/blocked）。
- 影响：补齐 M14-203 §7"Cloudflare 账号/zone 操作"门禁的验证前置；
  本切片不构成 E1 授权（G0 与 DNS/云变更门禁不变），真实 execute
  待 supervisor 批准的配置与环境。证据：
  `docs/evidence/m14-205-cloudflare-credential-preflight/README.md`。
  单 local commit，不推送、不开 PR；supervisor 审查与 remote 发布
  在其后进行。

## M14-204 — Cloudflare/公网入口 E1 前置事实核验（docs-only / research-only）

- 背景：把 M14-203 §10 的 E1 前置假设清单逐项核验为当前官方文档
  事实，A8/A9/A10 拒绝清单简核。零请求（生产预算 0/0）、零
  DNS/云/VPS 变更、零凭据接触、零 Phase 3 执行授权，G0 门禁
  不变。
- 核验结论（抓取窗口 2026-10-01 00:13–00:22 UTC，官方原文引句
  见证据 README §3）：A2 Cache Rules 全过——JSON 经规则
  "Eligible for cache" 获得缓存资格（默认扩展名列表不含 JSON），
  Edge TTL 三模式（含忽略源 cache-control）+ Status Code TTL，
  Browser TTL 仅浏览器侧，Free 档 10 条规则，规则需橙云代理。A4
  Tunnel 全过——cloudflared outbound-only 连接、origin 可零入站
  端口（防火墙仅放行出站）、公共主机名经 CNAME→
  `<UUID>.cfargotunnel.com` 路由、公共发布不需 Access 席位、
  冗余上限 25 replicas/tunnel（账号 1,000 tunnels）。A5 LB 为
  账号级付费 add-on（$5/mo 起）+ 健康监视/自动故障转移语义核验；
  "纯 DNS 无自动故障转移"现行文档无直接表述，降级为推导事实。A6
  代理记录 Auto=300s 固定不可改、DNS-only 最低 60s（Enterprise
  30s）、上限 1 天，官方原文承认本地缓存可能超 TTL 更新。A7
  RFC 1035 TTL 定义原文核验（缓存时间上限、零值仅本次事务）。
  A11 现价：Network & CDN Free $0 / Pro $20–25 / Business
  $200–250 / 最高档现名 Contract；Zero Trust Free $0 forever
  ≤50 用户（PAYG $7/用户/月）；LB add-on $5/mo 起。
- A1 Origin CA：M14-203 记录的"抓取不可达"实为页面迁移（旧 URL
  现 404）；新页（origin-ca/）核验信任边界（"only encrypt traffic
  between Cloudflare and your origin server, not traffic from
  client browsers"）、Free 全档可用、与 Full (strict) 兼容且公共
  CA（Let's Encrypt 类）同样满足（V2 复核）；"默认 15 年有效期"
  现行文档未公布，保留未核验（E1–E3 不依赖该路径）。
- 拒绝清单复核：三项拒绝均维持。R1 ngrok 证据增强（免费档插页 +
  Visit 后 7 天 cookie + 客户端 `ngrok-skip-browser-warning` 头
  绕过 + 免费仅 1 个 ngrok-free.app dev domain）；R2 serveo 获
  同类插页证据（Pro 档卖点 "No interstitial warnings" 反证免费
  档有插页），"自定义域名付费墙"表述修正为"自定义子域免费含、
  插页为否决项"；localhost.run 仍仅营销页、无运营承诺表述。R3
  Tailscale Funnel 限制全部官方证实（仅 ts.net 域、仅 443/8443/
  10000、不可配置带宽限制、tailnet 控制面依赖、beta）。
- 影响：E1/E2/E3 无文档 blocker，E1 唯一前置门仍为 G0（supervisor
  授权执行切片与测量预算）；E2 新增执行前检查项（origin 对
  manifest 响应的 Cache-Control 现值）；E4 结构性限制确认（LB
  付费 + TTL 语义）；回滚预期按 A6 官方表述落档（resolver 上限
  300s、本地缓存可能更久）。
- 验证：tests/ops 164 通过（离线 uv，含 version 相关子集）、
  `git diff --check` 干净、新增行 secret/本地路径/VPS 细节/U+FFFD
  扫描 0 真实命中。证据：
  `docs/evidence/m14-204-cloudflare-preflight/README.md`。单
  local commit，不推送、不开 PR；supervisor 审查与 remote 发布
  在其后进行。

## M14-203 — Phase 3 公网多入口/Cloudflare 调研与决策矩阵（docs-only，零请求零变更）

- 背景：M14-202 H1 判定（慢在公网入站路径）关闭 Phase 2，Phase 3
  另立切片。本切片为纯调研与决策准备，零请求、零 DNS/云/VPS 变更、
  零 Phase 3 授权。
- 选项矩阵（延迟假设/可用性/安全/运维复杂度/成本/中国·移动可达/
  回滚/证据强度八维）：A Cloudflare 代理 DNS 前置现有 origin
  （低复杂度 $0、origin 零改动、证据强度高）；B Cloudflare Tunnel
  附加路径（源侧零入站端口，关键行为未核验=中）；C 多地域入口 +
  GeoDNS/健康检查（结构性受 DNS TTL 与客户端缓存制约=低–中）；D
  VPS 直连保持（对照臂与回滚基线，实测证据）。拒绝清单四类：ngrok
  免费版插页、serveo/localhost.run 类通用隧道、付费消费隧道/
  Tailscale Funnel 运营不匹配、家庭宽带端口暴露（永不实验）。
- 事实纪律：4 份官方文档在线核验（V1/V1a 代理 DNS 行为与限制页、V2 SSL
  Full (strict) 与 Origin CA 兼容、V3 默认缓存扩展名含 APK 不含
  JSON + Free 档 512MB 上限、V4 China Network 企业版+ICP+跨境
  延迟/可靠性官方表述）；其余 11 项关键事实全部标注假设并给出
  未来核验源；Origin CA 文档页抓取不可达，如实记录为在线核验
  不可用。
- 推荐顺序与门：E1 A 最小代理（G1：实验臂 p95 < 对照×0.7 且零
  失败）→ E2 缓存规则（G2：CF-Cache-Status=HIT + manifest
  staleness 决策；APK 默认可缓存，manifest JSON 需规则）→ E3
  Tunnel 可选（G3：零失败且开销 ≤1.5×）→ E4 多节点末位（G4：
  双 no-go + 成本批准前置）；D 恒为对照臂；任一 no-go 先收口
  落档再由 supervisor 定跳线或关线。
- 有界测量计划（待批准，未执行）：每臂 3 窗 × 8 样本、零重试、
  验证全保留、双臂合计 ≤48/轮硬停止、Phase 3 新账本（不复用
  Phase 1 轮内余量 7）；协议混杂沿 M14-202 §7 纪律；原始工件
  只进 gitignored `.verify/`。未来 DNS/Cloudflare/VPS 变更与生产
  manifest 请求均须 supervisor 显式批准 + 独立切片（README §7
  门禁表）。
- 验证：tests/ops 164 通过、version-sync 守卫 9 通过（离线 uv）、
  `git diff --check` 干净、新增行 secret/本地路径/VPS 细节/U+FFFD
  扫描 0 真实命中。证据：
  `docs/evidence/m14-203-phase3-ingress-research/README.md`。
  单 local commit，不推送、不开 PR；supervisor 审查与 remote
  发布在其后进行。

## M14-202 — Phase 1 Round B 干净执行收口与 H1 判定（docs-only，非代码，零新采样）

- Round B 执行事实（gitignored raw log 标记级审计核实）：M14-201
  制备脚本（SHA256 `6DDC9423…B90FAD2`，制备侧重算与 raw log 首行
  锚一致）静态门全过（`bash -n`、恰 1 处 curl 调用点、3×8=恰 24
  条执行路径、每 curl 恰 1 URL、零字面 `%s`、LF、零禁用命令）后由
  supervisor **恰执行 1 次**（零重试），UTC 窗
  `2026-09-30T22:52:12Z`–`22:52:39Z`，SSH `rc=0` 正常收尾
  （`END_ROUND_B` 锚在案，与 Round A 中断形态对照）；B1 idx=1 窗首
  canary 通过。审计：`SAMPLE_START`/`CURL_RC` = 24/24（`rc=0` × 24）、
  窗 3 始 3 终（各 8/8）、`CANARY_FAIL`/`ROUND_B_ABORTED` = 0。
- 样本 24/24 全过（`code=200`、`verify=0`、`ip=127.0.0.1`、
  `bytes=1392`、`ctype=application/json`、计时字段全非零）；失败/
  畸形/慢样本（>2500ms）均 **0**；两处温和离群（B2 idx1、B3 idx2）
  按零重试契约原样计入，由 p95/max 承载。
- 统计（nearest-rank，n=24，制备无关的本地重算与交接值逐项一致，
  单位 ms）：TTFB 26.783/35.793/51.281；TLS 段 26.362/35.350/
  50.815；握手后等待段 0.290/0.343/0.347；总时长 26.815/35.834/
  51.318（p50/p95/max）。
- 预算账：Round A 已耗 9（无效不退）+ Round B 干净 24 = **33/40**，
  余 7 未授权；辅助命令 `nginx -T`/`dig`/`s_time` 均 0（TLS 段远低
  于慢阈值，M14-200 §8.4 条件不满足，s_time 既有授权继续留置）。
- **决策矩阵结果 H1**（M14-199 §7 第一行逐门通过：本地 TTFB p95
  35.793 ≤ 300、TLS 段 p95 35.350 < 300、等待段 p95 0.343 < 300，
  对照 Phase 0 公网慢基线 p50 286.648/p95 5793.434/max 12283.814、
  慢窗 3/9）：**慢在公网入站路径，非 VPS 处理面**——跳过 Phase 2
  Nginx 调优，Phase 3（多入口/Cloudflare）评估另立切片。判定输入
  仅 Round B 24 样本（Round A 9 行永不参与）。
- 协议 caveat：本地 curl 协商 h2（`ver=2` 被动记录）vs Phase 0 公网
  恒 HTTP/1.1——差值含协议因素，不做 h2 因果结论；h2 强制参照组
  从未授权、未运行。
- 清理与脱敏：脚本经 stdin 管道投递，VPS 侧零文件写入、零服务/
  配置变更（未触碰 `/etc/nginx`），无需清理；raw log/脚本副本只留
  gitignored `.verify/`，VPS 细节/本地路径/凭据永不入库。本切片
  docs-only（证据 README + 两处台账）；验证：version-sync 守卫、
  `git diff --check`、新增行 secret/本地路径/U+FFFD 扫描 0 真实
  命中。证据：`docs/evidence/m14-202-phase1-round-b-closeout/README.md`。
  单 local commit，不推送、不开 PR；supervisor 审查与 remote 发布
  在其后进行。

## M14-200 — Phase 1 Round A 仪表缺陷事故落档与 Round B 修正任务书（docs-only，非代码，零新采样）

- Round A 事实（如实落档）：PR #288 合并且 main CI 5/5 后，supervisor
  **单次**启动 M14-199 Round A 脚本（gitignored
  `.verify/m14-199-phase1-vps-attribution/round-a/`）；`nginx -T`
  段恰 1 次、DNS 段恰 3 次 `dig` 已执行后进入采样窗；A1 窗 8 样本
  全执行、A2 窗至 idx 1 时 supervisor 检测到仪表缺陷**中断 SSH
  进程**（无重试，A3 未开始，`s_time` 未执行）。审计计数：
  `SAMPLE_START`=9、成功 manifest HTTPS 响应=9（A1 idx 1–8 + A2
  idx 1，全 `code=200`）、畸形格式行=27（18 行 `code=000` 为额外
  URL 失败尝试）、窗口标识解析失败 A1×8 / A2×1、窗 2 始 1 终。
- 根因（三重机制）：curl `-w` 格式串误用 printf 风格
  `win=%s idx=%s`（curl 只识别 `%{var}`，`%s` 字面输出）+ `"$win"`
  `"$i"` 作为位置参数被 curl 当**额外 URL**（产生非 HTTPS DNS 解析
  尝试，全部失败、零非预期 HTTP 请求发出）+ 单个 `-o /dev/null`
  仅作用于第一个 URL（manifest body 泄入会话 stdout）。与
  M14-199 §3.3 样板（shell 展开形态，本身正确）的偏离所致。
- **Round A 判定 instrumentation-invalid/incomplete：不计算
  H1/H2，9 行计时数据不构成有效窗集，永不作为归因证据引用**（仅
  预算消耗事实 9/40 与教训可引）；零配置/服务变更、无需清理、
  闭合命令清单被畸形仪表违反（意图命令全只读）。
- 预算核算（M14-199 ≤40/轮口径）：Round A 已耗 9（默认计划
  9/24）；Round B 任务书落档 supervisor 单独授权——**恰 24 个新
  干净 manifest 请求**（3 窗 × 8 样本 = 默认余量 15 + reserve 9，
  轮内总计 33 ≤ 40 硬上限；余 7 未授权、预算门拒绝），除此外零
  其他 manifest 请求；本文档为预算授权落档、非启动指令。
- Round B 契约：窗标识 B1/B2/B3、间隔 ≥1s、超时 15s、零重试、
  `-k`/`--insecure`/`--ssl-no-revoke` 禁止、`--resolve
  ndtool.cn:443:127.0.0.1` + `--noproxy '*'`（SNI/证书链验证全
  保留、`ip=127.0.0.1` 断言）；**修正 curl 形态强制**（`-w` 双引号
  shell 展开、格式串禁 `%s`、URL 恰 1 个且在 `-o /dev/null` 后、
  `sh -n` 预检、B1 idx 1 窗首 canary 失败即终止）；辅助命令默认零
  （`nginx -T` 1 次授权已耗且零变更故事实仍有效=0 次、`dig` ≤3
  已满=0 次、`s_time` 授权未耗默认 0 次、严格需要才单列精确次数）。
- 证据脱敏：`nginx -T` 完整输出/宿主面、manifest body、raw log
  原文、凭据、VPS 细节、本地绝对路径永不入库，仅审计计数与结论
  摘录入档。本切片 docs-only（证据 README + 两处台账，零代码
  变更）；验证：version-sync 守卫、`git diff --check`、新增行
  secret/本地路径/U+FFFD 扫描 0 真实命中。证据：
  `docs/evidence/m14-200-phase1-round-a-invalid/README.md`。单
  local commit 并推送远端分支；supervisor 审查与 remote 发布
  （PR 开合/合并/release 门禁）在其后进行。

## M14-199 — Phase 1 VPS 归因采样预算与任务书（docs-only，非代码，零采样）

- 新增 Phase 1（VPS 侧只读归因采样）的独立预算与 supervisor 任务书
  （`docs/evidence/m14-199-phase1-vps-attribution-budget/README.md`）：
  授权状态如实落档——Phase 0 `phase0_go` 已满足（M14-198 收口），
  但 `phase0_go` 只是必要条件，**本切片未授权、未执行任何 Phase 1
  样本**，执行待 supervisor 显式批准。
- Round A 预算（M14-181「每轮 ≤40」分轮口径推导）：默认计划 3 窗 ×
  8 样本 = **24 个 manifest 请求**、第 24 次完成后硬停止；reserve
  （第 25–40 次，上限 16 个）一律需 supervisor 另行单独授权，本切片
  授权 0 个。
- 只读命令清单闭合、采集顺序固定：`curl --resolve
  ndtool.cn:443:127.0.0.1 https://ndtool.cn/aios/download-manifest.json`
  本地终结采样（保留主机名/SNI 与证书验证；`-k`/`--insecure` 与
  `--ssl-no-revoke` 显式禁止、禁止裸 IP URL）；`openssl s_time
  -connect 127.0.0.1:443 -servername ndtool.cn` 握手计时（恰 1 次、
  `-time 3` 有界；s_time 不做证书链验证，结论不用于安全判定）；
  恰 1 次 `nginx -T` 事实收集（仅 AIOS/TLS/keepalive/HTTP2 相关结论
  摘录入库，整份宿主配置永不入库）；≤3 次 DNS 只读 A 记录对比（辅助
  证据）。计时字段/输出格式/时钟归一、失败与畸形样本零重试处理、
  证据脱敏规则、H1/H2 决策矩阵（本地快+公网慢 → H1 公网入站路径；
  本地慢 → H2 VPS 处理；混合/不完整；预算耗尽四分支）、只读零清理
  证明与非目标（零 Phase 2 配置变更、零 Nginx reload/restart、零
  frp/Docker/VPS 服务操作、零生产镜像滚动、零外部手机测试、零新增
  公网边缘采样）全部定式。
- 本切片 docs-only（证据 README + 两处台账，零代码变更）；验证：
  version-sync 与 R1 措辞守卫、`git diff --check`、新增行
  secret/本地绝对路径/U+FFFD 扫描 0 真实命中（自指性关键词除外）、
  `-k`/`--insecure` 仅出现于禁止语境、零「已执行采样」声明。证据：
  `docs/evidence/m14-199-phase1-vps-attribution-budget/README.md`。
  单 local commit 并推送远端分支；supervisor 审查与 remote 发布
  （PR 开合/合并/release 门禁）在其后进行。

## M14-198 — 公网边缘 Phase 0 第三日采样与决策收口（docs-only，非代码）

- 第三本地日期（2026-10-01）在 canonical checkout 以 main 既有工具
  执行 3 个 direct 窗 × 8 样本（plan 预检 8 请求 → 单次 execute；
  间隔 1s、超时 15s、恒 HTTP/1.1、无代理、无大资产；零重试零额外
  请求），三窗全 exit 0、零失败、零缺失 TTFB、零 `.reserve` 残留；
  采样前决策复核为 `phase0_inconclusive`（仅 2 日期 / 48 样本）。
- 收口决策（M14-186 决策门，只读复核）：**`phase0_go`**，reason
  `slow_window_frequency_ge_go_threshold`——恰 3 日期 × 3 窗 ×
  8 样本、总计 **72/72**（本日 24/24）零缺陷，慢窗 3/9≈33.3% ≥5%
  go 门限；TTFB（nearest-rank，全 direct）p50 286.648ms /
  p95 5793.434ms / max 12283.814ms，慢样本 10/72。**go 只是
  Phase 1 的必要条件，Phase 1 未启动**（VPS 侧采样仍需 supervisor
  显式批准与预算计划）。
- 诚实边界：三窗为同会话背靠背的清晨本地时段 direct 窗
  （约 01:58–02:03 +08:00），非日内分时段覆盖；统计口径描述性
  only（无 p99/无成功率门）；原始窗/聚合/决策 JSON 留 gitignored
  证据目录，仅摘要表 + 来源文件名入档。
- 本切片 docs-only（证据 README + 两处台账，零代码变更）；验证：
  version-sync 与 R1 措辞守卫、`git diff --check`、新增行
  secret/本地路径/U+FFFD 扫描 0 真实命中（自指性关键词除外）。
  证据：`docs/evidence/m14-198-phase0-third-date/README.md`。
  单 local commit 并推送远端分支；supervisor 审查与 remote 发布
  （PR 开合/合并/release 门禁）在其后进行。

## M14-195 — Harmony current-main 模拟器回归证据收口（docs-only，非代码）

- 回归事实（hmharness verification-only，基点 main `a62ae76` =
  PR #284 merge，时点 2026-09-30；落档基点 `6d9b106` = PR #285
  merge，两基点间零 Harmony 代码变更）：release 构建通过（exit 0，
  clean/assemble 双 success），unsigned HAP **235,176 字节**、SHA256
  `52143E0D972A2F65B0FDBE1A49CB70C97ACA29BBF0A2B7F41CC403A140A5584D`；
  仅作安装载体的 SDK debug 签名 HAP 271,774 字节、SHA256
  `609F058AA49AA376C7353BA410085412A5D0B1817E486209AE09680FEACBCAD4`
  （debug 签名 ≠ AGC 发布签名，不构成发布物）。
- 设备链路（Pura 90，HarmonyOS 6.1.1(24) Beta1 x86 模拟器，hdc
  `127.0.0.1:5555`，1320×2856）：安装 `com.ailearningos.app` 成功 →
  `EntryAbility` 启动成功 → hilog 首帧绘制完成
  （`NotifyCompleteFirstFrameDrawing`，pid 3201），采样窗口无崩溃。
- 公网默认回归：出厂默认服务地址 `https://ndtool.cn/aios/`（零配置
  改动）；匿名只读 GET health `ok` / version `0.1.0`；隐私模式/
  运维快照/审计日志匿名请求均 HTTP 401（预期拒绝）；Settings
  DownloadPane 显示 PWA 网页版可用、Harmony 原生待发布；全程零
  凭据、零写请求。
- AGC preflight（M14-194 工具首个 main 级真实验证）：默认契约
  exit 0（failures=[]、signing_configs=0、unsigned_boundary=true、
  仓库材料 0 命中；JSON `status` 字面值为
  `blocked_by_external_materials`，系材料状态描述非失败）；
  `--require-materials` 受控阻断 exit 2（三材料变量均 `not_set`，
  `repo_materials.count=0`）——fail-closed 契约不变。
- 本切片更正 hmharness 原报告两处与工件不符的概括：默认 preflight
  的 JSON status 字面值；DownloadPane 的 Android 原生行在截图与
  布局 dump 中均未出现（仅 `DownloadPane.ets` 源码级证据，无渲染级
  证据，不作已验证声明）。
- 本切片 docs-only：仅证据 README + 两处台账；验证：version-sync
  与 R1 措辞守卫、`git diff --check`、新增行 secret/本地路径/
  U+FFFD 扫描 0 真实命中（自指性关键词除外）。证据：
  `docs/evidence/m14-195-harmony-current-main-regression/README.md`。
  单 local commit 并推送远端分支；supervisor 审查与 remote 发布
  （PR 开合/合并/release 门禁）在其后进行。

## M14-194H — Harmony AGC signing-input preflight

- 新增只读 `agc_signing_preflight.py`：不访问 AGC、不调用签名工具、
  不构建/签名 HAP、不读设备；仅校验 Harmony 工程结构与显式 signing
  input 声明，并固定输出 `signing_performed=false`、
  `signed_hap_generated=false`、`agc_access=false`、
  `production_ready=false`。
- 新增 tracked canonical 声明
  `tools/harmony_release/agc_signing_inputs.json`：value-free 固定
  bundle/product/config、三个材料环境变量及后缀、三个凭据环境变量；
  严格 JSON 解析拒绝重复 key、非标准常量、未知形状和任何漂移。
  `--repo-root` 语义为 Git/仓库根；声明、build profile 与 app manifest
  均要求 lstat 常规文件并拒绝 symlink/reparse point。
- 行为契约：exit `0` = fake/仓库结构与已提供输入全部有效；exit `1` =
  结构、声明漂移或 present-but-invalid；exit `2` = 结构有效但必需外部
  输入缺席。材料仅做仓库外常规文件与后缀检查，不读字节；凭据仅查非空
  存在；JSON 不输出路径值、凭据值或 secret。
- 验证：TDD 先红（30 failed 缺模块）；聚焦 **36 passed**；完整
  Harmony release 套件 **725 passed / 1 skipped**；新 Python 文件
  ruff 全规则与 `F,E9`、compileall、fake-only CLI 冒烟、
  `git diff --check`、输出与 staged 新增行泄露扫描全部通过。证据：
  `docs/evidence/m14-194-agc-signing-preflight/README.md`。
- 边界：未使用真实 AGC 材料/凭据，未生成签名 HAP，未操作设备，未
  push、未开 PR；`production_ready=false` 不变。

## M14-194 — production monitor 对齐 Web gateway basePath

- 行为修复：`production_monitor.py` 的 Web 探测目标从 stale host 映射
  `127.0.0.1:3011` 改为 canonical gateway `127.0.0.1:3012`；新增
  `--web-base-path`，仅接受空串（root：`/`、`/login`）与精确 `/aios`
  （`/aios`、`/aios/login`），其他 basePath 在报告写入/采集前 fail-closed
  拒绝且不回显原值。root 仍是显式默认，不假设所有部署都挂载 `/aios`。
- 管道链路：`monitoring_pipeline.py` 的 monitor 固定 argv 追加
  `--web-base-path /aios`，报告 config 记录
  `monitor_web_base_path=/aios`；`command_identity` 与白名单测试逐 token
  锁定，root/缺失/尾斜杠形态一律拒绝，计划任务不再探测错误 root 目标。
- 组合语义：sidecar 语音来源只替换 FunASR/CosyVoice endpoints，Web
  endpoints 保留当前 basePath 形态；`--only` 在所选 basePath 画像内过滤；
  生成后的目标仍经 `validate_target_url` / sidecar 专用校验。
- 验证：聚焦 monitor/pipeline/M14-27/tests-ops **557 passed**；ruff、
  compileall、`git diff --check`、新增行 secret 扫描与 U+FFFD 扫描通过。
  本轮只做合成测试与静态验证，零真实 production execute、零 Docker/HTTP
  mutation、零调度改动；`production_ready=false` 不变。证据：
  `docs/evidence/m14-194-production-monitor-basepath/README.md`。

## M14-193 — 生产滚动与公开 basePath 验收证据（docs-only，非代码）

- 运行时锚点：build base `50bd66a`；API
  `aios/api:m14-193-production`（digest `73dca646…a8dae`），Web
  `aios/web:m14-193-production`（digest `f1131e62…767f`）。Web 构建
  绑定 `https://ndtool.cn/aios` 与 `/aios` basePath；API 然后 Web 各自
  仅以 `--no-build --no-deps` recreate，其他服务 untouched。
- 切换前保护：production preflight **5/5 pass**（report SHA256
  `C99CC6A2…A1CB`）；pre-cutover backup 覆盖 **30 tables / 4 files**
  （manifest SHA256 `381C4987…12EC`），env 备份 SHA256
  `7A8561A6…BA09`。一次失败的宿主备份尝试未触碰数据；成功备份才是
  采纳的 pre-cutover backup。
- 验收：local API/Web 与 public `/aios`、health、download、manifest
  路路全部 **200**；公共 edge **5/6 pass**，唯一 fail 是无真实
  credentials file 下的 api-cookie fail-closed 边界。APK
  `/android/ai-learning-os-0.1.0-release-signed.apk` size `8029570`、
  SHA256 `1246C3EF…634d`；manifest 位于宿主根 `/android/...`。
- 浏览器：desktop home、mobile home、mobile download 均 HTTP 200、
  visible、截图非空、0 page error / request failure / unexpected console
  error / overflow；mobile-home 恰有 2 条预期匿名 401。口径为 Playwright
  mobile emulation，不是物理手机人工验收。
- 监控：initial full monitor 的 2 critical 来自 hardcoded root routes；
  API-only 复核 **26 ok / 0 warn / 0 critical**。M14-194 PR #283 merge
  `4993ffc` 后，14:44:01Z 全量 **34 ok / 0 warn / 0 critical**、
  `monitoring_ready=true`。回滚锚为 API `m14-124-production`、Web
  `m14-179-public-download-production`，仍仅 recreate api/web。
- 本切片零 production/Docker/HTTP/调度操作，tracked 文档不包含 env、
  compose、数据库、上传对象或 APK 原文；验证为 docs 守卫
  **2 passed**、`git diff --check` 通过、新增行 secret/本地绝对路径/
  U+FFFD 扫描 **0 命中**。证据：
  `docs/evidence/m14-193-production-rollout-evidence/README.md`。
  原始 authoring 基于 main `4993ffc`（PR #283 merge）的单 local docs
  commit；发布前分支已与当前 main `a62ae76`（PR #284 merge）合并，
  合并不改变 docs-only 边界；supervisor 审查与 remote 发布
  （push/PR/合并）在其后进行。

## M14-191 — Harmony 默认服务地址切换为公网 ndtool.cn

- 行为变更：Harmony `DEFAULT_API_BASE_URL` 从
  `http://127.0.0.1:8000` 改为 `https://ndtool.cn/aios/`；本地开发
  或 LAN 服务继续通过 Settings 覆盖，偏好校验、`put`/`flush` 与
  URL policy fail-closed 边界不变。
- 测试契约：新增 `test_harmony_default_url.py` 钉住 fresh 默认值、
  Settings 初始值/placeholder、http 本地与 https 公网 URL policy、
  以及 DownloadPane 从 active base 推导 `/download` 的规则；
  `test_backend_smoke.py` 默认 fixture 和结构化 TextInput 断言同步
  公网地址。
- 验证：rebase 到 `origin/main` `ff25550` 后重跑；新源码契约
  **6 passed**，新契约 + backend smoke **77 passed**，完整 Harmony release
  套件 **689 passed / 1 skipped**；ruff（新文件全规则、修改文件
  `E4,E7,E9,F`）与 compileall 通过；clean release build 成功，unsigned
  HAP size=235176、SHA256=
  `ADB44A1C…DC985`。
- 模拟器闭环（仅 `127.0.0.1:5555`）：fresh install 首启 Home 显示
  公网默认，`/health` 为 `status: ok  service: ai-learning-os-api`、
  版本 `0.1.0`，受保护端点 401；Settings TextInput/hint 均为公网默认，
  DownloadPane 显示 `https://ndtool.cn/aios/download`；真实 UI 保存
  `http://127.0.0.1:8000/` 后冷重启仍持久化；最终 force-stop + uninstall，
  bundle 全量列表 0 匹配。证据：
  `docs/evidence/m14-191-harmony-public-default-url/README.md`。
  单 local commit，不 push、不开 PR；`production_ready=false` 不变。

## M14-190 — current-main 发布证据刷新（证据刷新切片）

- 背景：M14-185 代码绑定门绑定 `8d52f00`，其后 `8d52f00..ffd74cf` 为
  13 commits，含 Phase 0 工具/测试、web 运行时/测试与 Harmony release
  工具/测试变更，非 docs-only；两门必须在 current main 重新绑定。区间内
  `services/api/app/`、API requirements 与 alembic 零变更。
- ci-main：run **36655040106**（run_number 696，push@main，`ffd74cf`，
  5/5 success，五 job 契约精确匹配）raw runs/jobs 归档 + stderr 空捕获；
  canonical `ci-main.json` 1378 bytes，SHA256 `cca4fe43…4a0a`。
- release-check：干净 `ffd74cf` tracked tree 上从零 venv/npm 环境 full 重跑，
  **all_green 10/10**；pytest **5631 passed / 36 skipped / 1 warning，
  323.37s**，migration `0027_audit_chain`，voice local 17324 bytes，
  e2e 5 步 1192 ms。canonical 2488 bytes，SHA256 `13374e09…ba7e`。
- provider-smoke / long-soak / production-state 零重跑、零生产接触。provider
  聚合同哈希复用 `d589181e…a761`；原始输入目录当前缺失，本轮以 M14-185
  canonical + SHA256SUMS + indexed input verification log 追溯，不声称重读
  原始输入。long-soak 同哈希 `d939c652…56ec`，窗口 2026-09-22→23 且早于
  生产切换。六个 production-state 源完整 SHA256 MATCH 后原样 staging。
- evidence-cockpit：**cockpit_ready=true、cockpit_blockers=[]、
  required_not_staged=[]、pass=9/missing=2**；ci-main/release-check 均
  stale=current；staged 10/10 byte-identical。**readiness.release_ready=false
  / production_ready=false 不变**：required human-only `release-approval`
  未发生，optional `turn-tls` 未 stage。
- 验证：聚焦九套件 **444 passed, 1 warning in 9.19s**；evidence 脚本 ruff
  全过；contract 断言 **95 checks** 全过；canonical secret 扫描与 tracked
  新增行 secret/本地路径/U+FFFD 扫描 0 命中；`git diff --check` 干净。
  证据：`docs/evidence/m14-190-current-main-release-evidence/README.md`
  （唯一入库证据文件；canonical gitignored 于 worktree
  `.verify/artifacts/m14-190-current-main-release-evidence/`）。单 local
  commit，不 push、不开 PR。
## M14-187 — Harmony auth smoke 驱动器 locator 缺陷修复 + current-main 模拟器回归（Round 2）

- 背景：前一线程 attempt 1 真跑 12 stage = 4 ok / 1 failure / 7
  not_run——`settings_ui` 5 次 `settings_input_mismatch`。诊断闭环
  （diag attempt 2 五步布局）：产品 Settings 链路正常，缺陷在驱动器
  `tools/harmony_release/auth_smoke.py::find_url_input()`——旧实现
  按「最长 URL 文本」启发式选节点且不检查类型，M14-174H 后设置 Tab
  中 DownloadPane 只读 `Text('服务地址: ${baseUrl}')` 恒比 TextInput
  内容长，抢占输入定位，击键落在 Text 上，输入框保持旧值。
- 修复（只修测试工具，零生产 ETS/UI 改动）：`find_url_input` 改为
  **严格 typed 定位**——优先选 `type=="TextInput"` 且 text 含 URL 的
  第一个节点（只读 Text 无论多长永不入选）；兼容 fallback：无 URL
  TextInput 时取树序第一个 TextInput（空输入场景；URL 字段是设置
  面板最顶 TextInput，M14-84 真实 dump 实证）。两个调用点改用
  `layout_typed()` 三元组流。`backend_smoke.py` 核查后无同缺陷
  （`find_input_node` 本就严格 type==TextInput），零改动。
- 回归单测 +4（不弱化断言）：更长只读 Text 并存时选 TextInput
  （直接复现 attempt 1 缺陷布局）、无 typed TextInput 返回 None、
  空输入 fallback 树序第一个 TextInput、URL Text 出现在 TextInput
  之后不抢占。
- attempt 3（预执行基础设施失败，如实归档）：系统 python 缺
  sqlalchemy → `server_start_failed`，0 stage 执行；launcher 后端为
  进程内 import，控制解释器的受支持方式即调用 python 本身，按
  AGENTS.md 改用仓库规范 `.venv` 解释器重跑（非代码 workaround）。
- attempt 3b（真跑，验收达成）：**12 stage = 11 ok + 恰 1 not_run**
  （`auth_off_local`，reason=`auth_phase_skip`）；failure/request/
  toolchain/warnings 全 0；`cleanup_attempted=true`、`uninstall` ok。
  `settings_ui` 从 5×mismatch failure → 一次通过。HAP 复用已构建
  产物并复核 size=235172、SHA256=4DA92E1F…7615AF4B 精确 MATCH。
- 验证（真实执行）：聚焦新测试 4/4；`pytest tests/harmony_release`
  **683 passed / 1 skipped**（较 679 基线恰 +4）；mock 契约
  **85/85**；ruff 修改文件 E4,E7,E9,F 全过 + 全规则基线对照
  221→220 零新增；compileall 通过。
- 清理：backend 进程停/端口释放/无 python 残留；`bm dump -a`
  65 bundle 中 ailearningos 零匹配（卸载闭环）；Pura 90 在线保留。
  诚实边界：unsigned + simulator + loopback，`production_ready=false`
  不变；签名/AGC 材料缺失硬阻塞不变；attempt 1/3 证据原样保留未
  被 3b 覆盖。证据：
  `docs/evidence/m14-187-harmony-current-main-regression/README.md`
  （唯一入库证据文件；原始工件 gitignored 于 worktree
  `.verify/m14-187-harmony-current-main-regression/`）。单 local
  commit，不 push、不开 PR。

## M14-186 — Phase 0 完成度与 go/no-go 决策门（只读本地工具切片）

- 背景：M14-181 设计的 Phase 0 只有采样编排器（M14-182）没有收口
  判定工具——Phase 1 采样是否可授权缺乏可复核的机械判据。本切片交付
  `tools/ops/public_edge_phase0_decision.py`：读取既有证据目录中的
  `phase0-window-*.json` 窗报告（聚合报告跳过、`.reserve` 忽略），
  **零网络请求、零探针执行、零子进程**，输出确定性 JSON 决策。
- 完成度检查：恰 3 本地日期 × 每日恰 3 窗 × 每窗恰 8 样本（= 每日
  24、总计 72）且逐日 ≤24、总计 ≤72；数量不足 = incomplete，窗数/
  日期数超计划或预算越界 = violation——都落 `phase0_inconclusive`
  绝不 go。质量检查：零畸形（复用 M14-182 `parse_window_report` 域
  校验，bool/NaN/inf 拒绝）、零失败样本、零缺失 TTFB；分布成型 =
  成功 TTFB 样本 ≥24。
- 决策规则（M14-181 §3，thresholds 常量 CLI 不可覆写）：`phase0_go`
  ⇔ 完整 ∧ 零缺陷 ∧ 分布成型 ∧ 慢窗频率 ≥5%；`phase0_no_go_close`
  ⇔ 完整 ∧ 零失败/零缺失 ∧ 慢窗频率 <1% ∧ TTFB p95 ≤2500ms；两者
  之间或任何数据缺陷 = `phase0_inconclusive` + 显式 reason codes
  （固定词表，逐文件/逐项展开）。`phase1_sampling_authorized` 恒等于
  go。统计口径继承 M14-181 诚实边界：nearest-rank p50/p95/max +
  慢样本/慢窗（TTFB > 2500ms）频率，**不设 p99 / 99.5% 成功率门**
  （键域恒不存在）；完成数据恰 9 窗时慢窗频率量化为 0% 或 ≥11.1%，
  [1%,5%) 中间带经文件不可达——纯函数 `decide()` 独立单元测试钉住。
- 输出：默认 stdout 单个可解析 JSON 文档（信息行走 stderr），报告含
  schema/generated_at/输入文件名/counts/metrics/thresholds/completion
  checks/decision/reason codes/honest boundaries；`--output` 按
  M14-182 同款碰撞保护原子落盘（O_EXCL `.reserve` 预约，已有报告/
  残留预约拒绝，写出失败保留预约，成功释放）。缺目录 = 可判定的
  inconclusive（`evidence_directory_missing`）而非运行错误。
- 验证（真实执行，零网络）：聚焦新套件 **24 passed**（TDD 先红后绿，
  全 fake 文件：单日两窗 fixture 不完整形态/完整 go/完整 no-go/中间带纯函数/畸形/
  预算越界/重复窗/跨午夜窗/碰撞/CLI help/socket 拆除零网络/确定性/
  输出卫生）；全量 `tests/ops` **164 passed**（零回归）；ruff/compileall 干净；
  CLI 冒烟（gitignored fake 证据）exit 0 且决策 inconclusive 不授权；
  `git diff --check` 干净；新增行 secret/本地路径/U+FFFD 扫描 0 命中。
- 诚实声明：实现收口时点 canonical 证据已含 supervisor 执行的**真实
  Phase 0 数据：6 个完成窗 / 48 个样本、恰两个本地日期**（2026-09-29
  三窗 24 样本 0 失败 0 缺失 0 慢样本；2026-09-30 三窗 24 样本
  0 失败 0 缺失 6 慢样本、TTFB p95 5146.616ms；overall 48/72、
  0 失败 0 缺失、p95 5044.404ms；最新聚合
  `phase0-aggregate-20260930-025412.json`）——不完整（2 日期 <3 且
  48/72），本工具对这组证据必报 `phase0_inconclusive` 且不授权
  Phase 1（本切片对该目录做过一次只读复核，实测一致：另见 6 慢样本
  集中于 1 个慢窗、p50 309.668ms、max 5793.434ms）；`phase0_go`
  只是 Phase 1 的必要条件（仍需 supervisor 批准与预算计划）。
- 证据：docs/evidence/m14-186-phase0-decision-gate/README.md（唯一
  入库证据文件；冒烟 fake 工件 gitignored 于 worktree
  `.verify/m14-186-phase0-decision-gate/`）。单 local commit，不
  push、不开 PR；零生产/VPS/Nginx/frp/Docker/语音操作，零 secrets
  接触，`production_ready=false` 不变。

## M14-185 — current-main 发布证据刷新（证据刷新切片）

- 背景：M14-152 的代码绑定门证据绑定执行基点 `7438227`，其后
  `7438227..8d52f00` 区间 = **101 commits**（PR #240–#275，m14-153 至
  m14-184 各切片全部合并）——含真实运行时代码与测试面
  `services/api/tests/` 11 文件 **+6159/−2**（public-edge/web-gateway/
  frpc/healthcheck 九个新套件），按既有刷新契约在当前 main `8d52f00`
  （PR #275 merge）上**真实重执行** ci-main 与 release-check 两门；
  绝不复用 M14-152 的 run 36219558569 或其 release-check 产物。区间
  关键不变量：`services/api/app/` 全树 + requirements + alembic 零
  变更（evaluator/编排器合同与 M14-152 时点逐字节一致）。
- ci-main：GitHub Actions run **36570439902**（run_number 686，
  push@main，created 2026-09-29T12:47:02Z）raw 双查询（runs?head_sha
  + jobs）直连归档 + 断言驱动程序化派生 canonical `ci-main.json`
  （1324 bytes）：runs total_count=1 恰该 run、jobs **5/5 success**、
  五 job 名集合与 M14-116 起契约精确匹配、每 job head_sha==8d52f00。
- release-check：worktree 从零环境（uv venv CPython 3.12.14 + uv pip
  install requirements{-dev,} + npm ci 411 packages）隔离 full 重跑
  `release-check-isolated`（前置核验 HEAD==8d52f00 且 tracked-clean）：
  **all_green 10/10**——pytest **5631 passed / 36 skipped**（302.10s；
  较 M14-152 的 5121/33 恰 **+510/+3**，净增 collected 513 = 9 个新
  测试文件 511 + 2 个修改文件净增 2 的精确对账）、migration head
  `0027_audit_chain` 不变、backup tables:30 files:1、voice local
  17324 bytes、license 15/ok/7/6、e2e 5 步 1970ms。
- provider-smoke / long-soak 零重跑、零生产接触：哈希锁定只读复用
  （provider-smoke `d589181e…` 20260926T0106 聚合三输入三失败 attempt
  逐份核验；long-soak `d939c652…` 同哈希链）。provider-smoke 复用
  有效性 = 区间零 provider 执行三支柱（app 树零变更 + 区间 16 个 PR
  无 provider 生命周期变更 + M14-179 web-only 重建零 provider 接触）；
  **聚合时点证据龄约 3 天 14 小时，如实披露不伪称新鲜**。
- evidence-cockpit 聚合（10 gate sources + anchor companion +
  declared-head flag）：**cockpit_ready=true、blockers=[]、
  required_not_staged=[]、exit 0**；evaluator pass=9 / missing=2
  （not_pass_required 恰 [release-approval] human-only、
  not_pass_optional 恰 [turn-tls]）；**release_ready=false /
  production_ready=false 不变**；ci-main stale=current（embedded）、
  release-check stale=current（flag）；staged 10 文件 10/10
  IDENTICAL（内建 + 外部复核）、production-state 六源完整 sha256
  staging 前复核 6/6 MATCH。
- 验证：聚焦九套件 **444 passed**（与 M14-152 恰同——九套件区间零
  变更实证）；ruff check services/api 全过（tracked Python 零改动
  基线复核）；契约断言 **38 项全过**；秘密扫描 canonical 26 文件
  **0 命中**；git diff --check 干净 + 新增行 secret/本地路径/U+FFFD
  扫描 0 命中。
- 证据：docs/evidence/m14-185-current-main-release-evidence/README.md
  （唯一入库证据文件；canonical 原始证据 gitignored 于 worktree
  `.verify/artifacts/m14-185-current-main-release-evidence/`，
  SHA256SUMS 索引 29 文件）。单 local commit，不 push、不开 PR；
  零生产/VPS/Nginx/frp/Docker/语音操作。

## M14-184 — Phase 0 编排器探针子进程超时派生（缺陷修复切片）

- 背景：supervisor 审查在真实 Phase 0 运行前发现 M14-182 缺陷——
  `RealProbeInvoker` 外层 subprocess 兜底超时是固定 `120s`，但探针一次
  合法运行的最坏墙钟耗时 = 启动 `curl --version`（≤30s，探针启动必跑）
  + samples × (timeout + 探针 `SUBPROCESS_GRACE_S=10`) + (samples−1) ×
  interval 睡眠：默认窗（8 样本 × 15s、interval 1s）= **237s 已超
  120**；interval=60 上限窗 = **650s 超 300**——固定值会在合法慢窗上
  误杀探针进程，把仍在合法运行的探针当成工具失败处理。
- 修复：删除固定常量，改为**窗计划派生**的 fail-safe 上界
  `probe_subprocess_timeout_s(plan)` = 30（version）+ samples×(timeout+10)
  + (samples−1)×interval + 30（本工具启动/落盘/复检余量）；其中
  `SUBPROCESS_GRACE_S` 直接引用探针模块实码定义，version 30s 对齐探针
  内联值。默认窗上界 267s、interval=60 窗 680s。该上界只兜底"绝不
  误杀合法运行"，不是调度承诺——请求级超时仍由探针内部强制。
- 回归覆盖：新增两个聚焦测试（默认界与 interval=60 上限界），断言
  传给 invoker 的外层超时 ≥ 探针合法最坏耗时（237/650）且逐字钉住
  派生值（267.0/680.0）；`FakeProbeInvoker` 增加超时记录。聚焦
  **39 passed**、全量 tests/ops **140 passed**；ruff/compileall 干净。
- 边界（如实）：**零网络请求、零真实采样、零生产操作**——行为证据
  全部来自 fake ProbeInvoker 契约测试；真实 transport 行为仍以
  M14-180 落档证据为参照。
- 证据：docs/evidence/m14-182-public-edge-phase0-baseline/README.md
  契约表新增"外层子进程超时"行；tools/ops/README.md M14-182 章节同步。
  PR 创建即止；supervisor 审查与 remote 发布在其后进行。

## M14-182 — 公网边缘 Phase 0 基线采样编排器（ops 工具切片）

- 背景：M14-181 设计定版四阶段计划；本切片落地 Phase 0 的执行工具
  ——**零真实采样、零网络请求、零生产操作**（plan/execute/aggregate
  均未真实运行；supervisor 反馈七项修正全部落地）。
- 工具：新增 `tools/ops/public_edge_phase0_baseline.py`，编排（不重复
  实现）M14-180 探针完成单窗采样：plan 默认零请求；execute 需
  `--execute` + 逐字符精确短语 `EXECUTE PUBLIC EDGE PHASE0 WINDOW`；
  每窗 manifest 样本默认且上限 8、interval ≥1s、timeout ≤15s、恒
  HTTP/1.1、零重试、绝不 `--large-asset-*`（APK 独立预算路径）与
  `--ssl-no-revoke`；预算门**总 ≤72 且同本地日期 ≤24**（直连+代理
  合计，按样本 started_at 本地日期入账），历史窗报告逐字段域校验
  （bool 冒充数值与 NaN/±inf 一律畸形拒绝，零探针调用）；缺目录
  双语义（plan/execute=零历史合法起点，aggregate 拒绝不编造空聚合）；
  输出碰撞保护（`O_CREAT|O_EXCL` 独占预约 `.reserve`，已有报告/预约
  残留零请求拒绝，**失败保留预约**同路径不可复用，成功释放，stamp
  微秒级）；aggregate 只读描述性统计（样本数/失败数/慢窗 TTFB>2500ms
  频率/p50/p95/max，nearest-rank 单一事实源 = monitoring_history；
  overall + direct/proxy + 本地日期分组；**不设 p99/99.5% 成功率门**，
  键域不存在且 note 显式声明）。
- 测试：`tests/ops/test_public_edge_phase0_baseline.py` **37 项**（fake
  ProbeInvoker 零网络）：plan/错短语/预算越界/畸形历史/数值域全部零
  探针调用、成功 execute argv 域、reserve 碰撞保护四象限、缺目录双
  语义、聚合数学 + 递归无门键断言、CLI help 四必需选项、输出卫生；
  全量 `tests/ops` **138 passed**；ruff/compileall 干净；CI 由
  release-tools job 继续把关（tools/ops compileall + pytest tests/ops）。
- 文档：`tools/ops/README.md` 新增 M14-182 章节；
  `docs/evidence/m14-182-public-edge-phase0-baseline/README.md`（本切片
  验证 + Phase 0 真实运行后的证据落档模板：原始窗/聚合报告永不入库，
  仅描述性摘要与预算消耗结论回填）。
- 边界（如实）：真实 transport 行为未在本切片验证（以 M14-180 落档
  证据为参照）；无调度（节奏人工保证）；预算账依赖窗报告可入账
  （写出失败的窗保留预约、人工核查、如实入档）；本地日期按操作者
  本机时区归账。
- 证据：`docs/evidence/m14-182-public-edge-phase0-baseline/README.md`
  （唯一入库证据文件）。PR 创建即止；合并决策归 supervisor 审查
  （supervisor 审查与 remote 发布在其后进行）。

## M14-183 — Harmony current-main 回归证据收口（docs-only）

- 背景：M14-180（Harmony current-main 回归）已在原始 worktree 执行
  完毕并落档 gitignored 工件，但证据尚未入库收口。本切片把该时点
  证据如实落档，**零重跑、零设备操作、零网络请求**。
- 基点：原始执行基点 `3844162`（PR #270 merge）；docs 落档分支
  `harmony/m14-183-current-main-regression-evidence` 基于 main
  `7b1e683`（PR #272 merge，fetch 后复核一致）。两基点间 diff 仅
  ops 探针工具、CI 工作流与 docs——**零 Harmony 应用/工具代码
  变更**；但本切片**不声称**在当前头部做过任何运行时重跑。
- 已执行时点证据（引用 gitignored 工件文件名与事实）：release
  构建 exit 0，unsigned HAP 235,172 字节，SHA256
  `EC058A607726A8EBC83A48167E2B73AB59D3F6A7348F9857AE8D9F6743BA23B1`；
  聚焦 release 测试 679 passed / 1 skipped；mock 契约 85/85；
  公共只读 preflight 6/6（health/auth_status/version 200，
  privacy/ops_snapshot/audit 401）。
- install gate 受控失败（fail-closed，如设计）：恰一个
  `install_output_error`，detail `{signature: "no signature file"}`；
  `verified_installed=null`、`mutation_performed=false`、cleanup
  `not_required`。装后运行时/UI 证据**保持未运行**——本切片不作
  任何已验证设备回归的声明；签名 debug identity 或 AGC 发布材料
  缺失仍是硬阻塞。
- 证据：
  `docs/evidence/m14-183-harmony-current-main-regression/README.md`
  （唯一入库文件；docs-only，无代码变更）。supervisor 审查与
  remote 发布（push/PR/合并）在其后进行。

## M14-181 — 公网边缘优化设计（design-only 切片）

- 背景：M14-180 探针把 M14-179 的两个"未采纳"现象结构化——慢窗口
  TTFB 5.1-10.2s 分解为 TLS 握手段 2.36-6.16s + 握手后等待段
  2.55-4.83s（DNS/TCP 正常、同 IP 同 sha），APK 单次下载超时在带宽。
  本切片把观测转化为决策框架，**零生产操作、零新增公网请求**。
- 产出：`docs/evidence/m14-181-public-edge-optimization-design/README.md`
  ——事实（F1-F9，全部引用 M14-180 落档证据）与假设（H1-H5，全部
  未证明）严格分离；六选项比较（受控基线采样 / VPS 侧参照采样 /
  Cloudflare·近旁 CDN / Nginx TLS·session·keepalive 调优 / 公共静态
  资产缓存 / DNS·边缘路径变化）逐项给出机制、成本/风险与判定；
  四阶段计划（Phase 0 基线采样 → Phase 1 VPS 参照归因（**采样在
  Phase 0 go 之后启动，只读配置/事实收集可提前**）→ Phase 2 Nginx
  调优（首个配置变更阶段）→ Phase 3 结构性备选）配显式 go/no-go
  门、分阶段请求预算（**Phase 0 总 ≤72 且每日 ≤24 manifest 请求
  （直连+代理合计）；后续单轮 A/B/配置验证每轮 ≤40；APK ≤2/阶段
  独立路径与 60s 独立超时**）、SLO 提案阈值与统计口径（Phase 0
  **明确描述性**：p50/p95、max、失败计数、慢窗口频率——p99 ≤2.5s
  与成功率 ≥99.5% 仅作为**未来稳态 SLO 提案**保留，门禁化前提是
  统计充分样本量或生产遥测，提案值归 supervisor 批准）、回滚
  触发器与证据工件；生产变更前置证明六条 + 确切配置面清单（VPS
  宿主 server 块=仓库外、边缘 location 片段=仓库内模板、DNS/CDN=
  独立项）；VPS 本地终结采样以 `curl --resolve ndtool.cn:443:127.0.0.1
  https://ndtool.cn/...`（保留 SNI 与证书验证，**绝不 `-k`**）与
  `openssl s_time -servername` 为精确模式。
- 关键设计立场：manifest `no-store`（M14-176 契约）与 APK
  `max-age=3600` 是有意设计而非待修缺陷——缓存调优列为低优先级
  产品选项；结构性选项（Cloudflare/多入口）仅在 Nginx 调优无效后
  单独立项。
- 边界（如实）：样本量极小（≤9 直连样本、单日时点），SLO 阈值是
  提案不是结论；H1/H2 归因全部未证明；Phase 1 起的一切 VPS/配置
  操作归 supervisor 执行；HTTP/2 维度本机不可验证。
- 证据：`docs/evidence/m14-181-public-edge-optimization-design/README.md`
  （唯一入库文件；docs/design-only，无代码变更）。PR 创建即止；
  合并决策归 supervisor 审查（supervisor 审查与 remote 发布在其后
  进行）。

## M14-180 — 公网边缘稳定性探针（只读诊断工具 + 时点探测证据）

- 背景：M14-179 最终公共浏览器验收全绿，但更早经系统代理的本地探针
  出现过瞬态 HTTP/2 / MIME 资源错误、公共 manifest 水合可超 5 秒
  （§6，当时"未采纳"细节丢失）。本切片把每一次尝试的事实结构化。
- 工具：新增 `tools/ops/public_edge_stability_probe.py`（curl 子进程
  传输；只读 GET、零重试、样本/间隔/超时三重有界、大资产至多下载一次、
  URL 与代理入口 fail-closed 校验、HTTP 版本能力门——本机 curl 无
  HTTP2 特性时 h2 请求采样前 exit 2、`--ssl-no-revoke` 显式诊断模式、
  **累计计时→相减派生阶段时长（dns/tcp/tls/server_wait，乱序
  fail-closed）**、**非零退出部分传输字节记账（size/sha/body_complete，
  失败类别仍以传输错误为准）**、**curl 版本行不可识别 fail-closed
  （exit 2 零请求）**、报告白名单脱敏原子写）+ `tests/ops/`
  fake-subprocess 测试套件（**96 passed**，零外部网络；ruff /
  compileall 干净）；`.github/workflows/ci.yml` release-tools job 纳入
  本工具的 compileall + pytest（CI 门禁）。
- 真实时点探测（2026-09-29，对公网边缘总请求 15 次，报告在
  gitignored `.verify/`）：直连 manifest 9 样本 + 代理 5 样本
  **全部 200/HTTP1.1/1392B/SHA256 与发布值一致/application/json**；
  **核心发现（派生阶段口径）**：run2 直连 TTFB 5.1-10.2s 分解为
  **TLS 握手段 2.36-6.16s + 握手后等待段 2.55-4.83s**（DNS/TCP 正常，
  同 IP 同 sha，与两分钟前相差约一个数量级，瞬态）；代理路径本次零
  失败但全程 HTTP/1.1，不具备复现 HTTP/2 瞬态错误的传输条件；APK
  单次校验下载 15s 超时未完成（记 timeout、未重试，checksum 未在本
  切片闭环——引用 M14-179 已落档复核值）。
- 修正记录（supervisor review）：初版把累计 time_appconnect 误标为
  TLS 段——工具改为相减派生后，既有 `.verify` 报告用原始累计值原地
  重算（零新公网请求），重算揭示等待段同为慢段大头。
- 边界（如实）：全部为时点证据；HTTP/2 真实采样因本机两套 curl 构建
  均无 HTTP2 特性而缺失（能力门 exit 2 实证）；TLS/等待段慢只定位到
  阶段未定根因；`--ssl-no-revoke` 真实诊断效果未验证；run1 APK 部分
  body 字节数未被 v1 工具记录（如实保留，不回填）。
- 证据：`docs/evidence/m14-180-public-edge-stability-probe/README.md`
  （唯一入库证据文件）。PR 创建即止；合并决策归 supervisor 审查
  （supervisor 审查与 remote 发布在其后进行）。

## M14-179 — 公开 /download 页生产滚动与公共浏览器验收证据（docs-only，非代码）

- 背景：M14-179 噪音修复（PR #269）合入后，supervisor 完成生产
  Web-only 滚动、公共工件全新下载复核与公共浏览器验收；本切片只把
  事实落档（零代码、零生产操作）。
- 生产滚动：新镜像 `aios/web:m14-179-public-download-production`
  （digest `sha256:9650fa57…baaa5`），Web-only recreate 成功于
  `2026-09-29T02:35:40Z`，容器 `e55de8fcb409…` `running|healthy`；
  API 保持 `aios/api:m14-124-production` 未动，DB/Redis/MinIO/LiveKit/
  SearXNG/frp/voice/proxy/gateway 全部未重启；变更前仅备份 env 并只改
  `AIOS_WEB_IMAGE_TAG`；回滚锚 `aios/web:m14-164-public-pwa-production`。
- 验收（直连 Chrome `--no-proxy-server` 全新配置文件，桌面 1366×768
  + 移动仿真 390×844，两视口一致）：manifest 请求恰 1、匿名 auth/me
  **0**、宿主根 favicon **0**（两处噪音源消除）、basePath favicon
  200、Android 卡 available 且恰一个下载链接
  `/android/ai-learning-os-0.1.0-release-signed.apk`、console/page/
  资源错误全 0、无横向溢出、截图非空白——**M14-178 记录的「生产
  Web 包滞后」blocker 就此闭环**。生产验收时**全新下载公网 manifest/
  APK 并重算**：1392 bytes / SHA256 `1e2ebb33…`、8029570 bytes /
  SHA256 `1246c3ef…`，与 M14-177 发布值逐字段一致（独立下载复核
  闭环，非引用旧值；本 docs-only 落档切片不重复执行下载）。
- 边界（如实）：两次更早的系统代理本地探针出现瞬态 HTTP/2/MIME
  资源错误，未采纳；公共 manifest 水合可超 5 秒，最终探针等 Android
  卡 available 后采数；这是浏览器仿真验收，**非 Android/Harmony 真机
  安装冒烟**；生产观察均为时点证据。
- 回滚 = 还原本 commit。证据：
  `docs/evidence/m14-179-production-rollout-evidence/README.md`
  （唯一入库证据文件）。PR 创建即止；合并决策归 supervisor 审查
  （supervisor 审查与 remote 发布在其后进行）。

## M14-179 — 公开 /download 页浏览器噪音源消除（favicon 404 + 匿名 auth/me 401）

- 背景：M14-178 真浏览器验收把两项 console/网络错误判为「已识别、
  非阻断」——宿主根 `/favicon.ico` 404（metadata 未提供 rel=icon 时
  浏览器自动回退）与匿名访客 `/aios/api/v1/auth/me` 401（AppShell
  无条件探测登录态）。本切片在生产 Web 镜像重建前移除这两处噪音。
- 实现：① `pwa.ts` 新增 `FAVICON_ICON` basePath 契约（复用既有
  any-192 图标资产，root=`/icons/icon-192.png`、`/aios` 构建带且仅带
  一层前缀，源码零 `/aios` 硬编码），root metadata `icons.icon` 与
  apple-touch-icon 并列注入；② 新增 `lib/public-routes.ts`
  `isPublicRoute` 单一事实来源（usePathname 为不含 basePath 的规范
  路径，精确匹配 `/download`），AppShell 仅在公开路由跳过匿名
  auth 探测——其余路由的探测/登录/退出/治理入口行为零变化；
  `download-manifest.ts` / `download-panel.tsx` 未动（manifest 驱动
  的 Android 可用性行为不变）。
- 验证：apps/web vitest **10 文件 / 123 测试全过**（基线 116，+7：
  FAVICON_ICON root/basePath 推导、isPublicRoute 四象限、favicon
  metadata 与探测门接线源码契约）；typecheck 干净；lint **0 errors /
  14 warnings 与基线完全一致（零新增）**；生产 basePath 构建成功，
  产物 `download.html` 实测 `<link rel="icon" href="/aios/icons/
  icon-192.png">`（root 构建 `/icons/icon-192.png`），产物零
  favicon.ico 回退引用；`git diff --check` 干净，新增行 secret /
  本地路径 / IP / U+FFFD 扫描零命中。
- 边界（如实）：未做生产部署、镜像重建或浏览器重新验收（归
  supervisor/Codex；重建后可重跑 M14-178 §1/§4 断言复核）；「/download
  零 auth/me 调用」为源码契约 + 单元契约 + 构建产物级验证，非真
  浏览器时点证据。
- 回滚 = 还原本 commit。

## M14-178 — /download 公共下载页真浏览器验收证据（verification/docs-only，非代码）

- 背景：M14-176/M14-177 已完成下载边缘部署与证据收口后，本切片对
  `https://ndtool.cn/aios/download` 做**真实浏览器验收**（Playwright
  MCP 桌面 Chromium；桌面 1366×768、移动 390×844 两视口），只记录
  事实、零代码/零部署/零 secret。
- 通过：文档 **200**；三张渠道卡齐备；PWA 卡「可用」+ 安装引导；
  Harmony 卡「待发布（AGC 签名未就绪）」且**零下载链接**；两视口
  **无横向溢出**、卡片包围盒**零重叠**；console/网络错误全部已识别
  （宿主根 favicon 404、匿名 auth/me 401——既有/预期，零未解决）；
  桌面/移动截图均经真实视觉模型复核非空白（原始工件在 gitignored
  `.verify/`）。
- 边缘复核：页面内 fetch `/aios/download-manifest.json` **200**
  no-store、schema/唯一 signed 条目/size 8029570/sha256 `1246c3ef…`
  与 M14-177 发布值一致；本切片未下载 APK/未重算哈希/未做真机冒烟。
- **核心发现（blocker，如实落档）**：生产 **Web 镜像构建早于
  M14-174**——页面自发的 manifest 请求为 0、17 个已加载 chunk 全部
  不含 download-manifest 接线、Android 卡两视口恒「待发布」零链接
  （三重独立证据）。边缘侧完全正确，只等 UI 消费；修复 = 重建并滚动
  家机 Web 镜像（超出本切片禁令，移交 supervisor/Codex）。修复前
  不宣称 Android 渠道公开可下载。
- 回滚 = 还原本 commit。证据：
  `docs/evidence/m14-178-download-browser-evidence/README.md`
  （唯一入库证据文件）。PR 创建即止；合并决策归 supervisor 审查
  （supervisor 审查与 remote 发布在其后进行）。

## M14-177 — Android 下载边缘生产部署证据收口（docs-only，非代码）

- 背景：PR **#266**（state MERGED，title "Android download edge
  routing"，merge commit `eda6659`，PR checks **5/5 SUCCESS**：
  Android/API/Web/Docker/Release tools；merge-post main CI
  **5/5 SUCCESS**）合入 M14-176 下载静态路由（
  `= /aios/download-manifest.json` + `^~ /android/` + R1 nginx 层
  `.apk` 门禁）。Codex 随后在生产 VPS 完成部署与外网验证——本切片
  只把结果落档。
- 生产配置事实：nginx 配置 SHA256
  `3788358bcffa985e24dcafd3fb0cf3bb9e6da534b37c6917f15d7ad9bd749ec5`、
  变更前回滚备份 SHA256
  `21d593cc490527dee653862df9aa3e69a2a48ac01b164ecbee2783595cdaa660`；
  `nginx -t` 通过、reload 后服务 active。已发布产物
  （/var/www/aios-downloads/，stage_download.py 形状 1:1）：manifest
  SHA256 `1e2ebb33cc6eeb1919ab35db922cdc88121f4fad3829bbda79df121d613ef3b5`；
  APK `ai-learning-os-0.1.0-release-signed.apk` SHA256
  `1246c3efb5da5732088dd95dffecf6f84fc1f14617eed45d38f701e28dd4634d`
  （8,029,570 bytes）。
- 外网验证（https://ndtool.cn 时点）：manifest **200**
  `application/json` + `Cache-Control: no-store`；APK **200**
  `application/vnd.android.package-archive` +
  `Cache-Control: public, max-age=3600`；公网下载字节重算哈希与发布
  值一致；`/android/notes.txt`、`/android/foo.apk.txt`、
  `/android/foo.html`、`/android/`、`/android/nope.apk` 全部 **404**
  （R1 门禁 + 缺文件）；`/aios`、`/aios/health`、`/aios/download`
  全部 **200**。公网 APK 经 apksigner 复核 **v2=true / v3=true**、
  签名证书 SHA256
  `b583ed9e75840ff4b3c019398c6ad7e3ee4e0d90f6b4d56ef4466c3d8e58e9bf`。
- 诚实边界：**docs-only 证据收口——零代码/模板/测试/compose/env/
  infra/生产变更，零 secret 读写**；`adb devices` 为空 → **Android
  真机安装冒烟未执行**（公网下载 + apksigner 复核不替代真机冒烟）；
  Harmony 公开分发仍被 AGC 发布材料阻塞；外网检查为时点证据。
  回滚 = 还原本 commit。证据：
  `docs/evidence/m14-177-android-download-edge-evidence/README.md`
  （唯一入库证据文件）。PR 创建即止；合并决策归 supervisor 审查
  （supervisor 审查与 remote 发布在其后进行）。

## M14-172 — Harmony install-gate 回归证据收口（docs-only，非代码）

- 背景：PR **#259**（state MERGED，title "Harden Harmony smoke
  install and foreground gates"，merge commit `ea1f1cdd`，merge-post
  main CI **5/5 SUCCESS**：Android/API/Web/Docker/Release tools）
  合入 `backend_smoke.py` install-gate 加固——install 输出 fail-closed
  解析（rc 0 一律不可信，未签名 `no signature file` 命中
  `install_output_error`）、post-install `bm dump` 存在性证明、
  纯前台守卫（feature head `ea9e2ef`，含 `f424e7a`/`cb7ab5e`/
  `ea9e2ef` 三提交）。supervisor 随后在 M14-170B 分支
  `verify/m14-170b-install-gate-regression`（**精确基于 merge
  commit `ea1f1cd`**）执行受控失败回归——本切片只把结果落档。
- 回归设置：目标 `127.0.0.1:15566` 运行前后在线；未签名 HAP
  `apps/harmony/entry/build/default/outputs/default/entry-default-unsigned.hap`
  **220,008 bytes**，SHA256
  `402464CA37D2F697F9C043B5A6ACF863D2DCAAB4A016BAE0D197B8ADE59BA59F`；
  公共 API base `https://ndtool.cn/aios/`，host preflight **6/6
  matched**（health/auth_status/version 200，privacy/ops_snapshot/
  audit 401）。
- 受控失败验收：真实退出码 **1**、`status=failure`、failures 恰好
  一个 `install_output_error` detail
  `{signature: "no signature file"}`；`mutation_performed=false`、
  `verified_installed=null`、cleanup `not_required`；start/
  settings_ui/home_view/background/uninstall 全部 not_run
  （previous_step_failed 或 install_not_successful）；无
  `settings_tab_not_found` 警告——未签名 HAP 被安装门禁 fail-closed
  拦截，无伪造安装/启动成功。
- Post-run 证明：`bm dump -n com.ailearningos.app` 报 bundle
  缺失（与拦截结论互证）；tracked files 运行后 clean。
- 诚实边界：**docs-only 证据收口——零代码/模板/测试/compose/env/
  infra/远端变更，零生产/设备操作，零 secret 读写**；本次只验证
  smoke 门禁本身，**不创建 AGC 签名材料、不产出签名 HAP、不声称
  Harmony 生产分发就绪**（签名 HAP 分发仍开放）；单次受控失败回归
  为时点证据。回滚 = 还原本 commit。证据：
  `docs/evidence/m14-170-harmony-install-gate/README.md`（唯一入库
  证据文件）。PR 创建即止；合并决策归 supervisor 审查（supervisor
  审查与 remote 发布在其后进行）。

## M14-167 — 生产重启自愈证据回填（docs-only，非代码）

- 背景：M14-166 证据收口（PR #256 merge `9bbda837`）留下最大
  开放项「reboot 自愈尚未验证」；2026-09-28 04:14 本地时间
  supervisor 受控重启本机生产栈后全链自愈成立——本切片只把
  supervisor 已验证事实落档，零生产触碰。
- 重启与恢复事实：LastBootUpTime `2026-09-28 04:14:10`；恢复
  任务 `AIOS-Production-Recovery` BootTrigger 自动触发，
  LastRunTime `04:14:27`、LastTaskResult `0`；恢复日志
  `artifacts/recovery/recovery-20260928-041625.log` 记录镜像
  pin **9/9**、`compose up -d --no-build` 幂等、**6/6** profile
  服务 healthy、清理 stale voice manifest 并受控启动
  FunASR/CosyVoice、结果 OK（原文 gitignored 不入库）。
- 重启后健康：compose 项目 `aios-m14-03-production-rehearsal`
  **7 服务 healthy**（api/web/livekit/minio/postgres/redis/
  searxng）；`127.0.0.1:8010/health` 与 `8011/health` 均 200。
- 边缘自愈（M14-166 开放项关闭证据）：计划任务 `AIOS-Edge-FRPC`
  LastRunTime `04:14:55`、State `Running`、LastTaskResult
  `267009`（`0x41301` 任务正在运行——长驻任务预期状态码，非
  失败）；frpc PID `17324`（CreationDate `04:14:55`）全机**恰好
  1 实例**且由计划任务持有；controller status `installed`。
  对照 M14-166 关闭条件（受控重启 + 恰好一个控制器持有实例 +
  公网恢复）三项全满足——reboot 自愈验证**本项关闭**。
- 公网回归（全部 HTTP 200，字节数与 M14-166 逐一一致无漂移）：
  `/aios/download` 20488 bytes、`/aios/manifest.webmanifest`
  669 bytes、`/aios/sw.js` 7284 bytes、`/aios/health` 46 bytes。
- 诚实边界：**docs-only 证据回填——零代码/模板/测试/compose/env/
  infra/远端变更，零 secret 读写，不重启/启动/停止任何生产服务**；
  reboot 自愈为**单次受控重启**实证，非对未来每次重启的持续保证；
  公网/健康检查为时点证据；**production_ready=false 不变**——
  真实 4G/5G 手机清单、TURN/TLS+真实语音 E2E、Android 签名 APK、
  Harmony AGC 签名 HAP、持续监控告警、长 soak 仍开放。回滚 =
  还原本 commit。证据：
  `docs/evidence/m14-167-reboot-selfheal/README.md`（唯一入库
  证据文件）。PR 创建即止；合并决策归 supervisor 审查（supervisor
  审查与 remote 发布在其后进行）。

## M14-166 — 公共 PWA + FRPC WSS 生产证据收口（docs-only，非代码）

- 背景：M14-164 通用 PWA 下载/安装入口（PR #254，state MERGED，
  final head `586dd629`，merge commit `f71796cf`，checks 5/5
  SUCCESS）与 M14-165 frpc WSS 控制器（PR #255，state MERGED，
  final head `eded4964`，merge commit `978efec`，checks 5/5
  SUCCESS；merge-post main CI run `36345231051` head `978efec`
  conclusion SUCCESS）合入后，supervisor 复核生产观察——本切片
  只把结果落档，零生产触碰。
- M14-165 控制器事实（引用）：两种窄 preflight 模式（direct =
  公网 IPv4+7000+TLS；WSS = DNS serverAddr+443+`transport.protocol
  = "wss"`+TLS+`tls.serverName == serverAddr`）；fail-closed 边界
  保持（inline token/非 loopback 后端/TLS 关闭/SNI 不一致/混合
  端口协议/占位域名/相对路径/未支持 transport 全拒）；token 文件
  只查安全元数据，内容不读不打印；R2 修复中文 Windows schtasks
  解码（GBK/cp936 missing 消息正确分类、`/Query /XML` UTF-16 BOM
  正确解析、未知失败仍 fail-closed）；R3 将解码/RealRunner 测试
  钉到 Windows 分支（Linux CI 仍练 Windows 路径）；本地聚焦
  59 passed + Ruff + `py_compile`。
- 生产 preflight（supervisor 复核真实配置）：mode `wss`、server
  `ndtool.cn`、proxies `aios-public-web`/`aios-public-api`、token
  文件元数据 present、输出无 token/secret。
- Windows 计划任务 `AIOS-Edge-FRPC`：controller status
  `installed`、Task Scheduler Ready/Enabled、BootTrigger（短延迟）、
  LogonType S4U、RunLevel least privilege、Command `<仓库盘>\.aios-public-edge\bin\frpc.exe`、
  Arguments `-c "<仓库盘>\.aios-public-edge\frpc-ndtool-wss-443.toml"`、
  描述 marker `urn:aios:m14-155:edge-frpc-controller`、
  LastRunTime `1999/11/30` + LastTaskResult `267011`（boot 触发
  且安装后未重启，任务尚未运行——预期状态非故障）。
- 既有生产 frpc 进程**未重启**：PID `31256`、路径 `<仓库盘>\.aios-public-edge\bin\frpc.exe`、
  启动时间 `2026-09-27 22:45:02` 本地时间。
- 公网回归检查（全部 HTTP 200）：`/aios/download`
  （text/html，20488 bytes）、`/aios/manifest.webmanifest`
  （application/manifest+json，669 bytes）、`/aios/sw.js`
  （application/javascript，7284 bytes）、`/aios/health`
  （application/json，46 bytes）——前三项即 M14-164 PWA 入口的
  公网实证。
- 诚实边界：**docs-only 证据收口——零代码/模板/测试/compose/env/
  infra/远端变更，零 secret 读写，不启动/停止任何生产服务**；
  **reboot 自愈尚未验证**（受控重启后恰好一个控制器持有 frpc 实例
  启动且公网恢复才算完成）；公网检查是时点证据非持续可用性保证；
  真实 4G/5G 手机清单、TURN/TLS+真实语音 E2E、Android 签名 APK、
  Harmony AGC 签名 HAP、持续监控告警、长 soak 仍开放。回滚 =
  还原本 commit。证据：`docs/evidence/m14-166-public-edge-persistence/README.md`
  （唯一入库证据文件）。

## M14-163 — 公共边缘安全头生产激活证据回填（docs-only，非代码）

- 背景：M14-163 契约切片（PR #252，merge `e2a916a7`，CI 5/5 绿）
  合入后，supervisor（Codex）于 2026-09-27 按 runbook §9 预告
  路径真实执行生产激活——本切片只把结果落档，零生产触碰。
- 远端边缘：`/etc/nginx/aios-base-path.locations.conf` 已部署仓库
  canonical 模板（SHA256
  `21d593cc490527dee653862df9aa3e69a2a48ac01b164ecbee2783595cdaa660`），
  `nginx -t` 成功 + reload 成功 + 服务 active；回滚备份
  `/etc/nginx/aios-backups/m14-163/aios-base-path.locations.conf.before-m14-163`
  （SHA256 `359ac232ded45f5d7aea49ee24532f44511e85d913fc670d2bb9c4f9d84244f9`，
  内容不入库）。
- 生产 API：镜像保持 `aios/api:m14-124-production` 不变、容器
  healthy；非敏感 env 键 `AIOS_CORS_ORIGINS`/
  `AIOS_AUTH_COOKIE_SAMESITE`/`AIOS_AUTH_COOKIE_SECURE` 已生效
  （当前 env SHA256 `96fef7b1b62b50e30cfcde8de33d61e7148da708d07fb3424bcd73c5c83d0278`，
  变更前备份 SHA256
  `02f5fc2d778431d7fc41559a1add321fcbe50db93ccd57c79fecd798724fb9c5`，
  与 M14-160 §3 记录的变更前状态一致；secret 值一律不回显）。
- 公网复测：`/aios` 200、`/aios/` 301、`/aios/health` 200——三
  安全头（HSTS/nosniff/Referrer-Policy）全在；既有 `/` 与
  `/health` 200 未受影响；边缘零 CORS。
- 正式 preflight 终版
  （`<仓库盘>/.verify/m14-163-public-edge-hardening/public-edge-preflight.after-m14-163-final.json`，
  2026-09-27T12:49:21+00:00）：自动检查 **6/6 pass**（cert-chain
  双端/app-https/api-health/api-cors/api-cookie），`exit 3` **仅因
  人工 mobile checklist pending**。
- 验收账号清理：一次性账号已从生产 PostgreSQL 删除（DELETE 1、
  复查 count=0），仓库外凭据文件已清空（长度 0）；凭据值绝不
  记录。
- 诚实边界：**docs-only 证据回填——零代码/模板/测试/env/远端
  变更**，不启动/停止任何生产服务；人工 mobile checklist 仍
  pending，不写 production ready/「公网生产可用」（冻结口径见
  证据 README §9）；生产纪律（compose 显式
  `-p aios-m14-03-production-rehearsal`；Nginx 失败用上述备份
  回滚）落档证据 README §7。回滚 = 还原本 commit。

## M14-163 — 公共边缘安全响应头 + CORS allowlist 契约（模板/docs/tests，非部署）

- 背景（Codex 用 M14-162 preflight 实测 `https://ndtool.cn/aios`）：
  ① app-https FAIL——`/aios` 响应缺 `Strict-Transport-Security`/
  `X-Content-Type-Options`/`Referrer-Policy`（上游 Next 未发、边缘
  未加）；② api-cors FAIL——预检应答缺 `Access-Control-Allow-Origin`
  （API CORS 中间件已回 Allow-Methods/Allow-Credentials），根因是
  **公共 origin 未列入家机 `AIOS_CORS_ORIGINS` allowlist**。
- 边缘模板（`infra/edge/nginx.public-base-path.example.conf`）：五个
  公共浏览器面 location（`= /aios`、`= /aios/`、`= /aios/health`、
  `^~ /aios/api/`、`^~ /aios/`）各显式 `add_header ... always` 恒定
  三头：`Strict-Transport-Security: max-age=31536000`（≥ preflight
  门槛 15552000；HSTS 是 host 级策略，同 host Web/API/重定向一并
  覆盖）、`X-Content-Type-Options: nosniff`、`Referrer-Policy:
  strict-origin-when-cross-origin`。**按 nginx add_header 继承规则
  严谨设计**——location 内出现任何 add_header 即令 server 级全部
  失效，片段 include 进任意宿主 server 不能依赖宿主声明，故逐
  location 显式；`always` 保证 301/4xx 等非 2xx 响应同样携带。
  ① frpc WebSocket 入口（隧道控制面、非浏览器响应面）不加。**不
  引入 CSP/X-Frame-Options 等内容策略头**（不放宽也不收紧，宿主
  与上游保持权威）；**边缘零 CORS**——不加任何 `Access-Control-*`。
- runbook（`docs/PUBLIC_EDGE_DEPLOYMENT.md`）：§3E 新增"公共边缘
  安全响应头契约（M14-163）"段（三头/always/继承规则/零 CORS 边界）；
  §8 新增"公共拓扑 CORS allowlist（M14-163 定版）"——API CORS 由
  家机 `AIOS_CORS_ORIGINS` 精确 allowlist 判定（同源路径制拓扑必须
  显式包含 `https://ndtool.cn`，值为无 path/无尾斜杠的应用源
  origin；运行时 env 变更，重启 API 生效），**边缘只透传、绝不
  代答**；新增"Cookie 验收凭据纪律"——`--login-credentials-file`
  是仓库外受控文件，真实凭据绝不入库；§9 新增"检查通过的前置
  条件（M14-163 口径）"段。
- 测试（`test_public_edge_nginx_base_path.py` +5，全零网络）：五个
  公共 location 恒定三头 + 覆盖完整性断言；frp 入口无 add_header；
  边缘零 CORS（无 Access-Control-*）且无 CSP/框架策略头（逐
  add_header 行扫描）；所有 add_header 必带 `always` 标志；runbook
  关键句契约（安全头段/allowlist 段/凭据纪律/前置条件）。
- 验证：nginx 套件 **23 passed**；八套件合跑全绿（数字见
  PROJECT_STATUS）；ruff（默认 + F,E9）全绿；`git diff --check`
  干净；新增行秘密/本地绝对路径扫描 0 命中（py_compile 非适用面：
  本次零 Python 工具改动，仍按惯例复跑通过）。
- 诚实边界：**模板/docs/tests 对齐切片——零生产变更**（不触碰
  VPS/远程/Docker/env/secrets，不读写任何真实凭据）；生产生效待
  Codex 执行——边缘片段 reload（安全头生效）+ 家机 env 落地
  `AIOS_CORS_ORIGINS` 并重启 API（api-cors 通过）+ 复跑正式
  preflight；回滚 = 还原本 commit。

## M14-162 — preflight 证书 DN 嵌套 tuple 格式化崩溃修复（工具/tests，非部署）

- 背景（Codex 实测）：M14-161 合入后的新版 preflight 对
  `https://ndtool.cn/aios` 跑正式验收时在 `tls_probe` 崩溃——
  `ssl.getpeercert()` 返回的 subject/issuer 是**三层嵌套 tuple**
  （DN（RDN 集合）→ RDN → (key, value) 二元组），旧代码
  `"=".join(part) for part in cert.get("subject")` 把中层 RDN 当作
  字符串序列 join，元素是二元组而非 str → `TypeError: sequence
  item 0: expected str instance, tuple found`。实测真实结构：
  subject = `((("commonName", "ndtool.cn"),),)`；issuer =
  `((("countryName", "US"),), (("organizationName", "Let's
  Encrypt"),), (("commonName", "YE1"),))`。
- 修复（`tools/ops/public_edge_preflight.py`）：新增纯展示助手
  `_format_cert_dn(dn)`——按 **RDN 集合 → RDN → key/value** 展示：
  单属性 RDN → `key=value`、RDN 间 `, ` 连接、多属性 RDN 内部
  `+` 连接（RFC 4514 惯例）、空/缺失（None/空集合）→ 空串、非
  二元组条目防御性跳过（展示函数在任何证书形状下都不抛错）；
  `tls_probe` 与 `turn_tls_probe`（同款 bug）两处 join 全部替换。
  **TLS 验证与 fail-closed 语义零变更**——默认验证上下文、证书
  链/域名匹配/剩余有效期判定、错误转 FAIL 路径均不动，仅修展示
  格式化层。
- 测试（`test_public_edge_preflight.py` +4，全部零网络）：真实
  嵌套形状（单字段 subject、三 RDN 含撇号值 issuer）格式化；
  多属性 RDN/空/None 缺失/畸形条目跳过；**旧实现 TypeError 回归
  锚**（重现旧 join 表达式对真实结构的崩溃，证明修复针对真实
  崩溃面）；`tls_probe` 端到端打桩（monkeypatch socket/ssl，零
  网络零真实凭据）——真实嵌套证书产出可读 subject/issuer 与
  remain_days 解析。
- 验证：preflight 套件 **109 passed**；邻域 edge/template 套件
  合跑全绿（数字见 PROJECT_STATUS）；ruff（默认 + F,E9）全绿；
  py_compile 通过；`git diff --check` 干净；新增行秘密/本地绝对
  路径扫描 0 命中。
- 诚实边界：**工具 bug 修复切片——零生产变更**（不触碰 VPS/远程/
  Docker/env/secrets，不读取任何真实凭据）；对 `https://ndtool.
  cn/aios` 的正式 preflight 重跑仍待 Codex 执行；回滚 = 还原本
  commit。

## M14-161 — 公网 preflight 受控 base path 支持 + `/aios/health` 精确路由（工具/模板/docs/tests，非部署）

- 背景：对 M14-159/M14-160 落地的同源路径制公共拓扑做正式 preflight 时，
  `--app-url https://ndtool.cn/aios --api-url https://ndtool.cn/aios/api`
  在检查开始前即失败——`public_edge_preflight.py` 是 origin-only 契约
  （Round 4），无法验收生产实际拓扑。另有路由缺口：工具探测
  `<api-origin>/health`，而公共拓扑只转发 `/aios/api/...` 到 API——
  公共健康探测需要 canonical 端点。
- preflight 工具（`tools/ops/public_edge_preflight.py`）：端点解析升级为
  **origin + 受控 base path**——仅接受无 path、`/` 或精确 `/aios`
  （canonical 无尾斜杠；白名单 `ALLOWED_BASE_PATHS`），白名单外 path
  （尾斜杠 `/aios/`、深路径、dot segments、编码斜杠/反斜杠、双斜杠、
  任意其他前缀）与 userinfo/query/fragment 一律入口拒绝且不回显原文，
  继续只做 canonical 重构（url=origin+base）；`Endpoint` 新增
  `base_path` 字段（默认空串，根 origin 行为逐字不变），`origin`
  property 永不含 base path（CORS 语义）；探测契约——app base 拓扑
  探测精确 canonical `/aios`（非 `/`），api base 拓扑健康探测
  `/aios/health`、登录探测拼出 `/aios/api/v1/auth/login`，CORS
  Origin 头恒为 endpoint origin（如 `https://ndtool.cn`）；根 origin
  端点行为不变（app 探测 `/`、API 探测 `/health`）；argparse help
  展示两种合法形态。
- 边缘模板（`infra/edge/nginx.public-base-path.example.conf`）：新增
  `location = /aios/health` 精确路由——`proxy_pass
  http://127.0.0.1:8080/health;`（URI 显式 `/health`，本地 API
  `/health`）+ Host 改写 `api.internal.aios`（frps API vhost）+
  `X-Forwarded-For/X-Forwarded-Proto` 透传，与 API 前缀路由一致；
  精确匹配只接整串，不遮蔽 Web（`/aios/healthz`、`/aios/health/x`
  仍走 `^~ /aios/`）、不遮蔽 `/aios/api/`（`/aios/api/health` 仍走
  API 前缀）、不遮蔽既有站点；location 清单五 → 六（注释重编号）。
- 文档：runbook §3E 边缘路由表补 `= /aios/health` 行 + 公共
  preflight base path 契约段；§9 验收命令给出公共 Beta（`/aios` base
  path 端点）与子域 origin 两种形态及解析契约。
- 测试：`test_public_edge_preflight.py` +26 项（base path parser 接受/
  canonical 化/16 形态拒绝/拒绝消息不回显 path 原文；run_checks 打桩
  零网络——app base 探测精确 `/aios`、api base 探测 `/aios/health`、
  登录 `/aios/api/v1/auth/login`、CORS Origin 无 base、根 origin 探测
  回归锚 ×2、报告存 canonical base path 端点）；
  `test_public_edge_nginx_base_path.py` +2 项（`= /aios/health` 精确
  转发本地 `/health` + Host/X-Forwarded 契约、精确优先且邻近 URI 不被
  吞）+ location 清单六项锁 + runbook needle 4 项。
- 验证：两套件合跑 **123 passed**；邻域 edge/template 套件
  （templates/prepare/package/rehearsal/web healthcheck）合跑全绿
  （数字见 PROJECT_STATUS）；ruff（默认 + F,E9）全绿；py_compile 通过；
  `git diff --check` 干净；新增行秘密/本地绝对路径扫描 0 命中。
- 诚实边界：**工具/模板/docs/tests 对齐切片——零生产变更**：不触碰
  VPS/远程服务器/Docker 状态/env/secrets；边缘 nginx 片段的生产
  reload（`= /aios/health` 生效）与对 `https://ndtool.cn/aios` 的正式
  preflight 执行属生产部署动作，**均待 Codex 按分工执行**；本切片不
  构成 production_public_ready；根 origin preflight 行为不变；回滚 =
  还原本 commit。
## M14-160 — 公网边缘生产证据收口（docs-only 回填，非部署）

- 背景：supervisor 于 2026-09-27 真实完成公共边缘上线（镜像重建、
  容器切换、frpc/frps 链路、远端 Nginx 切换、公网验收）；本切片把
  生产证据落档为 tracked 文档/证据，零部署、零生产触碰、零 secret。
- 基点与 CI：main `25bba2cb…`（PR #248 merge）；PR #248 与 main CI
  （run `36314059971`）五标准 job 全绿（收口时 gh 只读复核一致）。
- 生产栈：Web `aios/web:m14-160-public-edge-beta`
  （`sha256:9f42d0e5…`）容器 `cb32feb1d386…` running+healthy（root
  与 `/aios` 构建双健康，M14-159 unhealthy 缺陷消除）；API 未变更
  （`aios/api:m14-124-production`，容器 `77bb87569d98…` healthy）；
  恢复 dry-run+enforce pin 9/9、六服务 healthy/running、healthy 栈
  跳过 `up`；本地 3011/3012 双端口 `/aios`、`/aios/login` 200。
- 生产 env：切换前备份与当前文件 SHA256 `211F95AB…` / `02F5FC2D…`
  （收口本地重算逐字节一致；内容不回显、不入库）。
- 公网边缘：frpc 2026-09-27 14:29 启动（Web→3012、API→8000，
  内部标签 `app.internal.aios`/`api.internal.aios`）；远端 frps PID
  335753（loopback 7000/8080 在线）；**部署源更正（supervisor
  口径）**——M14-159 目录 110 字节 locations 残片无效、不是部署源，
  部署源为仓库模板 `infra/edge/nginx.public-base-path.example.conf`
  （SHA256 `18B5DDE2…`，与远端文件逐字节同哈希）；远端切换
  2026-09-27 19:08 +08（ndtool 哈希 `627ca884…`、双备份
  `de020c9a…`/`3cbd1a6b…`、`nginx -t` 前后过、reload 成功）。
- 公网验收：`https://ndtool.cn/aios` 与 `/aios/login` 200、斜杠形态
  301 归一化、HTML 18031 bytes 引用 `/aios/_next/…`、woff2 200
  `font/woff2`、privacy/providers 401 `WWW-Authenticate: Bearer` +
  `X-Request-Id`（证明边缘路由经 frps/frpc 到家机 FastAPI）；既有
  `/`、`/health` 前后 200，既有 `/api/v1/health` 前后 404（非回归）。
- 语音（委派时点，如实呈现）：FunASR managed-running（`/health`
  200，SenseVoice CPU 已载入）；CosyVoice managed-running、模型
  加载中、`/health` 503——不宣称 CosyVoice 生产就绪。
- 变更面：`docs/PUBLIC_EDGE_DEPLOYMENT.md` 新增 §3F（公共边缘生产
  上线与验收记录）；`docs/PROJECT_STATUS.md`/`docs/ROADMAP.md`/
  `docs/CHANGELOG.md` 状态条目；新增 tracked 证据
  `docs/evidence/m14-160-public-edge-closeout/README.md`（仓库既有
  生产证据惯例形态）。
- 验证（docs-only 口径）：基点/CI/容器/公网端点/三处 SHA256 全部
  只读复核一致；聚焦文档契约测试四套（nginx base path + edge
  templates + versioning 同步 + monitor 措辞守卫）全过；
  `git diff --check` 干净；新增行秘密/本地绝对路径（`<仓库盘>`
  占位）/U+FFFD 扫描 0 命中。
- **R2（supervisor followup，PR #249 审查轮）**：① CosyVoice 终态
  `/health` **200**（模型 `Fun-CosyVoice3-0.5B-2512` 加载完成，
  loopback 8011 只读复核一致；委派时点 503 保留为历史快照不改写，
  健康缺口消除并如实落档；公网语音就绪口径仍不在本证据范围）；
  ② **basePath preflight 阻塞落档**——`public_edge_preflight.py`
  端点解析 origin-only（Round 4 防凭据加固：带 path 的入口 URL
  即被拒，`test_public_edge_preflight.py` 参数化负例锁定）+ 探测
  路径固定 origin 相对（`/`、`/health`、`/api/v1/auth/login`），
  对 `/aios` 路径制公共入口**结构性不可用**；传裸 origin 只会探测
  到既有站点自身（`/` 200、`/health` 200、`/api/v1/auth/login`
  GET 405 均为既有站点行为，只读实测）——假阳性、对 AIOS 入口零
  证明力；解除阻塞需工具获得显式 basePath 支持（独立代码切片）。
  R2 复验：聚焦四套件复跑 40 passed；扫描复跑 0 命中。
- 诚实边界：**docs-only 回填——上线本身由 supervisor 执行，本切片
  零部署零生产触碰**；§9 自动 preflight 对路径制入口结构性被阻塞
  + 人工 4G/5G 清单未执行，
  按纪律不写「公网生产可用」；`release_ready`/`production_ready`
  恒 false 口径不变；push 分支并开 PR 交 Codex 审查、等 CI、由其
  合并（本切片不合并）。

## M14-160 — Web 容器 healthcheck 对齐 basePath 构建（配置/docs/tests，非部署）

- 背景（M14-159 生产切换后 supervisor 实证）：镜像
  `aios/web:m14-159-public-edge-beta` 的 `/aios` 与 `/aios/login` 均 200、
  Next Ready，但 Docker health 一直 **unhealthy**——compose web
  healthcheck 固定探测 `http://127.0.0.1:3000/`，basePath=`/aios` 构建下
  `/` 返回 404（canonical 健康路径应为 `/aios`）。目标：同一镜像/compose
  在 root build 与 basePath build 下都健康；无密钥、无生产手工特例。
- 变更面：`apps/web/Dockerfile` run stage 固化非敏感 runtime env
  `AIOS_WEB_HEALTH_PATH=${NEXT_PUBLIC_BASE_PATH:-/}`（run stage 重新声明
  `ARG NEXT_PUBLIC_BASE_PATH=` 默认空；值唯一来源是构建期 build arg，
  经 next.config.ts `normalizeBasePath` 白名单校验 fail-closed——空/未设
  → `/`，唯一非空值 `/aios` → `/aios`，其他任何值构建期抛错、镜像不
  产出）；compose web healthcheck 改为
  `wget -q -O- http://127.0.0.1:3000$${AIOS_WEB_HEALTH_PATH:-/} ...`
  （`$$` 渲染后转义为字面 `$`，容器内 CMD-SHELL 运行时展开镜像 ENV；
  宿主侧不插值、无注入面；env 未设 shell 回落 `/`）；compose web
  `environment` 不提供该变量 override 入口（探测路径与构建形态不可能
  漂移）。root 默认行为**逐字不变**（仍探测 `/`，与 M14-159 之前的
  固定命令一致）。
- 测试：新增 `services/api/tests/test_web_healthcheck_base_path.py`
  （21 项）：Dockerfile ENV 推导（恰一处定义、右值唯一来源）、compose
  `$$` 容器内展开、root 默认 `/` 逐字回归锚、basePath `/aios`、非法值
  （尾斜杠/查询串/片段/穿越/命令拼接等 10 形态）构建期 fail-closed +
  校验器源码白名单锁、纵深防御（绕过构建注入任意 ENV 也绝不可能命中
  canonical 探测 URL 集）、无未转义宿主插值、environment 无 override
  入口、loopback-only、无 secret。
- **R1（supervisor PR CI 审查修正，amend 进同一 commit）**：RC smoke
  parity 与生产 pin 同步——`infra/docker-compose.rc-smoke.yml` web
  healthcheck 同步同一 `$$` 转义 runtime-env 命令（与生产 compose 逐字
  一致契约保持；RC 冒烟镜像 = root 构建，`/` 探测行为不变）；
  `test_rc_smoke_rehearsal.py` 的 `PRODUCTION_FILE_PINS` 第四次显式更新
  `infra/docker-compose.yml` LF 归一化 pin
  （`cc735ffc…` → `b003d0fe…`，pin-history 注释追加 M14-160 口径：
  healthcheck 探测路径对齐 basePath 构建，其余生产语义零变更）。R1 修复
  CI 三项失败：`test_smoke_compose_healthchecks_equal_base`、
  `test_production_files_byte_equivalent_to_base[docker-compose.yml]`、
  `test_smoke_compose_render_env_and_health_parity_with_base`。
- 验证：新套件 **21 passed** + rc-smoke **59 passed**（含上述三项，渲染
  parity 经 `docker compose config` 真渲染，零容器启动）+ 邻域七套件
  合跑九套件 **334 passed + 4 skipped**（skip = docker 启动门控；外部
  basetemp `<仓库盘>/.pytest-tmp/m14-160-public-web-healthcheck`）；
  ruff（默认 + F,E9）全绿；py_compile 通过；`git diff --check` 干净；
  新增行秘密/本地绝对路径扫描 0 命中。
- 诚实边界：**配置/docs/tests 对齐切片——不重启/不触碰任何生产容器、
  不构成 production_public_ready**；生产 Beta 容器仍是 M14-159 构建
  （unhealthy 状态未在本次修复——需 supervisor 按上述机制重建镜像/
  compose 后自然恢复 healthy）；root 本地/回环/彩排构建行为不变；
  零 Docker、零生产变更、零 secret；回滚 = 还原本 commit。

## M14-159 — 公共 Web base path（443 `/aios`，配置/docs/tests 对齐，非部署）

- 背景（supervisor 云/网络外检实证）：**8443 对公网不可达**，而 **443 已有
  可达的公共 HTTPS 服务**——AIOS 公共 Beta 入口定为同域路径
  `https://ndtool.cn/aios`（无尾斜杠 canonical；斜杠形态 `/aios/` 由
  边缘 301 归一化到 `/aios`，见 R3 修正），Web/API 同源（CORS 不在
  关键路径），API 请求展开为 `https://ndtool.cn/aios/api/v1/...`。
- Web 构建：新增 `apps/web/src/lib/base-path.ts`（`NEXT_PUBLIC_BASE_PATH`
  结构化校验——空/未设置 = 根路径构建完全不变；唯一允许的非空值恰为
  `/aios`；尾斜杠/查询串/片段/畸形/其他路径构建期抛错 fail-closed）；
  `next.config.ts` 接线 `basePath`（空值不注入键，rewrites/静态资源由
  Next 自动前缀）；`api.ts` 401 跳转改用校验后的 `LOGIN_PATH`
  （`${BASE_PATH}/login`，无双重前缀；全仓导航审计确认 `Link`/`router.*`
  由 Next 自动处理，唯 `window.location` 需手动改）；Dockerfile/compose
  增加 `NEXT_PUBLIC_BASE_PATH` 构建期注入（compose 变量
  `AIOS_PUBLIC_WEB_BASE_PATH`，默认空）。
- 边缘路由：新增 `infra/edge/nginx.public-base-path.example.conf`——
  **location 片段**（无 server/listen/静态指令/正则 location，结构上
  不可能遮蔽既有站点）：`= /~!frp` WS 升级透传 frps 7000（既有行为）、
  `= /aios` canonical 入口直接代理（无 URI `proxy_pass`，Host
  `app.internal.aios`，零重定向）、`= /aios/` 301 归一化到 `/aios`、
  `^~ /aios/api/` 尾斜杠 `proxy_pass .../api/` 仅剥 `/aios`（Host
  `api.internal.aios`）、`^~ /aios/` 无 URI `proxy_pass` 原样保留路径
  给 Next（Host `app.internal.aios`）；`frpc.windows.toml.example`
  customDomains 追加同名内部 vhost 路由标签
  （无 DNS、仅 frps Host 路由；既有 Caddy vhost 占位域不变）。
- 测试：新增 `test_public_edge_nginx_base_path.py`（16 项——nginx 匹配
  语义最小仿真：URI 映射/Host 改写/最长前缀/站点路径不遮蔽/上游仅
  loopback/跨工件 vhost 对齐/公共构建契约锁定；R3 追加互逆重定向
  结构性排除与斜杠归一化锁）；
  `test_edge_deployment_templates.py` 同步（文件清单、frpc 域名集、
  allowlist +nginx.org）；`test_public_edge_prepare` /
  `test_frpc_windows_controller` 渲染断言同步内部 vhost 名。
- 验证：web vitest **38 passed**、tsc 通过、eslint 0 errors（11 既有
  组件 warning，改动文件零告警）；`/aios` 生产构建（`NEXT_PUBLIC_BASE_PATH=/aios`
  + `NEXT_PUBLIC_API_BASE_URL=https://ndtool.cn/aios`）产物 HTML/静态引用
  **`/aios/_next/`**（根 `/_next/` 0 命中）、client chunk 内联 API base、
  required-server-files `basePath: "/aios"`、acceptance rewrite source 自动
  前缀 `/aios/api/:path*`；默认构建根路径行为不变（`/aios` 0 命中、
  `basePath: ""`）；七套件合跑 **336 passed + 3 skipped**；ruff（默认 +
  F,E9）全绿；`git diff --check` 干净；新增行秘密/绝对路径扫描 0 命中。
  证据 `.verify/artifacts/m14-159-public-web-base-path/`（gitignored）。
- 诚实边界：**配置/docs/tests 对齐切片——不是公网部署、不构成
  production_public_ready**；本地/回环/彩排/Caddy vhost/回环网关行为均
  不变（§3E 范围外不变项）；§9 preflight + 人工清单对 443 `/aios` 全绿
  前不宣称公共 Beta 生产可用。开发回合零 Docker、零生产变更；回滚 =
  还原本 commit。
- **R3 修正（supervisor 阻断反馈）**：Codex 构建
  `aios/web:m14-159-public-edge-beta` 并冒烟实证 Next 16.3.4 对 `/aios/`
  返回 308 → `/aios`（basePath 构建、默认 trailingSlash=false），与模板
  原 `= /aios` 301 → `/aios/` 互为反向重定向，构成公共重定向环
  （`/aios/` → `/aios` → `/aios/`）。修正（仅模板 + 相关测试/docs/
  台账）：canonical 公共入口改为无尾斜杠 `https://ndtool.cn/aios`——
  `= /aios` 改为直接代理（完整 URI/HTTP 1.1/X-Forwarded-For/X-Forwarded-
  Proto + Host `app.internal.aios`，零重定向）；新增 `= /aios/` 301
  归一化到 `/aios`（恰好一跳）；`^~ /aios/api/` 与 `^~ /aios/` 前缀
  行为不变。测试锁定：exact `/aios` 代理无重定向、exact `/aios/` 单次
  301、互逆重定向结构性排除、`/aios/api/v1/foo` → `/api/v1/foo` 不变；
  API 契约 `https://ndtool.cn/aios/api/v1/` 不变。

## M14-158 — 公网边缘 Web 目标对齐 3012（配置/docs/tests 对齐，非部署）

- 背景（supervisor 实证）：M14-157 生产 Web 回环网关已安装并验证
  （`127.0.0.1:3012` → Caddy :80 → 生产 web:3000 返回 200）；既有
  `127.0.0.1:3011` Docker Desktop host 转发仍 stale（TCP 空应答），
  API `127.0.0.1:8000` 健康。**未来公网 frpc 的 Web 目标因此统一为
  3012**，API 8000 不变。
- 变更面：`infra/edge/frpc.windows.toml.example` aios-web 代理
  `localPort = 3012`（相邻注释说明 3012 = M14-157 网关、3011 已知
  stale）；`tools/ops/public_edge_prepare.example.json` home.web_port
  = 3012；`tools/ops/public_edge_rehearsal.py` 默认 HOST_WEB_PORT =
  3012 + plan/execute/status/docstring 措辞（`--host-web-port` 覆写
  行为保留）；`infra/edge/rehearsal/` frpc 模板与 compose 注释同步；
  runbook §3C/§5.2 与研究文档 frpc 骨架/当前边界同步——明确 **3011
  不再作为本机的公网/彩排 Web 目标**（M14-156 历史证据中 39998
  一次性绕行措辞原样保留）。
- 测试：test_edge_deployment_templates（frpc localPort 锁 3012）、
  test_public_edge_prepare / test_public_edge_package /
  test_frpc_windows_controller（manifest fixture web_port 3012）、
  test_public_edge_rehearsal（默认断言/preflight URL/plan 文案全部
  3012；--host-web-port 覆写与负例覆盖不变）。
- 诚实边界：**配置/docs/tests 对齐切片——不是公网部署、不构成
  production_public_ready、不改变生产边缘设计**。生产监控/soak 端点
  （production_monitor/soak_rehearsal 的 3011 目标）与
  env.production-recovery 的 AIOS_WEB_PORT=3011 属监控/生产 compose
  域语义，未在本切片范围内触碰，留待独立评估。开发回合零 Docker、
  零生产变更；回滚 = 还原本 commit（frpc 目标回到 3011 语义）+
  网关 uninstall（M14-157 §3D）。

## M14-157 — 生产 Web 回环网关 controller（本地恢复路径，不部署）

- 新增 `tools/ops/production_web_gateway.py`（纯标准库；子命令
  **plan / status / install / uninstall**，默认 plan 零写入零探测零
  Docker）。问题（supervisor 实证）：生产 Web 容器
  `aios-m14-03-production-rehearsal-web-1` 在
  `aios-m14-03-production-rehearsal_default` 网络上健康，但既有 host
  映射 `127.0.0.1:3011` 对 Docker Desktop 呈 TCP 空应答（API 8000
  正常）——网关以 pinned Caddy 容器加入同一生产 compose 网络
  `Caddy :80 → web:3000`，只发布 `127.0.0.1:<host-port>:80`，提供
  稳定可回滚的本地回环入口，**不重启/不重建既有生产栈**。
- **隔离与所有权**：镜像恒为 `docker.io/library/caddy@sha256:6aeddd44…`
  （与边缘模板同 digest）；容器名恒 `aios-production-web-gateway`；
  所有权标签 `io.aios.managed-by=production_web_gateway` +
  `io.aios.milestone=m14-157`；restart unless-stopped；只 attach
  生产 compose 网络；唯一 host 发布为回环端口。默认 host 端口 3012，
  **封锁** 3011/8000/39443 与生产 compose 全部 host 发布位
  （3000/5433/6379/7880/7881/7882-7892/8878/9000/9001）——畸形/
  越界/封锁端口稳定类别 port-invalid fail-closed（无 traceback、
  不回显原始输入）。
- **fail-closed 契约**：install 需 `--execute` + 精确短语
  `INSTALL PRODUCTION WEB GATEWAY`（uninstall 需
  `UNINSTALL PRODUCTION WEB GATEWAY`）——缺一即 confirm-gate 非零
  退出零副作用；install preflight 五门（Docker 可用/目标网络存在/
  生产 Web 容器 running+healthy/host 端口空闲/config-dir 契约：绝对
  路径·仓库外·路径链无符号链接·只允许 Caddyfile 幂等覆写）；同名
  容器已存在（无论归属，含自有漂移形态）一律拒绝——**绝不覆盖**；
  渲染原子写 + 写后自校验（HTTP-only :80、无 443/tls、上游恒
  web:3000）；装后 inspect 精确复核 image/labels/network/bind/port/
  restart + `GET /` 必须 200 才报 pass（校验/探测失败**不自动删除**，
  留 supervisor 处置）。
- **只读与回收**：status 只读分类 missing/installed/degraded（自有但
  漂移）/foreign（外来标签），零变更；uninstall 只删**精确自有**容器
  （`docker rm -f`），绝不删除配置目录与证据；missing 幂等、foreign
  拒绝。docker argv 白名单：仅 --version/network inspect/inspect/
  run/rm——**绝无 stop/restart/recreate 面向生产容器**。
- **证据与注入边界**：gateway-evidence.json + gateway-report.md 原子
  写（默认 gitignored
  `.verify/artifacts/m14-157-production-web-gateway/`）：result、
  host_port、upstream、容器事实、回滚指引；
  `production_public_ready=false` 恒不变；无 secret、无本机绝对路径。
  Docker 与 HTTP 探测全部经注入 Runner/Prober（测试零真实 Docker 零
  网络；RealRunner 对 docker 缺失统一转 returncode 127）。
- 新增模板 `infra/edge/production-web-gateway/Caddyfile.example`（与
  生产边缘 Caddyfile 的差异全部注释说明：HTTP-only、上游为 compose
  服务别名 web:3000、无 ACME/443）；runbook 新增 §3D。
- 测试：`services/api/tests/test_production_web_gateway.py`（63 项）——
  plan 默认零调用、确认门矩阵、端口默认/边界/畸形/封锁集、config-dir
  防线（含 Windows 安全 monkeypatch 符号链接链形态）、精确渲染与篡改
  拒绝、docker argv 白名单与 run 形状、preflight 六类失败、归属/漂移/
  外来分类、install 成功全链、装后校验与探测失败不自动删除、status
  四分类只读、uninstall 所有权纪律、证据边界。
- 边界：**本地回环恢复路径**——不修复 Docker Desktop 的坏 3011 host
  映射、不暴露任何公网流量、不改变生产边缘设计与公网验收口径；
  开发回合零真实执行（全部为注入 fake 的离线契约验证），未触碰任何
  运行中服务/容器/网络/任务/secret；`production_public_ready=false`
  不变。
- **Round 1（supervisor 三项修正，amend 进同一 commit）**：(1) **bind
  mount 精确校验补齐**——`gateway_facts` 新增 `{{json .Mounts}}` 装后
  检查：install 必须精确核对挂载 source == 渲染产物 Caddyfile（斜杠
  归一比较），形状（bind + 只读 + 目标 `/etc/caddy/Caddyfile` +
  basename）任一不符或 source 不一致 → degraded/verify-failed（不自动
  删除）；status 未给 `--config-dir` 时只做形状校验并**明示"未精确
  验证"**（加 `--config-dir` 可精确核对）——绝不虚报精确验证；证据只
  记脱敏事实（source basename + exact_source_verified，顶层
  exact_source_verified），**本机绝对路径绝不入证据**，失败路径也记录
  drift facts。(2) **evidence-dir 路径链防线**——显式与默认路径都先做
  逐组件符号链接检查（与 config-dir 同款，末段检查会漏符号链接父
  目录）；默认 gitignored `.verify` 路径保持放行。(3) **docker argv
  白名单运行时强制**——RealRunner 在触及 subprocess 前按
  ALLOWED_DOCKER_PREFIXES 五前缀（--version/network inspect/inspect/
  run/rm）放行，其余 argv 一律 returncode=126 拒绝（测试以 subprocess
  monkeypatch 证明 unsafe argv 绝不执行）；subprocess 超时 → 124、
  二进制缺失 → 127，均无 traceback。新增 16 项回归测试（bind source/
  形状漂移、status 精确/未验证双态、白名单/超时/缺省、evidence-dir
  符号链接父链真链+Windows 安全形态）。验证：套件 63→**79 passed**；
  ruff/py_compile/`git diff --check` 全净。

## M14-156 — 公网边缘本地彩排 supervisor（Caddy→frps→frpc→host 回环链路，不部署）

- 新增 `tools/ops/public_edge_rehearsal.py`（纯标准库；子命令
  **plan / execute / cleanup / status**，默认 plan 零变更零探测零 Docker）：
  把 M14-153/154/155 的可渲染部署包推进为**可执行的本地回环彩排**——
  probe → Caddy（唯一 host 发布 `127.0.0.1:39443`，HTTP-only）→ frps
  vhost → frpc → `host.docker.internal` 的家机 API(8000)/Web(3011)。
- **确认门 fail-closed**：execute 需同时满足 `--execute` 与精确短语
  `EXECUTE PUBLIC EDGE REHEARSAL`；cleanup 需 `--execute` 与
  `CLEANUP PUBLIC EDGE REHEARSAL`——缺一即稳定类别 confirm-gate +
  非零退出 + 零副作用（不探测、不写证据、不清理）。
- **只读 preflight**（execute 前置）：docker CLI 与 compose 子命令可用、
  家机 API `/health` 与 Web 入口 200、发布端口空闲、work-dir 契约成立；
  稳定错误类别（docker-unavailable / target-unreachable / port-busy …）
  供 supervisor 与测试分类断言。
- **work-dir 契约**（确定性、文档化）：仓库外、非符号链接、非文件系统根；
  已存在时只允许恰为本工具产物名集（docker-compose.yml/frps.toml/
  frpc.toml/Caddyfile/frps_token.txt——幂等覆写），任何外来条目/子目录
  拒绝，绝不盲写盲删无关目录。
- **一次性 token 纪律**：`secrets.token_hex(32)` 只写进 work-dir 的 0600
  文件（frps/frpc 只读挂载共享同值同源，token-from-file 不变量与生产
  同款），绝不打印、绝不进入日志/证据/命令行；证据只记长度事实。
- **隔离不变量**：compose project 恒为 `aios-m14-156-edge-rehearsal`
  （文件 `name:` 与 `-p` 双保险）；host 面唯一发布 `127.0.0.1:39443:80`
  （回环+高位）；Host 路由标签 `app.rehearsal.localhost` /
  `api.rehearsal.localhost`（RFC 6761 保留域）；镜像 digest pin（caddy
  2.11.4-alpine / frps v0.71.0 与生产同 digest，frpc v0.71.0 为
  2026-09-27 Docker Hub registry API 新核实）。
- **渲染自检 + scoped 清理**：up 之前对四产物做全部不变量 fail-closed
  复核（TLS force/token 文件/无 inline token/双标签精确集/回连目标/
  HTTP-only/项目名/唯一回环发布/摘要 pin）；execute 无论成败恒定按
  `label=com.docker.compose.project=<本项目>` 精确过滤清理本项目容器/
  网络 + 契约内 work-dir，**绝不触碰 aios-m14-03-production-rehearsal
  或任何其他项目**；cleanup 子命令可独立重放（中断恢复）。
- **证据**：`rehearsal-evidence.json` + `rehearsal-report.md` 原子写
  （同目录 temp+replace，失败保真无 .tmp 残留），成败路径都落盘；
  `public_ready` 恒 false；证据目录默认仓库 gitignored
  `.verify/artifacts/m14-156-edge-rehearsal/`，拒绝仓库 tracked 区。
- **Docker/网络边界注入**：平台命令经 Runner 协议、探测经 Prober 协议
  注入（对齐 M14-06/M14-155 windows_startup_task 纪律）——测试全部
  FakeRunner/FakeProber，零真实 Docker、零网络。
- 新增彩排模板 `infra/edge/rehearsal/`（compose/frps/frpc/Caddyfile 四
  example，与生产模板刻意差异全部注释说明：HTTP-only、vhost 走 compose
  网络隔离、frpc 容器形态 + host.docker.internal 回连）；runbook 新增
  §3C；研究文档快照刷新 2026-09-27（frp 109,639★、pangolin 22,930★
  AGPL-3/商业双许可、newt 1.17.0、chisel v1.12.0、rathole v0.5.0/2023、
  gost v3.3.0、cloudflared 2026.9.3、Headscale 44,144★ v0.29.4——
  结论不变：frp+Caddy 仍是生产主路径）。
- 测试：`services/api/tests/test_public_edge_rehearsal.py` 52 项——argv
  白名单/确认门矩阵、work-dir 安全矩阵、项目不变量、回环/高位端口绑定、
  清理只碰自己（标签精确过滤 + 受保护项目名绝不出现）、token 零泄漏
  （stdout/证据/命令行全扫）、证据原子性（失败保真/无 .tmp/tracked 区
  拒绝）、preflight 六类失败、命令边界注入。
- 边界：本地彩排是 HTTP-only/loopback-only 的链路验证——不构成公网
  部署、不证明公网生产可用；未触碰任何生产容器/服务/env/secrets；
  公网验收仍走 preflight + 人工 4G/5G 清单。
- **Round 1（supervisor 三项修正）**：(1) `cmd_execute` 的 `mutated`
  标志提前到 **work-dir mkdir 成功之后、chmod/render 之前**——任何
  render/chmod 失败都会进入 scoped 清理并删除契约内 work-dir，不再留
  半成品目录（新测试：注入 render 失败 → render-failed + work-dir 删除
  + cleanup 入档 attempted/work_dir_removed）；(2) `cmd_status` 对
  `docker network ls` 返回码同样 fail-closed（docker-unavailable，只读
  查询不猜测状态；新测试覆盖 ps 正常而 network ls 失败的组合）；
  (3) work-dir 与 evidence-dir 的符号链接防线升级为**路径链逐组件**
  检查（任何已存在组件是符号链接即拒绝，先于 resolve() 执行；缺省
  叶/父目录仍合法）——新增真实中间组件符号链接测试与 Windows 安全
  monkeypatch is_symlink 双形态测试。验证：套件 52→**58 passed**、
  六套件合跑 **306 passed + 3 skipped**、ruff/py_compile/
  `git diff --check` 全净。
- **Round 2（supervisor 焦点修正）**：新增 `--host-api-port`/
  `--host-web-port`（1..65535，默认 8000/3011；畸形/非数字/越界/相同
  端口稳定类别 `port-invalid` fail-closed，无 traceback、零副作用、
  错误不回显原始输入）——仅用于已文档化的本地 Docker stale-port-forward
  绕行（生产容器内部健康但既有 host 映射 TCP 空应答；不重启/不重建
  生产）。host.docker.internal 固定，**无 host/address/URL 覆写面**；
  入口恒为 39443。端口线程化贯穿：preflight URL、frpc 渲染（localPort
  精确替换 + 出现次数恰一次校验）、渲染自检目标集、证据 targets
  （显式记录 api_port/web_port/defaults_used——覆写端口上的 pass 不
  伪装成对默认映射的验证）、markdown 目标段与 plan/status 输出。
  新增 15 项聚焦测试（默认值/有效覆写/无效覆写矩阵/preflight URL
  构造/frpc 目标校验/证据端口记录/plan-status 呈现）。验证：套件
  58→**73 passed**、六套件合跑 **321 passed + 3 skipped**、ruff/
  py_compile/`git diff --check` 全净。
- **Round 3（supervisor 实跑修正——镜像源）**：supervisor 真实执行发现
  compose 失败仅因拉取 frpc 镜像：本地 daemon 镜像加速器按白名单拒收
  `docker.io/fatedier/frpc`（DaoCloud allowlist），直连 Docker Hub 超时。
  经官方研究与 registry 核实：`ghcr.io/fatedier/frpc:v0.71.0` 是 frp
  **官方** GHCR 镜像（官方 release 文档列明，非第三方镜像），OCI index
  digest 与 Docker Hub 官方镜像逐字节一致
  （`sha256:99ece6a2b62cfc68731e0df289af804ff1c699911cfc47871856434f1d6d53ee`，
  该精确 digest 本地已成功拉取）。彩排 compose 模板仅改 frpc 服务镜像
  引用为该 GHCR 地址（caddy/frps 与生产边缘模板零改动）；新增测试
  断言精确官方 GHCR frpc 引用 + digest，并保持三镜像 digest-pin 不变量。
  验证：套件 73→**74 passed**、六套件合跑 **322 passed + 3 skipped**、
  ruff/py_compile/`git diff --check` 全净。
- **Round 4（docs-only 收口——supervisor 真实彩排证据回填）**：supervisor
  在 commit `aa35929509a4c742c06fc12279566701726fe601`（R3 后）真实执行
  Docker 彩排并通过：API 默认 `127.0.0.1:8000`、Web 一次性临时 host 映射
  `127.0.0.1:39998` 绕行（既有生产 3011 映射 TCP 空应答而 Web 容器本身
  健康；临时映射彩排后即弃用）、Caddy 入口 `127.0.0.1:39443`；
  `app.rehearsal.localhost/` 与 `api.rehearsal.localhost/health` 双路由
  200；compose 起 Caddy+frps+frpc；scoped 清理移除 3 容器 + 1 网络 +
  work-dir；证据 `result=pass`、`public_ready=false`、
  `defaults_used=false`。证据哈希（全值见 runbook §3C 证据注记）：
  rehearsal-evidence.json =
  `D833D8D4DC7239B2174A6FBFFBDEDB51E4E332C317049B8D15C98E12C5267D9E`、
  rehearsal-report.md =
  `06501A69404B4656CDC8567B0B2B341658A89168F7B4C4E6551700D7B029CECB`。
  诚实边界：只证明本地回环彩排链路（Caddy→frps→frpc→家机 API/Web）——
  无真实域名/VPS/DNS/公网手机验收，不宣称公网生产可用。

## M14-155 — 边缘部署操作包与 frpc 控制器（可交接、不部署）

- 新增 `tools/ops/public_edge_package.py`（零第三方依赖；零网络零服务）：
  对 M14-154 渲染产物做 **inspect / seal / verify**。inspect/seal 复检全部
  内容不变量（Caddyfile 四站点为真实域名不回落 example.com、frpc
  serverAddr 公网 IPv4、frps vhost 仅 loopback + TLS force + token-from-file、
  家机侧只回连 127.0.0.1 且无 inline token、.env 的 TURN secret 仍是显式
  回填标记、PREFLIGHT 人工清单完整）+ 同款高熵审计（许可 token 从产物
  自身路径值精确推导）；seal 原子生成 **SHA256SUMS**（五产物全覆盖）与
  **DEPLOYMENT_PACKAGE.md**（交接说明：诚实边界 + VPS 侧/家机侧清单，
  明确真实命令由 supervisor 在取得真实资源后执行；字节确定——同一渲染
  恒产同文）；verify fail-closed（哈希漂移/条目漂移/未知名或重复 SUMS
  条目/交接文档漂移全部拒绝）。目录防线：仓库外、非符号链接、条目恰为
  预期集（五件/七件）、非常规文件拒绝。
- 新增 `tools/ops/frpc_windows_controller.py`（对齐 M14-06
  windows_startup_task 纪律）：家机 frpc 计划任务 `AIOS-Edge-FRPC` 的
  **preflight / plan / status / install / uninstall**。preflight 校验显式
  frpc.exe（命名/常规文件）与渲染配置（公网 serverAddr/TLS/loopback
  后端/token 仅文件引用且复用 prepare 的 token 文件校验——0600/UTF-8/
  长度/非占位，内容绝不读取）；plan 打印 `frpc.exe verify -c` 等计划命令
  不代跑；install 前必只读查询、同名任务（无论归属）一律拒绝、经显式
  XML（LeastPrivilege + 归属标记 Description）创建；uninstall 只删
  Description 精确等于 `urn:aios:m14-155:edge-frpc-controller` 的自有任务
  （XML 命名空间感知归属判定 + DOCTYPE/ENTITY XXE 防护）；install/uninstall
  需精确确认短语 `INSTALL-AIOS-EDGE-FRPC` 且 `--execute`（缺一即 dry-run
  零写入）；绝不枚举/触碰任何其他计划任务。平台命令经注入 Runner——
  测试全部 FakeRunner，绝不触碰真实 schtasks。
- 测试：`services/api/tests/test_public_edge_package.py`（19 项：inspect
  边界/不变量矩阵、seal 确定性、verify 漂移矩阵、交接文档诚实边界语句、
  CLI）+ `test_frpc_windows_controller.py`（23 项：preflight 失败矩阵、
  plan 零执行、install/uninstall 确认短语与归属纪律、status 分类含
  DOCTYPE 防护、命名空间包双模块类同一性修正）。runbook 新增 §3B。
- 边界：零部署零网络探测零服务启停；不读任何真实 env/secret 文件；
  没有真实域名/VPS/DNS/4G 验收前仍不宣称公网生产上线。
- **Round 1（supervisor 六项修正）**：(1) token 引用改为**仅元数据**校验
  （`_validate_token_reference`：路径形态/逐组件+末段非符号链接/常规文件
  存在/POSIX 0600；**绝不 open/read 内容**——弱值/UTF-8 由 prepare 渲染时
  担保 + plan 的 `frpc.exe verify -c` 运行期复核），补非 UTF-8/极短 token
  仍通过 + 缺失/symlink 拒绝回归；(2) 计划任务 XML 改为 **BootTrigger
  （+PT30S 延迟）/ RestartOnFailure×3 / S4U / LeastPrivilege**（原
  LogonTrigger + planned_commands 展示不执行的 `/SC ONSTART` 不一致已修），
  planned install 说明与 XML 方式一致，测试锁定全部五项 XML 不变量 +
  绝对路径入 Command/Arguments；(3) install 装后**只读验证**——Create
  returncode 0 后必再 query 一次并校验 Description 归属 + Exec Command/
  Arguments 精确匹配（被篡改/缺失 → 验证失败报告差异，不做自动删除）；
  (4) `--frpc-exe`/`--config` 必须**绝对路径**（相对路径使计划任务动作
  不可解析）；(5) `.env` 解析**拒绝重复键**（不同 dotenv 覆盖语义不一致）；
  (6) 零网络/零真实 schtasks/零 secret 读取不变。验证：新工具两套件
  **51 passed** + 邻域三套件 **195 passed + 3 skipped** + ruff/py_compile/
  `git diff --check` 全净 + 新增行扫描 334 行 **0 hits**。

## M14-154 — 边缘部署准备与渲染（public_edge_prepare，fail-closed 不部署）

- 新增 `tools/ops/public_edge_prepare.py`：显式 JSON manifest 驱动的部署
  准备/渲染路径（`--check-only` 零写入 / `--render` 原子写出 / 可选
  `--dns-check` 只读核对），复用 M14-153 preflight 的 origin-only 解析与
  TURN host-only 校验。**只允许 secret 文件引用**：内联 secret 键名策略
  （token/secret/password/passphrase/private_key/api_key 且非 *_file）+
  高熵值扫描（≥32 hex / 40+ base64 形态）双防线；manifest 结构校验
  （schema/环境枚举 cn-production|hk-beta/acknowledge_real_inputs===true/
  重复键拒绝/64KB 上限/非 UTF-8 拒绝且错误只含类别）。
- 校验矩阵：VPS 公网 IPv4（全局可路由，拒私网/回环/链路本地/CGNAT/
  RFC 5737/IPv6）、四个公网 HTTPS origin（443 端口强制、origin-only 无
  path/query/userinfo、DNS 域名形态拒 IP 字面量、五主机去重）、TURN 主机
  （host-only + 域名形态）、ACME 邮箱、家机 Web/API loopback 端口对
  （1024-65535 且互异）、输出目录（显式且必须在仓库外）、VPS secret 目录
  （绝对路径）、四个本地 secret 文件（存在/常规文件/非符号链接/UTF-8/
  长度 ≥32/非占位形态；POSIX 下另要求 group/others 无权限；错误绝不回显
  路径或字节——承接 M14-153 Round 4/5 脱敏契约）。
- 渲染：Caddyfile（域名/邮箱替换）/ `.env`（TURN secret 为显式回填标记，
  **绝不落值**）/ `frps.toml`（即模板最终态）/ `frpc.windows.toml`
  （VPS IP + 家机 token 路径替换）/ `PREFLIGHT.md`（真实端点验收命令 +
  7 项人工清单）——同目录 temp+`os.replace` 原子写、0600/0644 安全模式、
  同一 manifest 渲染字节确定；写前自审计（任一产物含 secret 内容或高熵串
  即中止），渲染产物只落仓库外目录（遏制测试锁仓库工作树零变化）。
- 新增格式样板 `tools/ops/public_edge_prepare.example.json`（全占位值，
  本身必被校验拒绝——诚实边界：占位值不得进入渲染）与聚焦测试
  `services/api/tests/test_public_edge_prepare.py`；runbook 新增 §3A
  （manifest → check-only → render → 部署 → preflight → 回滚 全流程）。
  **Round 2 四缺口加固**：(1) 内联 secret 拒绝作用域感知化——secret 形态
  键名只允许出现在 local_secret_files 内部（顶层 frps_token="低熵值"
  这类并存形态被拒且不回显值），并按 schema 白名单拒绝未知顶层键
  （仅可选 notes 豁免）；(2) 渲染目标预检 validate_render_target——拒绝
  文件系统根/仓库根/符号链接目录与符号链接产物、已存在目录必须只含恰好
  五个预期产物名（多余条目拒绝，同名幂等覆写保留），symlink 判定先于
  resolve；(3) 路径注入防线——本地 secret 路径（盘符冒号/斜杠/字母数字/
  空格/._-）与 VPS POSIX 路径（字母数字/._-/）分别限定字符集并拒 `..`
  段，渲染后 frpc TOML 强制 tomllib 自解析；(4) 渲染自审计高熵策略与
  manifest 对齐（40+ base64 形态兜住精确匹配漏网；含 `/`/`\` 的路径形态
  token 豁免并文档化，hex 类不豁免）+ secret 文件超 4096 字节显式拒绝
  （不再静默截断）。**Round 3**：(1) 本地 secret 路径放行**普通空格**
  （真实项目根 `D:/AI Learning OS/...` 可用；首尾空白/制表符/换行/控制
  字符仍拒，引号/$/#/反引号/../URL/symlink/非常规文件拒绝面不变；
  渲染含精确解析路径且 TOML 可解析）；(2) 熵审计 fail-closure——移除
  "含斜杠即豁免"类别放宽（标准 base64 secret 常含 `/`），合法渲染长
  路径改为**精确整串净化**（许可 token 先替换后扫描，静态豁免仍需
  逐串登记）。验证：三套件 196 passed（--basetemp 本身含空格，端到端
  实证空格路径）+ ruff 全净 + `git diff --check` exit 0。**Round 4
  （CI run 36250441740 修复）**：(1) 本地 secret 路径校验**平台感知**——
  Windows 保持绝对盘符契约，POSIX（CI/Linux 开发）放行绝对 `/` 路径；
  symlink 检查移到 expanduser 后原路径、**先于 resolve()**（先 resolve 会
  跟随末段符号链接把 symlink 藏掉）；注入字符/首尾空白/`..`/URL/非常规
  文件拒绝面两平台不变，路径中部空格两平台均放行。(2) 熵值扫描把文档化
  非_secret 路径字段（local_secret_files/output_dir/vps_secrets_dir——
  Linux CI 的长绝对路径会构成 40+ 连跑）按**精确根键**排除，notes 与其余
  值仍全量扫描，不引入斜杠类别豁免。(3) 回归：长 POSIX output_dir、
  POSIX secret 全链路进可解析 TOML、末段 symlink 拒绝（可建 symlink 时）、
  越平台形态拒绝；Windows 空格路径回归保留。验证：三套件 198 passed +
  2 skipped（POSIX 专属用例在 Linux CI 执行）+ 全量 services/api 于本机
  默认临时目录全绿（带空格 basetemp 全量在本机病态缓慢——8%/3.3 分钟、
  投影 ~41 分钟，沿用 M14-153 R3 已认定不可行口径）+ ruff 全净 +
  `git diff --check` exit 0。**Round 5（CI run 36252337283 修复，仅测试
  夹具）**：secret 夹具统一经 `_write_secret` chmod 0600（POSIX CI 默认
  0644 会被生产权限门拒绝——夹具满足契约而非削弱校验；二进制/越界体积/
  POSIX 往返/symlink 真身等 7 处直写夹具全部收编）；注入/空白边界夹具
  平台正确化（Windows 盘符 / POSIX 绝对基底，命中的是注入字符/.. 判定
  而非越平台形态判定）；新增 POSIX 权限门显式回归（0644 拒 / 0600 过，
  Windows 跳过）。生产校验零改动。验证：三套件 195 passed + 3 skipped
  （空格 basetemp；3 skip = POSIX 专属，Linux CI 执行）+ 全量
  services/api 默认临时目录全绿 + ruff 全净 + `git diff --check` exit 0。
  零部署、零服务启停、本轮零推送（本地提交）。

## M14-153 — 公网边缘部署基础（VPS + frp + Caddy + LiveKit/coturn 模板与验收）

- 新增 `infra/edge/` 边缘栈模板全套（VPS-only，家机永不出网入站）：
  `frps.toml.example`（token 从文件读——`auth.tokenSource.type="file"`，
  与 inline `auth.token` 互斥；`transport.tls.force=true`；vhost 8080 经
  `proxyBindAddr=127.0.0.1` 只绑 loopback，唯一入口是本机 Caddy）、
  `frpc.windows.toml.example`（token 文件 + TLS 显式开启 + customDomains
  占位域 + 家机侧只回连 127.0.0.1）、`Caddyfile.example`（四站点 ACME 自动
  HTTPS、api 限请求体 64MB、安全响应头、app/api→frps vhost 8080 /
  livekit→7880 的 loopback 路由、download 静态分发）、
  `livekit.edge.yaml.example`（signal 7880 只绑 loopback、媒体 UDP
  60000-60100、内嵌 TURN 显式关闭、`use_external_ip: false`——v1.13.7
  官方 config-sample 明示 node_ip 仅在该开关 false 时生效，与 compose
  必传的 `--node-ip` 配套；Round 3 修订）、`docker-compose.edge.example.yml`
  （四服务；caddy/frps/livekit host 网络、coturn 复用 `infra/coturn/`
  entrypoint 全套 fail-closed 校验；全部必填变量 `:?` 无默认兜底；LiveKit
  API 凭据经官方 `--key-file` 部署密钥文件注入（`cmd/server/main.go` flag +
  `key_file` 0600 权限硬校验均源码核实；**不用** `--keys`/env——进程参数
  零 secret 暴露，测试禁止该形态回归）；三个新
  镜像 + coturn 均 digest pin——Docker Hub registry API 2026-09-26 核实
  （caddy:2.11.4-alpine / frps:v0.71.0 / livekit-server:v1.13.7，Round 3 升级——GitHub tag v1.13.7 与 Docker Hub digest 双核实）、
  无 `:latest`）、`.env.example`（含 TURN secret 同源双槽位五步部署清单与
  `test "$(cat ...)" = "$AIOS_EDGE_COTURN_TURN_SECRET"` 自检）、
  `download-manifest.example.json`（SHA256/版本清单模板，sha256 全占位、
  未签名产物只留 `pending_unsigned`）。
- **LiveKit 外部 coturn 联动语法核实与定案**：外部 TURN 通告走
  `rtc.turn_servers[]`（`host/port/protocol/secret_file`，LiveKit 按 TURN
  REST 算法 HMAC-SHA1 派发 turns 凭据；官方
  `pkg/service/roommanager.go` + `pkg/config/config.go` 源码核实），**不**
  使用顶层 `turn:` 块（那是内嵌 TURN 开关，启用会与外部 coturn 抢 5349）；
  研究定版以 `docs/PUBLIC_EDGE_DEPLOYMENT_RESEARCH.md` 随分支入库并按此
  修订（保留候选决策矩阵与官方链接）。
- 新增公网验收 preflight `tools/ops/public_edge_preflight.py`：只打**显式
  提供的公网端点**（无任何内置默认目标；保留域含子孙域/loopback/私网/
  RFC 5737/http/userinfo 一律拒绝；直连禁代理）。检查面：TLS 证书链（受信
  CA + 域名匹配 + 剩余 ≥14 天）、`/health`、CORS 精确回显 + 凭据、登录
  Set-Cookie（Secure + SameSite=None + HttpOnly，值绝不回显）、LiveKit
  signal + 真实 WSS 101 升级握手（需 token 文件）、TURN/TLS 未认证
  Allocate 必须应答 401（STUN 应答解析校验 magic/txid/ERROR-CODE）、
  安全响应头（HSTS≥180 天等）。手机 4G/5G 验收为人工清单（7 项），
  `--mobile-attested-file` 逐项签认前整体只到 manual_pending（exit 3），
  绝不宣称生产可用；exit 0/1/3 语义锁定。输出 JSON 报告原子落盘、不含
  secret/绝对路径。**Round 4 泄漏加固**：端点输入 origin-only（userinfo/
  query/fragment/path 一律入口拒绝）；集中脱敏助手 `_safe_endpoint_display`
  从解析结果重构 canonical scheme://host[:port] 展示（绝不截取原文），
  URL 相关异常/网络错误/报告 endpoints 全部只含 canonical 值；
  TURN 主机 host-only 校验（拒 scheme/path/userinfo/query）；secret 文件
  读取错误只透出错误类别不回显路径——附 10 项泄漏回归（凭据密码/query
  token/path 不出现于消息与报告）。
- 新增 fail-closed 测试两套件（`services/api/tests/
  test_edge_deployment_templates.py` + `test_public_edge_preflight.py`，
  89 项全绿）：token-from-file、TLS force、loopback-only vhost 路由、
  无 inline/default/弱 secret（32+ hex 扫描剥离 digest pin + 开发占位
  黑名单）、域名/IP 占位白名单扫描、Caddy/frp/LiveKit/coturn 四方端口
  两两零冲突且与配置文件逐项对账、compose 渲染（必填变量齐全成功/
  任一缺失即失败点名）、公网主机拒绝矩阵（含 supervisor Round 1 修复的
  `foo.example.com`/`foo.invalid` 子孙域回归）、CORS/cookie/STUN 判定、
  人工签认行为、exit codes、源码契约（ast 常量扫描证无默认端点/无硬编码
  IP）、本机回环行为面（直连 opener 可达 + 非 TLS 端口证书验证必失败）。
- 新增运维手册 `docs/PUBLIC_EDGE_DEPLOYMENT.md`（VPS 初始化/DNS/Caddy
  ACME/frp 与 Windows frpc 服务/LiveKit+coturn 含 DNS-01 TURN 证书/两层
  防火墙与安全组一致表/生产 env 与 Web 重建/preflight 验收/监控/备份/
  回滚/变更纪律）与移动分发清单 `docs/MOBILE_DISTRIBUTION.md`（Android
  release keystore 外置、Harmony AGC 链条、PWA；诚实边界——debug APK 与
  unsigned HAP 不满足公开分发条件，`pending_unsigned` 如实展示）。
- **边界**：本切片零部署、零容器启停、零外网请求（测试全部离线或本机
  回环；docker compose 仅 `config` 渲染）；不修改既有 auth/release 门
  （harmony preflight `--expect-unsigned` 契约原样）；真实域名/VPS/DNS/
  TURN 证书/Android keystore/AGC 材料未落地前不宣称公网生产可用
  （runbook §1 外部资源清单）。

## M14-151 — 发布审批 DRAFT 底稿生成器 release-approval-draft

- 为 11 门 readiness 契约（M10-11+M14-73）新增 fail-closed 的
  **release-approval-draft** CLI 助手（`python -m app.ops.cli
  release-approval-draft --evidence-dir <path> [--output <artifacts路径>]`，
  实现 `services/api/app/ops/release_approval_draft.py`）：只读计算当前
  证据目录内全部**可绑定门**（除 release-approval 外 10 门，含 optional
  turn-tls——在场即绑定、缺席只进 gate_evidence_missing 不进
  required_coverage_gaps）的 SHA-256 底稿，如实列出缺席门与必需覆盖
  缺口，透出 release-readiness 门状态**诚实子集**（gate_statuses 逐门
  required/status + summary 计数 + not_pass_required/optional +
  optional_scope_note）——底稿任何位置不含 release_ready/
  production_ready（永不作放行结论）；门状态只消费
  run_release_readiness 既有评估结果（零语义重复），与 cutover-evidence-pack
  approval-draft（M10-16）同构。
- **DRAFT 不可审批边界（fail-closed 改名防线）**：`_eval_release_approval`
  新增对任一底稿保留元数据字段（`APPROVAL_DRAFT_RESERVED_FIELDS`，13 个：
  draft/manual_fields_required/confirmation_required/gate_evidence_missing/
  required_coverage_gaps/gate_statuses/readiness/load_problems/
  approval_file_present/generated_at/notice/tool/evidence_dir）的审批记录
  一律判 malformed——即使补齐 gate 自声明与全部人工字段、哈希精确匹配
  也不放行；底稿输出人工必填字段清单（八字段 REPLACE-ME，绝不代填/
  代签/代批）。CLI 护栏：`--output` 文件名恰为 release-approval.json
  一律拒绝（绝不创建或修改审批文件）、不得位于证据目录内、artifacts/
  temp gitignore 边界 + 原子落盘（symlink 拒绝、失败不打印底稿正文）。
  安全边界不变：不连 DB/网络/API、不读环境变量、无 --yes 形态、
  零生产触碰、输出零敏感（load_problems 只报字段路径）。
- 验证（worktree 基点 bed280d，canonical uv venv CPython 3.12.14）：
  新增 37 个测试（test_release_approval_draft.py 23 个：精确哈希/缺席门/
  optional turn-tls 双向/门状态一致性/零 release_ready/DRAFT 语义/审批文件
  不动/底稿原样改名 malformed/补齐字段保留元数据仍 malformed/单保留字段
  拒绝/保留字段集同步守卫/零敏感回显/只读/毒化 env/CLI 注册-分发-缺参-
  护栏-原子写-改名拒-证据目录内拒-写入失败静默/AST 零 env-DB-网络/
  UTC 时间戳；test_release_readiness.py +14：13 保留字段逐个 parametrize
  拒绝 + 无保留字段合法审批回归锚）；聚焦+邻接七套件
  （approval-draft/readiness/closure-manifest/cutover-pack/cutover-rehearsal/
  cockpit/gap）**355 passed**；另 readiness 依赖面其余七套件 419 passed /
  1 skipped 零回归；ruff All checks passed；py_compile 过；真实子进程
  CLI 冒烟（生成/原子写/改名护栏 exit 2 零文件）；变更行秘密扫描 0 真实
  命中（2 处为既有同款毒化 marker 变量引用）、本地绝对路径 0 命中、
  U+FFFD 0 命中；`git diff --check` 干净。
- 诚实边界：本切片是工具+测试实现，不产出 canonical 发布证据（无
  evidence README 新增）；DRAFT 底稿在任何情况下都不构成审批、签署或
  放行；release-approval 门维持 human-only。

## M14-149 — current-main 发布证据刷新（PR #236 后）

- 在当前 main `c948931b`（PR #236 merge）上真实重执行两 code-bound 门
  并刷新发布证据链（docs-only 入库；canonical 原始证据 gitignored）：
  **ci-main** run **36213290023**（run_number 595，push/main 唯一、
  completed success、5/5 jobs 精确集合全绿）断言驱动程序化派生
  （`da80ae9c…`）；**release-check** 干净 c948931b 隔离环境（uv venv
  CPython 3.12.14 + npm ci 411 packages）full 重跑 all_green 10/10
  （pytest **5084 passed / 33 skipped**，较 M14-146 +30 = 区间
  searxng egress recovery 28 + compose profiles 2 真实测试面增长
  对账；e2e 5 步 1210ms；alembic head 仍 0027_audit_chain）。
- **provider-smoke 升级为只读登记当前真实聚合**：M14-148 恢复轮
  真实重跑产物 `artifacts/temp/provider-smoke/20260926T0106/`
  （`d589181e…`，564 bytes，聚合 2026-09-26T01:14:14Z；三输入
  search 7496ms / local-voice 18442ms / llm 12213ms 逐份 schema/pass/
  时间自洽核验，三份失败 attempt envmiss/querymiss/timeout 如实
  保留且核验未改写）哈希锁定逐字节复制，取代 M14-146 复用的
  M14-117 旧聚合（`029ee84f…`）——新真实证据登记、非改写历史；
  本切片零冒烟执行、零 provider 接触。**long-soak** 按契约只读
  哈希锁定复用（`d939c652…` 同源同哈希，不重跑 soak，原始窗口
  2026-09-22→23（m14-70 栈、早于生产切换）显式保留、不制造新窗口）；
  production-state 六源 6/6 哈希 MATCH 后原样 staging，
  evidence-cockpit 聚合 **cockpit_ready=true、blockers=[]、
  pass=9/missing=2**，两 code-bound 门 current（声明头均 c948931b）。
- 验证：聚焦契约测试 407 passed；ruff All checks passed；
  SHA256SUMS 28/28 OK；JSON 契约断言 22 项全过；秘密扫描 0 命中；
  新增行秘密/本地绝对路径/U+FFFD 扫描 0 命中；`git diff --check`
  干净。
- 诚实边界：`release_ready=false` / `production_ready=false` 恒不变
  （release-approval human-only 从未发生）；零生产触碰、零部署、
  零 provider/soak 重跑、不安装 M14-141 scheduler；证据
  `docs/evidence/m14-149-current-main-release-evidence/README.md`。
- 交付状态（M14-150 回填）：已随 **PR #237** 合并 main——head
  `440bc2b9b1329bebed1b7cca8b255b019f058e56`、merge/current main
  `f0647b3460957553e167c262aa66f494947b1ed5`，PR CI run `36215485023`
  5/5 jobs success，post-merge main CI run `36215740760` 5/5 jobs
  success。证据边界：本条目全部 code/test/hash 证据仍绑定任务基点
  c948931b 与 head 440bc2b；f0647b3 相对 c948931b 仅引入 docs merge
  （5 文件全在 docs/），docs-only 合并与状态回填不触发证据重跑、
  不开启无限 docs-only 刷新循环。

## M14-148 — provider readiness recovery Round 1（SearXNG 直连出网恢复默认 + 出站恢复 helper）

- 把「SearXNG 直连出网 = 可恢复的生产默认」落为三层仓库事实（M14-147
  实证 search blocked 于容器出站被部署 env 代理槽位固定在坏 SOCKS
  路径，宿主直连正常）：`infra/env.production-recovery.example` 新增
  代理三槽位注释形态文档（非 PIN_KEYS，缺省/空/注释 = 直连）；
  `infra/docker-compose.yml` searxng 服务注释补恢复口径（纯注释，
  与模板双载防漂移）。
- 新增 `tools/ops/searxng_egress_recovery.py`：幂等、fail-closed、
  零子进程（AST 源码契约）的出站恢复 helper——键名 only 验证
  （importlib 复用 production_recovery.PIN_KEYS 单一事实源，九键
  exactly preserved）、激活非空代理槽位行转固定标记注释形态（值
  保留 gitignored 文件内绝不回显，NO_PROXY 刻意不动，其余行逐字节
  不变，写后重验）、`--dry-run` 只读计划；**修正轮补三个写纪律
  契约**：严格 UTF-8 fail-closed（非 UTF-8 字节在任何写入之前
  exit 1 拒绝，不回显解码内容，两路径文件字节逐字节不变）、
  原子替换写（`_atomic_write_text`：同目录 mkstemp → 严格 UTF-8
  写 + flush + fsync → 权限位复制（平台支持时）→ `os.replace`，
  成功路径零 `.tmp` 残留）、失败保真（任一步失败 → 临时文件清理、
  原文件逐字节不变、可见 exit 1——secret 文件绝不承受半写状态）；
  Round 1 无任何服务生命周期能力（容器 recreate 是 Round 2 获准
  动作）。
- 测试：新增离线契约套件 `test_searxng_egress_recovery.py`
  （Round 1 23 项 + 修正轮 5 项 = 28 项：PIN_KEYS 单一事实源/
  fail-closed 键名验证/幂等/dry-run 零写入/值零回显探针/
  **非 UTF-8 两路径 fail-closed（字节不变 + 零 U+FFFD 回显）/
  诱导 os.replace 失败保真（原文件不动 + 零 .tmp 残留）/
  成功路径零残留 + 权限位保留**/行分类矩阵/源码 AST 契约/
  模板契约）；`test_compose_profiles.py` 扩展 env-file 通道两回归
  （禁用/空 = 渲染恒空直连 + 九键插值照常；激活 = 透传对照）。
- 验证（修正轮全部重跑）：聚焦 28 passed + 渲染 16 passed/1
  skipped + 相关 7 套件回归 165 passed/2 skipped（六套件口径
  对账 Round 1 144/1 + 5 = 149/1）+ ruff + py_compile +
  `git diff --check` + 新增行扫描真实凭据/本地路径 0 命中（secret
  赋值形态 3 行命中均为测试离线伪标记 fixture；U+FFFD
  仅测试源码 2 行有意探针字面量）；真实 env 只读 dry-run 留档
  （九键齐全、两代理槽位非空待禁用；**worktree 缺 env 场景实测
  exit 1——修正轮更正 Round 1 证据误记的 exit 0**，存档补记
  exit-code 行）。
- 诚实边界：live 生产 Round 1 零修改（零容器/env 写入/模型加载/
  进程触碰）；provider 门仍 blocked（search upstream_failure、
  llm model_absent）；`release_ready=false` /
  `production_ready=false` 恒不变。证据
  `docs/evidence/m14-148-provider-readiness-recovery/README.md`。

## M14-146 — current-main 发布证据刷新（PR #233 后）

- 在当前 main `239b881`（PR #233 merge）上真实重执行两 code-bound 门
  并刷新发布证据链（docs-only 入库；canonical 原始证据 gitignored）：
  **ci-main** run **36168686272**（run_number 588，push/main 唯一、
  completed success、5/5 jobs 精确集合全绿）断言驱动程序化派生；
  **release-check** 干净 239b881 隔离环境 full 重跑 all_green 10/10
  （pytest **5054 passed / 33 skipped**，较 M14-125 +499 = 区间
  drift-watch 族等真实测试面增长对账）。
- provider-smoke/long-soak 按 M14-125 契约只读哈希锁定复用
  （`029ee84f…` / `d939c652…` 同源同哈希，不重跑 provider/soak，
  原始时间边界显式保留）；production-state 六源 6/6 哈希 MATCH 后
  原样 staging，evidence-cockpit 聚合 **cockpit_ready=true、
  blockers=[]、pass=9/missing=2**，两 code-bound 门 current。
- 验证：聚焦契约测试 407 passed；ruff All checks passed；
  SHA256SUMS 25/25 OK；JSON 契约断言 22 项全过；秘密扫描 0 命中；
  新增行秘密/本地绝对路径/U+FFFD 扫描 0 命中；`git diff --check`
  干净。
- 诚实边界：`release_ready=false` / `production_ready=false` 恒不变
  （release-approval human-only 从未发生）；零生产触碰、零部署、
  零 provider/soak 重跑；证据
  `docs/evidence/m14-146-current-main-release-evidence/README.md`。

## M14-144 — alert secret 模板 + 生产 pin 文档同步

- 新增 `infra/env.production-drift-watch-alert-secret.example.json`：操作者
  webhook secret 占位模板（键集恰 `url`/`token`——`url` 必填（生产恒
  https），`token` 可选（真实文件可整键省略）；真实文件
  `infra/env.production-drift-watch-alert-secret.json` gitignored 不随仓）。
- `tools/ops/monitoring_alert_dispatch.py`（M14-119 共享实现）：
  `load_webhook_secret` 增模板占位值拒绝——值整体或 URL host 段为
  `<...>` 包裹恒拒（固定类别 `secret-placeholder-value`，值不回显），
  与 M14-06 production_recovery 模板占位语义同口径。
- 新增 M14-144 守卫测试 5 项（照抄模板原文被拒 + 占位形态矩阵逐项
  被拒 + 值不回显断言）于
  `services/api/tests/test_production_drift_watch_alert_dispatch.py`。
- `tools/ops/README.md` 三处同步：M14-06 pin check 六键→九键（九键
  全集点名，与 `production_recovery.py` `PIN_KEYS` 精确一致；保留
  M14-09 web tag 独立成键与 M14-38 三拓扑键溯源）；M14-135/M14-141
  secret 段补真实文件名/JSON 键集/token 可选语义/模板指向与占位拒绝
  （读者无需读源码）。
- 验证：邻居回归 dispatch+scheduler 合跑 238 passed（基线 233 + 新 5）；
  共享实现下游 M14-119/121/135-runtime/137 task+runtime 115 passed；
  ruff（默认 + F,E9）/py_compile/`git diff --check` 干净；新增行秘密
  与本地绝对路径扫描 0 命中；example 路径不被 .gitignore 忽略。
- 诚实边界：真实 secret 文件未创建，M14-141 安装与 webhook 送达仍
  阻塞于操作者 secret；零 Task Scheduler/Docker/服务/生产状态改动；
  `production_ready=false` 不变，release approval 仍 human-only。

## M14-142 Stage 2 — Harmony 后端冒烟三周期真实执行证据收口（docs-only）

- 2026-09-18：三周期 Pura 90（HarmonyOS 6.1.1(24) Beta1）模拟器真实执行证据（复用 M14-142 Stage 1 已合并的 `tools/harmony_release/backend_smoke_repeat.py`，零代码改动）——unsigned HAP（220008 bytes，SHA256 `0335E5BE…`，release_build exit 0）；`backend_smoke_repeat.py --cycles 3`：计划模式 exit 0（零子进程）；执行模式 exit 0，`status=ok`/`cycles_executed=3`/`subprocesses_spawned=3`/`fail_stopped_at=null`；三周期 `child_status=ok`/`child_exit_code=0`/`child_mutation_performed=true`/`child_failures=[]`，耗时 26.062/25.031/24.922s，每周期布局证据立即复制入 `cycle_<n>/` 子目录隔离归属。本收口回合为 docs-only 台账/README 修正：证据 README 按聚合 JSON 实际保留字段如实改写（不保留 `convergence_retries`/逐步明细/cleanup 细节，改声明为运行时控制台日志口径），ROADMAP/PROJECT_STATUS/CHANGELOG/DEVELOPMENT 各追加一条 Stage 2 条目；原始证据在 gitignored `.verify/m14-142-harmony-backend-smoke-stage2/`，不入仓。验证：全量 `pytest tests\harmony_release -q` + `git diff --check` + 新增行秘密/本地绝对路径/U+FFFD 扫描。本收口回合未重跑任何模拟器/后端/构建/hdc/容器/设备命令；unsigned HAP、模拟器非真机、loopback 后端非生产语义，`production_ready=false` 不变。

## M14-142 — Harmony 后端冒烟预热加固（Settings 收敛 + 结构化输入选择）

- `backend_smoke.py`：Settings 收敛加固——捕获布局无 TextInput（仍在
  首页）时，每个有界尝试内重试「设置」tab 点击并重抓布局，不再假设首
  次点击已生效；非收敛尝试记为 retry note（`convergence_retries`），
  仅当全部尝试耗尽才判 failure。
- 输入节点选择改为纯结构化：仅接受布局契约中的 `TextInput` 节点；
  Home 的「服务地址: http://…」Text 标签与 Settings 说明文字在任何情
  况下都不会被选为输入（删除按 URL 文本猜测的旧逻辑）。
- 聚焦假布局升级为真实结构形态（每节点带 `type`）；新增回归：尝试 1
  仍停留首页、尝试 2 重试后成功；服务地址标签永不被选中；无
  TextInput 的布局保持失败；非收敛尝试内 tab 必被重试。
- 边界：本切片不启动/不停止任何模拟器、后端或用户进程，不声明任何
  真机 Stage 2 运行；全部验证为注入式 fake 单元测试与静态检查。

## M14-142 — Harmony 后端冒烟重复周期包装器 Stage 1

- 新增 `tools/harmony_release/backend_smoke_repeat.py`：既有
  `backend_smoke.py`（M14-84）的 fail-closed 重复周期包装器（子进程复
  用、cycles 1..5、计划模式零子进程、fail-stop、周期证据子目录、聚合
  报告原子写、结构性白名单、脱敏 argv/路径、malformed 子结果记
  failure；退出码 0/1/2）。
- 新增 `tests/harmony_release/test_backend_smoke_repeat.py`：38 项聚焦
  契约测试（fake runner + 临时仓库，零真实子进程/零设备/零网络）。
- 验证：聚焦 38 passed；全量 `tests/harmony_release` 562 passed,
  1 skipped；ruff F,E9,W605 / py_compile / `git diff --check` 干净。
- 诚实边界：真实三周期模拟器执行属 Stage 2（本切片零运行时声明）；
  证据 `docs/evidence/m14-142-harmony-backend-smoke-repeat/README.md`。


All notable changes to the AI Learning OS project are documented here.
Format based on [Keep a Changelog](https://keepachangelog.com/), versions follow semver.

## [Unreleased]

### Added
- M14-141 Production Drift Watch 告警周期任务 readiness（工具/测试/文档切片，分支 `ops/m14-141-drift-watch-alert-scheduler`（独立 worktree `m14-141-drift-watch-alert-scheduler`，基于 supervisor 本地 sync-base `c2f0a27e5e84235e748b2c470c41fbe3aa7b73ca`——其 tree 与 merged remote main `220acd5485b01398b0b0cd0eb86b26e6d4a9ad77` 完全一致（任务书给定），实现者执行、Codex supervisor 监督，本地 commit 后 supervisor 审查与 remote 发布（push/PR/合并）在其后进行））：新增 `tools/ops/production_drift_watch_alert_scheduler.py`（plan/generate/status/install/uninstall）+ `tools/ops/run_production_drift_watch_alert_silent.vbs` + 契约测试 `services/api/tests/test_production_drift_watch_alert_scheduler.py`（106 项）+ `.gitignore` 追加 `infra/env.production-drift-watch-alert-secret.json`——把 M14-137 告警任务桥挂到隐藏周期计划任务 readiness 面的 readiness-only 管理器（**本切片零 schtasks 执行、零注册、零自然调度、零生产执行、零真实 webhook、零 secret 值读取；M14-127 watcher / M14-129 scheduler / M14-135 dispatcher / M14-137 任务桥与各 VBS / 既有计划任务语义零触碰**）。独立任务 `AIOS-Production-Drift-Watch-Alert` / `urn:aios:m14-141:production-drift-watch-alert`（与 M14-129/06/14/77 四任务零身份冲突，契约测试逐一 pin）；非重叠 PT15M 周期：StartBoundary `2026-01-01T00:05:00` 与 M14-129 watcher（00:00:00）恒差恰 300s——watcher 槽位 :00/:15/:30/:45 先产出原子写报告、告警桥 :05/:20/:35/:50 对已完整落盘的最新报告做分发判定（病态全超时 watcher 单轮 330s > 偏移 300s 时评估上一份完整报告，M14-137「最新合法 execute 报告」fail-closed 选择语义不变）；预算交叉 pin：间隔 PT15M 900s > 时限 PT10M 600s > M14-137 唯一 dispatch 子进程预算 CHILD_TIMEOUT_SECONDS 300s（常量经模块加载单一事实源交叉取值，恒留 ≥300s 收尾余量，漂移即测试失败）；IgnoreNew + **StartWhenAvailable=false（R1 supervisor 合并前修正：固定过去 StartBoundary + true 会在注册后立即产生不可控补跑——错失槽位绝不补跑，下一个固定 PT15M 节点运行；false 恰为 Windows 默认值，注册后归一化省略形态仅在其余字段全部精确时条件认可，显式 true 恒 malformed，专项测试锁定）** + 电池双 false + Hidden=true + InteractiveToken/LeastPrivilege；GatedSchtasks 结构性白名单（只读两形态单任务明细仅限本任务名；mutation 仅精确 create（绝不 /F）与 delete（仅 exact-owned /F）；**任何其它任务名——含 watcher——的查询/建/删在任何执行之前拒绝**）；install/uninstall 各需精确短语 `EXECUTE PRODUCTION DRIFT WATCH ALERT SCHEDULER CHANGE`（与 M14-127/129/135/137 四短语互不通用，五短语交叉 pin；缺一/近似零 schtasks 调用）；install 前只读 query + 二次列表复核双确认 missing、绝不覆盖，uninstall 仅 exact-owned 删除、missing 幂等；wrapper 只调用仓库内 M14-137 任务桥 execute 形态（`--secret-file <固定路径> --execute --confirm "EXECUTE PRODUCTION DRIFT WATCH ALERT TASK"`——M14-137 自有短语经模块常量交叉 pin；绝不直接调用 M14-135，绝不绕过门禁），隐藏窗口 `Run(...,0,True)` + 退出码透传 + 预检退出码 2/3/4/5，零盘符/网络/解释器/文件读写面；wrapper 内容校验 fail-closed（`verify_wrapper_content`：结构标记逐项在场 + 盘符/网络/解释器/文件读写面 token 与 secret 形态值拒绝；八种篡改参数化测试；plan/generate/install 恒跑，不过即零调度器调用/零写入）；secret 纪律：操作者 webhook secret JSON 固定仓库相对路径 `infra/env.production-drift-watch-alert-secret.json`（gitignored；M14-06 `infra/env.production-recovery` 同款「固定路径 + 仅存在性检查」先例）——scheduler 与 wrapper 都只查存在性（is_file 且非 symlink），**绝不读取/回显/落盘其内容**（内容校验全部由 M14-135 承担），XML/wrapper/日志只允许出现该路径本身（sentinel 注入契约测试断言 secret 值绝不进入任何输出面；源码契约锁定凡提及 secret 的行恒无读取面）；generate 产物 UTF-16 with BOM（与 XML 声明及 install 临时字节逐字节一致）、原子写 tmp+fsync+os.replace、回读磁盘真实字节复核、输出/祖先/身份 symlink 拒绝零写入，默认输出 gitignored `.verify/artifacts/m14-141-drift-watch-alert-scheduler/scheduled-task.xml`；fail-fast 预检（repo/任务桥脚本/wrapper/venv python/secret 存在性 + symlink 身份 + wrapper 内容，不过零调度器调用）。验证：新测试 106 passed；邻居回归六套合跑 351 passed（M14-129 82 + M14-135 127 + M14-136 4 + M14-137 29 + M14-140 3 + 新 106，canonical venv）；ruff（默认 + F,E9）/py_compile/`git diff --check` 全过；新增行秘密与本地路径扫描 0 命中（唯一 secret 形态 token 为测试内合成 sentinel）。开发期披露：一次冒烟误用默认 RealRunner 执行过一次真实只读 `schtasks /Query /FO CSV /NH` 全量列表查询（零写路径、本任务名不在列、无后续明细查询；详见证据 README §6）；该次冒烟暴露 preflight 真值缺陷（`not Preflight` 恒假导致预检失败不生效）——已修复为 `.ok` 显式判定 + fail-fast，三种预检失败形态的零调度器调用路径由契约测试锁定。R1 supervisor 合并前修正：StartWhenAvailable true→false（错失槽位绝不补跑——固定过去 StartBoundary + true 注册后立即不可控补跑），XML/严格校验/defaultable 条件认可（false 为 Windows 默认值，省略形态仅其余字段全精确时认可）/专项测试/文档全量同步并重跑全部验证。诚实边界：readiness ≠ 任务已安装 ≠ 告警自动触发已上线——实际注册 supervisor-only（获准窗口），任务 XML 注册后归一化（M14-131 已有 M14-129 同款 TimeTrigger 先例）、自然调度轮、drift=true 真实告警触发、真实 HTTPS 送达全部未在本切片实证；`production_ready=false` 不变，release-approval 仍是 human-only 门。证据 `docs/evidence/m14-141-drift-watch-alert-scheduler/README.md`。
- M14-137 Production Drift Watch 告警分发调度桥 readiness（工具/测试/文档切片，分支 `ops/m14-137-drift-watch-alert-readiness`（独立 worktree `m14-137-drift-watch-alert-readiness`，基于 main `f530ac385ca04d515bd40e903afa4814776a67a7`（PR #225 merge = M14-138 合入；R1 返工 rebase 同步基座，原实现基点 `5eba63bc`（PR #224 merge）），实现者执行、Codex supervisor 监督，本地 commit 后 supervisor 审查与 remote 发布（push/PR/合并）在其后进行））：新增 `tools/ops/production_drift_watch_alert_task.py`——既有 M14-127 drift-watch 报告目录与 M14-135 告警分发 CLI 之间的 fail-closed 调度桥（**本切片零计划任务安装/改动、零生产执行、零真实 webhook；M14-127/M14-129/M14-135 工具与 VBS/计划任务语义零触碰**）。默认 plan 只读零网络零子进程零写入：从工件目录（默认 `.verify/artifacts/m14-127-production-drift-watch` = M14-133 单一事实源常量；`--report` 精确单份覆盖，与 `--artifacts-dir` 显式同给拒绝）fail-closed 选中唯一最新合法 execute 模式报告——报告读取与 schema/自洽校验**同一实现对象复用** M14-135 `load_drift_report`/`validate_drift_report`（契约测试 `is` 锁定），目录路径安全复用 M14-133 `reject_path_problems`；候选 stamp 非真实日历时刻（无法定序）拒绝；**最新候选 malformed/plan 模式/schema 破损 → 拒绝且绝不回退更旧报告**（过期 drift=true 结论绝不冒充最新证据分发）；目录缺失/非目录/零候选/`..`/symlink 组件拒绝。drift 判定只依据报告自身布尔（绝不重判 Docker）：drift=false → exit 0 + skipped-no-alerts（plan 与 execute 均零网络零台账变更，execute 亦不构造 dispatch 子进程）；plan 且 drift=true → exit 3 + stdout 报告选中报告精确 SHA-256 与 dispatch-would-be-required（socket+subprocess 双阻断下照常）。execute 三重门禁（先于一切读取与构造）：`--execute` + `--confirm "EXECUTE PRODUCTION DRIFT WATCH ALERT TASK"`（与 M14-127/129/135 既有短语互不通用，交叉 pin）+ `--secret-file`（本地仅查存在性，内容校验全留给 M14-135；plan 带 secret 拒绝）。移交 = 既有 M14-135 CLI + 其既有门禁（零削弱零复制零旁路）：唯一放行子进程形态经结构性白名单门（GatedDispatchRunner 逐 token 校验，确认短语为 M14-135 自有常量），退出码原样透传（幂等 duplicate-dispatch 与分发失败均透传 2；sanitized 台账由 M14-135 既有语义承担），子进程墙钟 300s 超时 fail-closed；stdout 恒经 `redact_secrets` 终防线 + 子进程回显逐行预脱敏，绝无 URL/token/绝对本地路径。同步交付聚焦契约测试 `services/api/tests/test_production_drift_watch_alert_task.py`（29 项，纯合成 fixtures + 注入 FakeRunner——零真实子进程零网络：结构契约/白名单门/最新选择与精确覆盖/缺失·malformed·plan·stamp 拒绝且绝不回退/traversal·symlink·目录枚举 PermissionError 路径安全（R1）/drift=false 双路跳过与零写入/plan 双阻断零网络/execute 六形态门禁/移交成功·失败·重复·RunnerError 传播与默认门禁包裹/投毒脱敏与绝对路径双检）+ 证据 `docs/evidence/m14-137-drift-watch-alert-readiness/README.md` + `tools/ops/README.md` M14-137 段与四台账条目。验证：新测试 29 passed；邻居回归六套合跑 385 passed（M14-127 96 + M14-129 82 + M14-133 47 + M14-135 127 + M14-136 4 + 新 29，canonical venv）；ruff（默认 + F,E9）/py_compile/`git diff --check` 全过；新增行秘密扫描 0 命中（仅测试内合成投毒 sentinel）。诚实边界：零调度集成（挂入计划任务属后续 supervisor 获准切片）、真实 M14-135 子进程与真实 webhook 未在本切片实证、不证明 alert delivery 生产就绪或真实送达；`production_ready=false` 不变，release-approval 仍是 human-only 门。R1 返工：基座同步 rebase 至 PR #225 merge（f530ac38），并补 scandir OSError/PermissionError → 固定 reason artifacts-dir-unreadable 的 fail-closed 收敛与回归测试（异常文本/本地路径零外泄；新套件 29 项）。
- M14-138 Harmony current-main 模拟器恢复与 auth/login 回归收口（verification/docs-only 切片，分支 `harmony/m14-138-current-main-regression`（独立 worktree `m14-138-harmony-current-main-regression`，基于 main `5eba63bcb3fb1056a6c12764373ab197a21487e2`（PR #224 merge，fetch 后 origin/main 全 SHA 复核一致），实现者执行、Codex supervisor 监督，本地 commit，不 push、不开 PR）：闭合 M14-126 遗留的两项设备链路缺口（hdc 目标 127.0.0.1:5555 消失 BLOCKED + start 阶段 focus_window_unreadable）。① 模拟器恢复：只读侦察确认根因为本地既有实例 Pura 90（HarmonyOS 6.1.1(24) Beta1，phone_all_x86，1320x2856）停机（hdc [Empty]、无 Emulator 进程），以受支持启动器无头启动（Emulator.exe PID 53556），hdc 目标恢复且 `param get bootevent.boot.completed`=true；目标身份 model/name=emulator、API 24、emulator 6.1.0.117(SP37DEVC00E115R4P11)。② release 构建：`tools/harmony_release/release_build.py --quiet` exit 0（clean+assemble 均 BUILD SUCCESSFUL），unsigned HAP 220,008 bytes、SHA256 `8F5797869F1E3275B885E0B8C439A2483362850A6CD309A401235C900CF08A31`（certutil 独立复核一致；unsigned 边界：--require-materials 未启用、无签名材料参与）。③ auth smoke（真实 execute/mutation，一次性 loopback 后端 127.0.0.1:56747/PID 58804/合成用户 aiosstudent）：**attempt 1 一次性通过——12 stage = 11 ok / 0 failure / 1 not_run（唯一 auth_off_local 为 expect_auth=on 设计性 auth_phase_skip）**，主机侧 auth 契约 7/7 matched，request_failures=[] / warnings=[] / toolchain_failures=[]，cleanup_attempted=true + 收尾 uninstall ok；attempt 2 未消耗（attempt 1 已满足全部验收）；focus_window_unreadable 未复现——start/settings_ui/home_401_unauth/wrong_password/login_and_refresh/cold_restart/logout 全部 foreground stage ok，5 份布局 dump（22–35 节点文本、SHA256 各异）成功读取断言，断言零弱化；清理复核：后端进程无残留（端口仅 TIME_WAIT）、bm dump 无 bundle 残留、模拟器存活。④ 测试：pytest `tests/harmony_release` 524 passed / 1 skipped（canonical venv，Windows FIFO 既有 skip 与 M14-126 基线一致）+ `tools/harmony_mock/test_contract.py` 81/81；ruff/py_compile 未运行（零 Python 源码改动）。诚实边界：未签名 HAP、模拟器非真机、loopback 后端非生产后端——不构成签名/真机/生产就绪声明，不证明跨会话长期稳定性，AGC 签名与真机链路维持未决；未触碰 SDK 配置/签名材料/Android USB 设备/生产容器/DB/MinIO/语音/secrets；`production_ready=false` 不变，release-approval 仍是 human-only 门。证据 `docs/evidence/m14-138-harmony-current-main-regression/README.md`（gitignored 原始证据 `.verify/m14-138-harmony-current-main-regression/`）。
- M14-139 Harmony current-main 生产栈只读后端冒烟（证据刷新切片，分支 `harmony/m14-139-production-readonly-smoke`，独立 worktree `m14-139-harmony-production-readonly-smoke`，冒烟实际执行于 main `f530ac385ca04d515bd40e903afa4814776a67a7`（PR #225 merge），其后 rebase 至 main `8563717cb4dec2b8f7569c3565034d9cb4da15f5`（PR #226 merge；基座增量仅 M14-137 ops 工具/测试/文档，零 Harmony 生产代码改动，`.verify` 原始证据逐字节不变），单 local commit，不 push、不开 PR）：与 M14-84 的旧 dev-backend 证据区分——零工具改动原样复用 current main 既有 `tools/harmony_release/backend_smoke.py`，对**当前正在运行的本地生产 API 容器栈**（host loopback `http://127.0.0.1:8000/`）做 current-main 只读证据刷新，**非 Harmony 生产发布声明**。① 生产前置（只读）：API 容器 digest `sha256:c99e28c9…38144f`（aios/api:m14-124-production）与 Web 容器 digest `sha256:d596f0c7…a38194b`（aios/web:m14-124-production）与预期 M14-124 digest 完全一致（零漂移，未触发 BLOCKED）；`GET /health`=200 ok；模拟器 127.0.0.1:5555 bootevent.boot.completed=true。② current-main unsigned HAP：hvigor assembleHap BUILD SUCCESSFUL，533,946 bytes、SHA256 `21BF5950…A970BB0`（signingConfigs:[]，unsigned 边界明确）。③ 冒烟一次通过：`status=ok/exit=0/preflight=True/cleanup=ok`，7 步全 ok（host_preflight/install/start/settings_ui/home_view/background/uninstall），宿主前置 6/6 matched（200/200/200+401/401/401），Home counts `"0.1.0":1`+`"请求失败 (HTTP 401)":3`（生产 API 未认证诚实答案），saved_confirmed=true，49 条设备命令，bundle com.ailearningos.app 已卸载。④ 测试：聚焦 `test_backend_smoke.py` 22 passed；全量 `tests/harmony_release` 524 passed/1 skipped（Windows FIFO 既有 skip）；uvx ruff F,E9,W605 全过；py_compile 通过；git diff --check 干净。诚实边界：未签名 HAP、模拟器非真机、宿主侧仅只读 GET、零生产容器/DB/MinIO/语音/调度器/secret/Android USB/CC Switch 变更；M14-138 结论不变；M14-137 已随 PR #226 合入 main（冒烟执行时原基座上仍为 pending，本切片对其内容零触碰）。证据 `docs/evidence/m14-139-harmony-production-readonly-smoke/README.md`（gitignored 原始证据 `.verify/m14-139-harmony-production-readonly-smoke/`）。

- M14-140 Production Drift Watch 告警任务桥真实子进程运行时闭环（测试/docs-only 切片，分支 `ops/m14-140-drift-watch-alert-task-runtime`（独立 worktree `m14-140-drift-watch-alert-task-runtime`，基于 supervisor 本地 sync-base `49b67eaa95913da32a5509830e5096b4670fb40e`——其 tree 与 canonical remote main `98feae3006ec94bb8ecab21c90fbc9f03eb3c8fd` 完全一致（任务书给定；sync-base 为 supervisor 运维基座，本切片在其上恰好一笔任务 commit），实现者执行、Codex supervisor 监督，本地 commit 后 supervisor 审查与 remote 发布（push/PR/合并）在其后进行））：新增黑盒运行时集成测试 `services/api/tests/test_production_drift_watch_alert_task_runtime.py`（3 项，模板对齐 M14-136）+ 证据 `docs/evidence/m14-140-drift-watch-alert-task-runtime/README.md` + `tools/ops/README.md` M14-140 段 + 三台账条目；**零工具源码改动**（M14-137 任务桥 / M14-135 dispatcher fail-closed 语义零触碰）。以真实任务桥 CLI 子进程 + 本机 ephemeral 回环接收器（127.0.0.1 动态端口、用毕即关；三条路径期望结局全部零出站，接收器仅是「零请求」断言的可观测面）+ 合成 older/newest M14-127 execute 模式报告 + 临时 secret JSON 实证：① drift=true execute → 移交真实落到 M14-135 dispatch CLI 子进程（`scheme-not-https` 为 M14-135 族自有词汇经桥回显——真实子进程已运行的运行时证据，FakeRunner 打不出来），白名单刻意不转发 `--allow-loopback-http` → 子进程对 http webhook fail-closed、接收器零请求、退出码 2 原样透传、dispatch 工件目录零创建（拒绝发生在 URL 校验，先于 M14-135 任何目录/工件写入）；真实目录扫描 newest stem + 独立重算精确 SHA-256 + 候选计数如实上 stdout；token/完整 URL/127.0.0.1 字面量/接收器路径/绝对本地路径（pytest 临时目录正反斜杠双形态）/投毒 report detail 绝不入 stdout/stderr。② drift=true plan → exit 3 + dispatch-would-be-required + 精确 SHA-256 + 接收器零请求 + 临时目录树快照不变（plan 零写入的运行时面）。③ drift=false execute → exit 0 + skipped-no-alerts + 「零 dispatch 子进程」+ older drift=true 报告零痕迹（drift 判定确实只依据最新报告布尔）+ 接收器零请求 + dispatch 工件目录不存在（M14-135 即便 skip 路径也会写 dispatch-*.json/.md——目录不存在即零子进程副作用的运行时证明）+ 任务桥自身零写入。全程零外部端点/DNS 主机名/生产服务/Docker/调度器/DB/MinIO/语音/设备/真实 secret 接触、不安装/修改任何计划任务；无法绑定回环的环境整套 skip 而非假通过。验证：新测试 3 passed；四套聚焦合跑 163 passed（M14-137 契约 29 + M14-136 运行时 4 + M14-135 契约 127 + 新 3，canonical venv）；ruff（默认 + F,E9）/py_compile/`git diff --check` 全过；新增行秘密扫描 0 命中（仅测试源码内合成 sentinel 常量）。诚实边界：本切片不存在任何成功外发——「任务桥→M14-135 子进程→真实 webhook 2xx 送达」完整闭环未实证（白名单不转发回环豁免旗标，回环放行路径在任务桥形态上不可达，此为实证的 fail-closed 面而非缺口）、不证明调度集成（drift=true 自动触发分发仍缺位）或告警端到端送达；`production_ready=false` 不变，release-approval 仍是 human-only 门。
- M14-136 Production Drift Watch 告警分发回环运行时闭环（测试/docs-only 切片，分支 `ops/m14-136-drift-watch-alert-runtime`（独立 worktree，基于 main `606d8239ad4ff1bdd48d447cbce700dd54b468db`（PR #223 merge = M14-135 合入），实现者执行、Codex supervisor 监督，本地 commit 后 supervisor 审查与 remote 发布在其后进行））：新增黑盒运行时集成测试 `services/api/tests/test_production_drift_watch_alert_dispatch_runtime.py`（4 项，模板对齐 M14-121）+ 证据 `docs/evidence/m14-136-drift-watch-alert-runtime/README.md` + `tools/ops/README.md` M14-136 段 + 三台账条目；**零工具源码改动**（M14-135 fail-closed 语义零触碰）。以真实 CLI 子进程（`--allow-loopback-http --execute --confirm "EXECUTE PRODUCTION DRIFT WATCH ALERT DISPATCH"`）+ 本机 ephemeral 回环接收器（127.0.0.1 动态端口、用毕即关）+ 合成 drift=true/false M14-127 execute 模式报告 + 临时 secret JSON 实证：真实 2xx 交换（恰一次 POST、零重试；方法/路径/Bearer/Content-Type/Accept/User-Agent 头契约内存逐项核对；线上 body SHA-256 与字节数和 dispatch 报告登记值逐字节对账；源报告 SHA-256 独立重算对账；payload 固定词汇键集精确；投毒 report detail 绝不上线/入档）；sanitized 工件（drift-dispatch-ledger.jsonl 恰一行 16 键精确；dispatch-*.json/.md 恰各一份；token/完整 URL/127.0.0.1 字面量/接收器路径/绝对本地路径/投毒 detail 绝不入任何落盘工件与子进程 stdout/stderr）；幂等重复拒绝（同报告二次 execute → exit 2 + duplicate-dispatch + 接收器零重发 + 台账/工件零追加）；fail-closed 回环门（不加 `--allow-loopback-http` → exit 2 + scheme-not-https + 零请求 + 零工件）；drift=false 无告警路径（exit 0 + skipped-no-alerts + 接收器零请求 + 台账零触碰）。全程零外部端点/DNS 主机名/生产服务/Docker/调度器/DB/MinIO/语音/设备/真实 secret 接触；无法绑定回环的环境整套 skip 而非假通过。验证：新测试 4 passed；M14-135 契约 127 + M14-119/121 邻居 76+3 + M14-127/129/133 邻居 96+82+47（七套合跑 435 passed，canonical venv）；ruff（默认 + F,E9）/py_compile/`git diff --check` 全过；新增行秘密扫描 0 命中（仅测试源码内合成 sentinel 常量）。诚实边界：回环 ≠ 生产 webhook——TLS 面（证书/代理/远端 3xx/限流）仍未实证、首次真实外发仍留待 supervisor 获准窗口、调度集成仍缺位；`production_ready=false` 不变，release-approval 仍是 human-only 门。
- M14-135 Production Drift Watch 告警分发第一片（工具/测试/文档切片，分支 `ops/m14-135-drift-watch-alert-dispatch`（独立 worktree，基于 main `c55f915ffce8baf830f75d40ae9a83062bcc4917`（PR #222 merge = M14-134 证据合入），实现者执行、Codex supervisor 监督，本地 commit 后 supervisor 审查与 remote 发布（push/PR/合并）在其后进行））：交付 `tools/ops/production_drift_watch_alert_dispatch.py` + 契约测试 `services/api/tests/test_production_drift_watch_alert_dispatch.py`（127 项，全部合成临时 fixtures + 注入 FakeTransport/FakeClock——零真实网络、零真实端点接触，含回环接收器也不运行；含 supervisor R1 修正的台账行全字段严格 schema 44 项聚焦测试）+ `tools/ops/README.md` M14-135 段 + 证据 `docs/evidence/m14-135-drift-watch-alert-dispatch/README.md` + 三台账条目。功能：关闭「drift=true 告警送达未实证」缺口的第一个有界部分（**工具就绪 only，零调度集成，不宣称 alert delivery 生产实证**）——恰一份既有 M14-127 execute 模式 drift-watch JSON 报告 → 严格校验（文件名白名单 `drift-watch-YYYYMMDD-HHMMSS.json`、schema/tool/milestone/mode=execute 精确匹配、**plan 源报告无权威 drift 结论恒拒绝绝不猜测**、UTC 时间戳形态且 ended>=started、文件名时间戳交叉校验 [stamp, stamp+2s]（与 M14-133 容差同值）、config project/api-web 锚点形态、counts↔checks、drift↔(fail>0)、drift_reasons 固定词汇封闭集合（M14-127 evaluate_drift 全部 11 前缀 × 服务域逐项枚举，越域前缀/服务一律拒绝）+ 非空⟺drift + 条数硬顶 64）→ **分发判定唯一依据报告自身 drift 布尔（绝不重判 Docker 状态或漂移）**：drift=true 才经单一通用 HTTPS webhook 分发（payload 版本化固定词汇有界：仅报告身份/project/drift/counts/reason codes + 截断计数，绝无日志/env/URL/token/容器体/DB URL/绝对路径/detail 文本，16384 字节硬顶复检）；drift=false → skipped-no-alerts（exit 0、零网络、零台账写入）。安全面**同一实现对象复用 M14-119**（validate_webhook_url/load_webhook_secret/RealTransport/RealStore/RealClock/write_report_files/ensure_output_dir_safe 直接 import，契约测试逐一 `is` 锁定——绝不平行第二策略）：默认 plan/validate 零网络零分发（Transport 绝不构造）；execute 三重门禁（`--execute` + 精确短语 "EXECUTE PRODUCTION DRIFT WATCH ALERT DISPATCH" + `--secret-file`，缺一/近似即 exit 2 且零 Transport 构造）；URL/token 恒来自操作者 gitignored secret JSON 且绝不回显/入任何输出面；SSRF fail-closed（生产恒 https；http 仅显式 test-only 字面回环旗标）。sanitized 独立幂等台账 `drift-dispatch-ledger.jsonl`（成功后原子追加；行 schema **全字段严格校验**——16 键精确 + 逐字段类型/值域/固定词汇（双 sha256 指纹、stem/dispatch_id 闭式、严格 UTC 真实时刻、counts/drift/reasons 计数/http 200..299/payload 界；bool 绝不冒充 int；supervisor R1 修正）；同报告 SHA-256 重复分发在发送之前拒绝；他工具台账行拒绝；失败恒 failed 绝不入台账绝不报 sent；成功后台账写失败 → sent-ledger-unrecorded 可见 + exit 2 绝不谎报）；报告工件防碰撞 + symlink 拒绝 + redact_secrets 终防线；单 sink 单次零重试。本切片零 Docker、零调度器、零生产服务接触、零真实 secret、零外部端点接触（真实分发 supervisor-only）；开发期实现者仅运行 pytest/py_compile/ruff/--help/git diff --check。验证：新契约测试 127 passed + 邻居回归（M14-119 双套 + M14-127 双套 + M14-133）304 passed（六套合跑 431，canonical venv）；ruff All checks passed（含 ISC/FURB 规则集）；py_compile 通过；`git diff --check` 干净；新增/修改行秘密扫描 0 命中。诚实边界：本切片只是 alert delivery 工具就绪第一片——不证明 alert delivery 已生产实证、不证明调度集成、不证明端到端告警闭环；`production_ready=false` 不变，release-approval 仍是 human-only 门；Harmony M14-126 attempt 2 继续 BLOCKED（hdc targets 空、127.0.0.1:5555 不可达），不得虚构通过。
- M14-134 M14-133 Production Drift Watch 历史审计 supervisor 真实执行结果回填（docs-only 切片，分支 `docs/m14-134-drift-watch-history-evidence`（独立 worktree，基于 M14-133 本地末 commit `e21b373f555ed071e015f309a9f0e866af8779a1`（tree `57de1a598917de75afe7efdd00aaa93034979545`，与远端 main PR #221 merge `f0cf6f379e25b6a93d6d46fe97786a559f58c27e` 内容一致——本地 parent 为 `a58e808`（PR #220 merge），不是 f0cf），实现者执行、Codex supervisor 监督，本地 commit 后 supervisor 审查与 remote 发布（push/PR/合并）在其后进行）：零代码、零测试语义、零生产/调度器/Docker/DB/MinIO/语音/secret/设备接触、不触网（远端与审计事实由 supervisor 提供、按事实引用），仅修正 M14-133 evidence 与台账中「真实历史执行待 supervisor 完成 / 预估 4 on-slot + 1 manual」等过时表述（开发期事实不改写：实现者仅运行过 `--help`、未执行真实审计本体），以证据 `docs/evidence/m14-133-drift-watch-history/README.md` §7 dated addendum（Supervisor audit result）回填 supervisor 只读审计实测：**7 份 drift-watch JSON 7 valid / 0 invalid；1 份 03:57 UTC manual/off-slot 报告显式 excluded（reason=`manual-off-slot`，计入索引与计数，绝非静默丢弃）；入选 6 个连续自然 PT15M slot（2026-09-25 04:30、04:45、05:00、05:15、05:30、05:45 UTC）0 missing slot、0 duplicate、0 drift，6 个入选报告全部 clean；API/Web digest 全部锚定 M14-124 批准值——API `sha256:c99e28c905208bffbc1576f0c5c9e042af18fd356881cee967078ee38323781f`、Web `sha256:d596f0c726ab690359b196a3c3911f9842b94218b4361ee452413d420a38194b`；两次独立运行生成的审计 JSON SHA256 完全一致：`C64CFE2C4697E21666B8B9CBA321ED72D2E735D84C6C592E3CB1E0B0ECCC2263`**。PR #221 合并事实一并回填：merge `f0cf6f379e25b6a93d6d46fe97786a559f58c27e`（merged_at 2026-09-25T06:13:11Z）、PR head `670e5b5dd84bd3fdcb222176c3e34a6fde7becc4`、PR CI run `36101621067` 5/5 success、合并后 main CI run `36101886265` 5/5 success（总时长 4m53s）。修改文件（5）：证据 README（§7 addendum + 过时表述修正）、`docs/PROJECT_STATUS.md`、`docs/ROADMAP.md`、`docs/CHANGELOG.md`（各 M14-134 条目 + M14-133 过时表述修正）、`tools/ops/README.md`（M14-133 段单句最小更新）。诚实边界不变：该历史审计不证明 production readiness、长期稳定性、跨重启存活、无人值守可靠性或 drift=true 告警送达；`production_ready=false` 不变，release-approval 仍是 human-only 门；Harmony M14-126 attempt 2 继续 BLOCKED（hdc targets 空、127.0.0.1:5555 不可达），不得虚构通过。验证（docs-only）：pytest `services/api/tests/test_production_monitor.py::test_r1_docs_commit_wording_sweep` + `services/api/tests/test_workflow_actions_runtime.py` 14 passed（canonical venv）；`git diff --check` 干净；新增/修改行秘密扫描 0 命中。
- M14-133 Production Drift Watch 历史审计器（工具/测试/文档切片，分支 `ops/m14-133-drift-watch-history`（独立 worktree，基于 main `a58e8086eb415de200cbfe2a2cb7cd8b410fdc54`（PR #220 merge = M14-132 证据合入；origin/main 同 SHA 复核一致），实现者执行、Codex supervisor 监督，本地 commit 后 supervisor 审查与 remote 发布（push/PR/合并）在其后进行——PR #221 已由 supervisor 合并 main `f0cf6f379e25b6a93d6d46fe97786a559f58c27e`（merged_at 2026-09-25T06:13:11Z，PR head `670e5b5dd84bd3fdcb222176c3e34a6fde7becc4`，PR CI run `36101621067` 与合并后 main CI run `36101886265` 均 5/5 success））：交付 `tools/ops/production_drift_watch_history.py`——M14-127 单轮 drift-watch 报告 → 确定性历史完整性/连续性/锚点稳定性审计（单文件、纯标准库、零子进程/零网络/零 env 读取/零墙钟，同输入两次运行输出逐字节相同）：文件名严格白名单 `drift-watch-YYYYMMDD-HHMMSS.json`（伴生 .md 与 plan-*.json 只计数绝不解析；输入路径 `..`/symlink 组件 fail-closed 零输出；symlink 报告文件计 invalid）、严格 schema 校验（tool/milestone/mode/schema_version 精确匹配、UTC 时间戳形态且 ended>=started、config.anchors api/web tag+sha256 digest 形态、counts 与 checks 实际计数一致、drift 与失败检查数一致）+ 文件名 UTC 时间戳对 started_at_utc 交叉校验（[stamp, stamp+2s] 容差，匹配 M14-127 实现序）、scheduled-run 选择（minute 00/15/30/45 且 second 00-30 入选；manual/off-slot 报告可见 excluded（reason=manual-off-slot）绝不静默删除）、PT15M slot 审计（仅首末入选 slot 闭区间、缺失显式列出、绝不向首末之外外推、期望数超 10000 硬顶 fail-closed）、重复 started_at 与同 slot 双跑检测、drift=true/failed checks 检测、API/Web expected/running digest 双通道（容器 inspect + tag 解析）跨报告一致性与锚定检测、最长连续 clean streak（相邻入选 clean 报告 slot 恰差一个 PT15M 才延续）、有界逐报告 runs 索引（5000 硬顶截断标记）；输出 JSON+MD 审计报告（固定文件名 drift-watch-history.json/.md 原子写 tmp+fsync+os.replace、redact_secrets 终防线、绝不含绝对路径）到默认 gitignored `.verify/artifacts/m14-133-drift-watch-history/`；exit 0 仅当选中报告全部 valid 且 clean、无重复、无缺失 slot、digest 锚点三重稳定——零 valid/零 selected 恒为发现（无证据绝不冒充全绿），审计发现诚实落盘失败报告后 exit 2，参数/路径/写失败 exit 2 零输出。同步交付契约测试 `services/api/tests/test_production_drift_watch_history.py`（47 项，全部合成临时 fixtures：结构契约/scheduled 边界/13 类 schema 拒绝参数化/时间戳容差边界/重复/drift/digest/路径与 symlink 拒绝/确定性复现/无绝对路径/redact/schema 键契约）、`tools/ops/README.md` M14-133 段（精确安全边界）与证据 `docs/evidence/m14-133-drift-watch-history/README.md`。本切片零 Docker、零 compose、零 Task Scheduler 接触、零服务启停、零 DB/MinIO/语音/secret/env 访问；真实工件审计本体开发期仅 --help plan 级调用，真实历史执行 supervisor review 后显式进行——已执行完毕，结果由 M14-134 回填（证据 README §7）。验证：新契约测试 47 passed + 邻居回归（drift watch 96 + drift watch task 82）178 passed（canonical venv）；ruff All checks passed；py_compile 通过；`git diff --check` 干净；新增行秘密扫描 0 命中。诚实边界：历史审计不证明 production readiness、长期稳定性、跨重启存活或 drift 告警送达；`production_ready=false` 不变，release-approval 仍是 human-only 门；Harmony M14-126 attempt 2 继续 BLOCKED（hdc targets 空、127.0.0.1:5555 不可达），不得虚构通过。
- M14-132 M14-129 drift watch 三次连续自然调度轮证据回填（docs-only 切片，分支 `docs/m14-132-m129-drift-watch-natural-runs`（独立 worktree，基于 main `7f2a52863cea627a9e80c2dc9eabc41bfa40e63c`（PR #219 merge = M14-131 证据合入；canonical 与 origin/main 同 SHA 复核一致，未跟踪 canonical `.claude/` 未触碰），实现者执行、Codex supervisor 监督）：零代码/测试/配置/CI/调度器/Docker/生产服务/DB/MinIO/语音/secret/设备变更，不运行 drift watcher 或 scheduler，不触发任务，仅把 2026-09-25 本地 12:30/12:45/13:00 **三次连续自然调度轮**回填为可审计证据（证据 `docs/evidence/m14-132-m129-drift-watch-natural-runs/README.md`）并对 gitignored 工件只读核验。回填事实：① 计划任务 `AIOS-Production-Drift-Watch` 只读查询（`Get-ScheduledTask`/`Get-ScheduledTaskInfo`，零 `/Run`/`/Change`/`/End`）：State=Ready、LastRunTime=2026-09-25 13:00:01 +08:00（= 第三轮 started_at）、LastTaskResult=0、NumberOfMissedRuns=0、NextRunTime=13:15:00 +08:00——三个已过槽位无缺失、末轮成功。② 三轮自然性：零手动触发、零任务重装/卸载、零 Docker mutation、零容器/生产服务重启、零生产部署、零手动 execute；三份报告 `started_at_utc` 恰为三个 PT15M 槽位各 +1 秒（04:30:01Z/04:45:01Z/05:00:01Z），单轮历时约 1 秒。③ 三份自然轮报告（canonical gitignored `.verify/artifacts/m14-127-production-drift-watch/`，`stat`+`sha256sum` 独立重算）：JSON 各 11023 bytes——`drift-watch-20260925-043001.json` SHA-256 `5A6FA1BAC85772BA6B793BA3792E92FBF0D508C9A220FCF7623F853DEB53A80E`、`drift-watch-20260925-044501.json` `36EE9147B7191A10E3B02E0D12205D6C0C21CF51DECADAB31D2568298F1F0934`、`drift-watch-20260925-050001.json` `543E091FE1CA1E07C962B08D70318EB6F0BEA2B80FEBAD6031813065C2A3BD7B`（伴生 MD 各 5762 bytes：`8405…4AED`/`E02E…8FEF`/`3C5E…7FDF`；第一轮与 M14-131 回填值逐字节一致）；三轮均 `drift=false`、`drift_reasons=[]`、**28 pass / 0 fail**、七服务 healthy/running。④ API/Web 镜像锚点三轮恒定且三重一致（运行 image_id、tag 本地解析 digest、expected_digest），digest 恰为 M14-124 已批准发布值：`aios/api:m14-124-production = sha256:c99e28c905208bffbc1576f0c5c9e042af18fd356881cee967078ee38323781f`、`aios/web:m14-124-production = sha256:d596f0c726ab690359b196a3c3911f9842b94218b4361ee452413d420a38194b`。诚实边界：三轮连续自然成功仅证明任务已安装 + 45 分钟观测窗口内三个连续 PT15M 槽位自然调度端到端 ok——**不证明长期稳定性、不证明夜间无人值守可靠性、不证明跨日/跨重启持续调度可靠性、不证明 drift=true 告警路径**，不构成 `production_ready` 宣称，不解除任何 release gate，`production_ready=false` 不变；Harmony M14-126 attempt 2 继续 BLOCKED（hdc targets 空、127.0.0.1:5555 不可达），不得虚构通过。验证（docs-only）：markdown 结构 sanity + 秘密扫描 0 命中 + `git diff --check` 干净，不运行 pytest。
- M14-131 M14-129 真实安装与首轮自然调度证据回填（docs-only 切片，分支 `docs/m14-131-m129-production-install-evidence`（独立 worktree，基于 main `a12b2acb69d8c8cb5cc91a3fc1a730f846f9516f`（PR #218 merge = M14-130 台账回填合入；canonical 与 origin/main 同 SHA 复核一致，未跟踪 canonical `.claude/` 未触碰），单 local commit，不 push、不开 PR、不合并）：零代码/测试/配置/CI/调度器/Docker/生产服务/DB/MinIO/语音/secret/设备变更，不运行 drift watcher 或 scheduler，仅把 supervisor 已验证事实回填为可审计证据（证据 `docs/evidence/m14-131-m129-production-install-natural-run/README.md`）并对 gitignored 工件只读核验。回填事实：① M14-130 feature `f6e8c265cdbf0189ccc1090d312db0b48bec1492` 已随 PR #218 合并为 `a12b2acb69d8c8cb5cc91a3fc1a730f846f9516f`（本地 git parents 复核一致），PR CI run `36093021969` 与合并后 main CI run `36093610080` 五项 job 全部 success。② supervisor 于 2026-09-25 在 canonical main `a12b2acb` 以**非提升** shell（PowerShell 角色检查 `ElevatedAdministrator=False`）执行 `.venv\Scripts\python.exe tools/ops/production_drift_watch_task.py install --confirm "EXECUTE PRODUCTION DRIFT WATCH SCHEDULER CHANGE"` exit 0，安装后 manager status=installed/exact-owned（Action/Arguments/cwd/Hidden/触发器/PT15M 间隔/PT10M 时限逐项匹配；M14-129 未实证的 TimeTrigger/Repetition/StartBoundary 注册后归一化随之获得真实安装实证）。③ 首轮自然调度：安装后基线 LastRunTime 1999-11-30、LastTaskResult 267011（0x41303 从未运行）、NextRunTime 2026-09-25 12:30:00 +08:00、NumberOfMissedRuns 0；零 `schtasks /Run`、`/Change`、`/End`、零 Docker mutation、零容器/生产服务重启、零手动 execute；任务于 2026-09-25 12:30:01 +08:00 **自然执行**：LastTaskResult=0、NextRunTime 2026-09-25 12:45:00 +08:00、NumberOfMissedRuns=0，事后只读 status 仍 installed/exact-owned。④ 自然轮报告（canonical gitignored `.verify/artifacts/m14-127-production-drift-watch/`）：`drift-watch-20260925-043001.json` 11023 bytes / SHA-256 `5A6FA1BAC85772BA6B793BA3792E92FBF0D508C9A220FCF7623F853DEB53A80E`、伴生 MD 5762 bytes / SHA-256 `8405AA9391AE9F2788FC54794C679ED8885A2E869F733BF90CE4168ACA244AED`；started_at_utc=2026-09-25T04:30:01Z、ended_at_utc=2026-09-25T04:30:02Z、drift=false、counts pass=28 / fail=0（1 collector + 七服务×3 + 两锚点×3）、七服务 healthy，API/Web 运行 tag、运行 image ID、锚点 tag 本地解析三重一致，digest 恰为 M14-124 批准值 `sha256:c99e28c905208bffbc1576f0c5c9e042af18fd356881cee967078ee38323781f` / `sha256:d596f0c726ab690359b196a3c3911f9842b94218b4361ee452413d420a38194b`；本切片 `wc -c` + `sha256sum` 独立重算与监督者给定值逐字节一致、30 项 JSON 事实断言全过。修正：M14-129/M14-130「安装需提升令牌」早期推论由本机非提升实测修正为后观测事实——仅陈述本机实测、不宣称普遍 Windows 行为（提升要求随主机 UAC/任务策略而异；M14-06 LogonTrigger 任务需提升的生产实证不受影响）；`tools/ops/README.md` M14-129 段 install 注释与段末状态已更新，M14-129 证据 README 以 §7 dated addendum 区分开发期历史与后观测（§1–§6 原文不动），M14-130 既有台账条目保持历史原样。诚实边界：**一轮自然成功仅证明任务已安装 + 首轮自然调度端到端 ok**——不证明长期稳定性、持续调度可靠性、机器/Docker 重启或仓库重建后仍生效，不构成 production readiness 宣称、不解除任何 release gate，`production_ready=false` 不变，uninstall/回滚路径仍只有契约测试覆盖；Harmony M14-126 attempt 2 继续 BLOCKED（hdc targets 空、127.0.0.1:5555 不可达），不得虚构通过。验证（docs-only）：markdown 结构 sanity + 新增文本秘密扫描 0 命中 + `git diff --check` 干净，不运行 pytest。

- M14-130 M14-129 进度台账回填（docs-only 切片，分支 `docs/m14-130-m129-ledger-backfill`（独立 worktree，基于 main `44a5a69ff59acf28cd68531943b8ec45fe8ea88e`（PR #217 merge = M14-129 合入，本地 git 全 SHA 复核一致），单 local commit，不 push、不开 PR、不合并）：M14-129（PR #217）功能切片已合并且 PR 与合并后 main 两轮 CI 五项全绿，但原任务书刻意禁改三本台账——本切片零代码、零测试变更、零生产/调度器/设备执行，仅把 M14-129 已验收事实回填 PROJECT_STATUS/ROADMAP/CHANGELOG，恢复 PROJECT_STATUS 唯一进度真相源地位。**M14-129 Production Drift Watch 计划任务 readiness 管理器**（feature commit `0e596cea2e67ffac1be285fb84b0cc458ae77b21` 已随 PR #217 合并 main，merge commit `44a5a69ff59acf28cd68531943b8ec45fe8ea88e`，本地 git 可验证；PR CI run `36091600466` 五项 job 全部 success，merge 后 main CI run `36091865061` 五项 job 全部 success）：交付 `tools/ops/production_drift_watch_task.py`、`tools/ops/run_production_drift_watch_silent.vbs`、契约测试 `services/api/tests/test_production_drift_watch_task.py`、证据 `docs/evidence/m14-129-production-drift-watch-task/README.md` 与 `tools/ops/README.md` M14-129 段；任务身份 `AIOS-Production-Drift-Watch`（URI `urn:aios:m14-129:production-drift-watch`）；就绪契约 PT15M 重复间隔 > PT10M 执行时限 > 330s 最坏情形只读 drift-watch 子进程预算、Hidden、StartWhenAvailable、IgnoreNew、电池启/不禁、InteractiveToken + LeastPrivilege；VBS 从自身位置解析 repo 路径并以 canonical .venv Python 调用 production_drift_watch.py --execute --confirm "EXECUTE READ-ONLY PRODUCTION DRIFT WATCH"；manager mutation 短语 `EXECUTE PRODUCTION DRIFT WATCH SCHEDULER CHANGE`；结构性 schtasks 白名单——仅全量列表查询、固定名 XML 查询、精确 /Create /TN 固定名 /XML 单临时文件、精确 /Delete /TN 固定名 /F，绝不 /Run、/Change、/End 或 force-create。验证（实现者与 supervisor 独立双复核）：五个相关套件合计 387 passed / 0 skipped（新任务 82、drift watch 96、监控管道任务 79、审计归档任务 53、语音 sidecar 看护 77）；ruff / py_compile / `git diff --check` 全过、秘密扫描零真实命中、post-commit worktree clean。诚实边界：M14-129 是 readiness only——未执行真实 schtasks、未安装/卸载/注册任务、未自然调度、未运行 drift watch、未接触生产、未证明持续监控；readiness 未安装、生产监控未在线；TimeTrigger/Repetition/StartBoundary 注册后规范化在真实安装前仍未验证。下一步：supervisor 应先运行 M14-129 canonical 只读 status/plan acceptance；真实 Task Scheduler 安装需提升令牌，仍是单独的显式受限步骤；Harmony M14-126 attempt 2 继续 BLOCKED（hdc targets 空、127.0.0.1:5555 不可达），不得虚构通过。验证（docs-only）：markdown 结构 sanity + 新增文本秘密扫描 0 命中 + `git diff --check` 干净，不运行 pytest。

- M14-128 M14-126/M14-127 进度台账回填（docs-only 切片，分支 `docs/m14-128-m126-m127-ledger-backfill`（独立 worktree，基于 main `cb0f683ee8bad6bc7b48a2e239c03a961ceb2ba6`（PR #215 merge = M14-126 证据合入，本地 git 全 SHA 复核一致），单 local commit，不 push、不开 PR、不合并）：M14-127（PR #214）与 M14-126（PR #215）功能/证据 PR 均已合并且两轮合并后 main CI 均五项全绿（merge 后 main CI run `36088193876` / `36088372059`），但原任务书刻意禁改三本台账——本切片零代码、零测试变更、零生产/设备执行，仅把两切片已验收事实回填 PROJECT_STATUS/ROADMAP/CHANGELOG，恢复 PROJECT_STATUS 唯一进度真相源地位；登记下一步：M14-129 需先设计/评估将 production drift watch 从单轮快照接入周期只读监控的调度与预算边界，Harmony 设备链路继续等待模拟器目标恢复后重跑 attempt 2（不得虚构通过）。验证（docs-only）：markdown 结构 sanity + 新增文本秘密扫描 0 命中 + `git diff --check` 干净，不运行 pytest。

- M14-127 Production Drift Watch 只读工具与契约测试（工具/测试/文档切片，feature commit `27d284d4b0a006d6dd2cf129e96eb505df3d4185`，已随 PR #214 合并 main，merge commit `30f703ea50c50a9a4c9b459d4198cbff98442d43`（本地 git 可验证）；PR CI run `36087928019` 五项 job 全部 success，merge 后 main CI run `36088193876` 五项 job 全部 success）：新增 `tools/ops/production_drift_watch.py`——只读校验生产栈是否仍锚定 M14-124 已批准发布镜像：七 compose 服务存在性/健康 + 七容器 state/health + API/Web 运行 tag、运行 image ID、锚点 tag 本地解析三重比对（digest 逐字符精确比对，digest 取不到恒判 drift，不可证明无漂移即视为有漂移）；fail-closed（`--execute` + 精确确认短语 `EXECUTE READ-ONLY PRODUCTION DRIFT WATCH` 门禁、子进程三只读形态白名单、无 shell=True、零网络、零 env 读取，AST 契约锁定）；报告 JSON+MD 原子写 gitignored 目录、写盘前 redact_secrets 终防线。同步交付契约测试 `services/api/tests/test_production_drift_watch.py`（96 项）、`tools/ops/README.md` M14-127 段与证据 `docs/evidence/m14-127-production-drift-watch/README.md`。真实只读 execute（2026-09-25T02:40:25Z）：drift=false，检查 28 pass / 0 fail，7/7 服务 healthy，API `aios/api:m14-124-production` 运行 tag、运行 image ID（`sha256:c99e28c905208bffbc1576f0c5c9e042af18fd356881cee967078ee38323781f`）、tag 本地解析均匹配 M14-124 锚点，Web `aios/web:m14-124-production` 同样三重匹配（`sha256:d596f0c726ab690359b196a3c3911f9842b94218b4361ee452413d420a38194b`）。验证：新增契约测试 96 passed；聚焦回归 382 passed；ruff / py_compile / `git diff --check` 全过。诚实边界：单轮快照（无持续调度、未接入 M14-14 监控管道）、只读检测器（发现漂移只产 exit 2 + drift_reasons，绝不修复/重启容器）、不解除任何 release gate、零生产容器 mutation，`production_ready=false` 不变。

- M14-126 Harmony current-main 回归证据（verification/docs-only 切片，feature commit `f8812934cd849648a44f834753776b62eb45de2f`，已随 PR #215 合并 main，merge commit `cb0f683ee8bad6bc7b48a2e239c03a961ceb2ba6`（本地 git 可验证）；PR CI run `36087999829` 五项 job 全部 success，merge 后 main CI run `36088372059` 五项 job 全部 success；tracked 改动仅 `docs/evidence/m14-126-harmony-current-main-regression/README.md`）：基于 main `308b2bc`（PR #213 merge = M14-124 生产切换证据合入）真实重跑 Harmony 发布链——release build 通过（exit 0，unsigned HAP 220,008 bytes，SHA256 `9EFC6F06CEBCD46374538DD5B7CD155CF21A53FFB5415AB78B457B0DAEF94172`，certutil 独立复核一致，无签名材料参与）；聚焦 pytest `tests/harmony_release` 524 passed / 1 skipped；auth smoke attempt 1（真实 execute/mutation）：主机侧 auth 契约 7/7 matched、install/uninstall ok，但 `start` 两次 `focus_window_unreadable` 失败，12 stage = 3 ok / 1 failed / 8 not_run（后续 stage 按设计 previous_step_failed，收尾卸载清理成功）；attempt 2 未消耗——复核确认 `127.0.0.1:5555` 已不可达（hdc tconn Connect failed），按"目标不可达即 blocked"规则停止。最终口径：release build + 离线契约测试 PASS；设备 auth/login UI 链路 BLOCKED（外部模拟器目标离线），不构成设备回归通过；模拟器目标恢复后可重跑 attempt 2。未触碰生产 API/DB/MinIO/语音/容器/secrets；一次性 loopback 后端由 launcher finally 停止并确认结束。

- M14-124 生产切换与发布验收证据回填（证据/docs-only 切片，分支 `ops/m14-124-production-cutover-evidence`，基于 main `97bbe3c77cbb83c1532cdedaeb9d952a89b1a531`（PR #212 merge = M14-125 current-main 证据合入））：记录用户明确批准后的最小范围生产切换——build base `684865d1212ca565182fd04edcb3f6a21c9ef88b`、审批绑定 docs-only main `e14be369a4a80267dcaafd41f7475cd44e2166ed`、API `aios/api:m14-124-production` = `sha256:c99e28c905208bffbc1576f0c5c9e042af18fd356881cee967078ee38323781f`、Web `aios/web:m14-124-production` = `sha256:d596f0c726ab690359b196a3c3911f9842b94218b4361ee452413d420a38194b`、回滚锚 `m14-117-production`。切换仅通过 `up -d --no-build --no-deps api web` 重建 API/Web；Postgres、Redis、MinIO、LiveKit、SearXNG 未重建，FunASR/CosyVoice managed-running 且 health 200。后验：生产栈 7/7 healthy；7 endpoint 全 200；Playwright desktop/mobile × `/`、`/login` `OVERALL=PASS`；监控第二轮 34 ok / 0 warn / 0 critical 且 `monitoring_ready=true`；recovery dry-run 9/9 pin matched、6/6 healthy；API/Web tail 200 无错误样行，`leaked_keys=NONE`。官方只读 `release-readiness` 最终 required gates 10/10 pass、`release_ready=true`；optional `turn-tls=missing`，因此仅可宣称本机/LAN 生产形态就绪，不宣称公网语音/TURN/TLS 就绪。既有 `evidence-cockpit` 按策略永不接收 release-approval 且 `production_ready=false` 为恒定值，本切片不修改或绕过该工具，权威发布收口仍以 `release-readiness` 为准。人工审批原文 SHA256 `547410067ae6a02194a2539c298c12dfdcb0a02ff13efc375e4c2ed7fbec41a2`，机器转录审批 SHA256 `c02f5e2715918097e3f92bc201da00db05a2e95e769e2db19450e494f16f2458`；canonical 安全证据 55 文件入 `SHA256SUMS`，数据库/上传对象/生产 env 原文不入库。验证（docs-only）：markdown 结构/链接 sanity + 新增文本秘密扫描 0 命中 + canonical SHA256SUMS 55/55 OK + `git diff --check` 干净。证据 `docs/evidence/m14-124-production-cutover/README.md`。

- M14-125 current-main 发布证据刷新（证据/docs-only 切片，分支 `ops/m14-125-current-main-release-evidence`，基于 main `e14be369a4a80267dcaafd41f7475cd44e2166ed`（PR #211 merge = M14-124 证据合入，fetch 后 origin/main 全 SHA 复核一致，精确基点 = 当前 HEAD），单 local commit，push 分支并向 main 开 PR（任务书指令））：M14-123 final-current 证据绑定执行基点 d7072fd，其后两轮 docs-only 合并（PR #210 M14-123 证据入库 → `684865d`、PR #211 M14-124 预审批构建证据回填 → `e14be369`）使代码绑定门相对合并头呈 docs-only 漂移（M14-124 README 已如实登记该漂移），本切片按 supervisor 指令真实重执行刷新——**ci-main**：gh api（本地代理 127.0.0.1:7892）归档 head e14be369 的唯一 push/main run **35992664886**（run_number 543，completed success，created 2026-09-24T11:22:45Z / updated 11:26:58Z），jobs 5/5 精确集合全绿（API/Android/Docker/Release tools/Web，每 job head_sha==e14be369），按 `_eval_ci_main` 契约断言驱动程序化派生 canonical `ci-main.json`（`10849244…`，1203 bytes，raw 双响应归档）；**release-check**：干净 e14be369 执行树从零隔离环境（uv venv 3.12.14 + 59 packages + npm ci 411 packages，运行前 HEAD==e14be369 且 porcelain 空双核验留痕）full 重跑 **all_green 10/10**（pytest **4555 passed / 33 skipped** in 277.38s，与 M14-123 恰 +0——d7072fd..e14be369 两轮合并均 docs-only、services/api 测试面零变更的精确对账；一次性 SQLite + 临时 API 已收尾；e2e 5 步 1086ms）；**provider-smoke 不重跑、只读复用 M14-117 生产切换后真实三步冒烟聚合**（与 M14-122/M14-123 同源同哈希 `029ee84f…`，564 bytes，generated 2026-09-23T23:29:35Z，m14-117-production 栈——生产栈未变（M14-124 复核佐证）、无新切换事件打破语义有效性，原始时间边界显式保留：距本切片聚合时点约 12 小时，窗口外状态不承诺）；**long-soak 不重跑、同哈希 `d939c652…` 只读复用**（817 bytes，窗口 2026-09-22→23 97 样本全 ok，**如实呈现该窗口早于生产切换且在 m14-70 栈、不制造新 24h 窗口**）；**evidence-cockpit**：6 个生产状态源 6/6 哈希 MATCH 复核后原样 staging（M14-83/M14-85/M14-87 canonical 不改写；M14-117 切换后 preflight 5/5 作为语义支撑事实引用——其 JSON 缺 `gate` 自声明按契约不能直接 stage，绝不手改补字段），staged 10 文件外部逐字节复核 10/10 IDENTICAL，**cockpit_ready=true、cockpit_blockers=[]、evaluator pass=9/pending=0/blocked=0/missing=2/malformed=0/tampered=0（release-approval not-staged human-only + turn-tls optional）**，两 code-bound 门均 current（ci-main 内嵌头 / release-check flag 声明头）；**release_ready=false / production_ready=false 恒不变**。聚焦契约测试 407 passed + ruff All checks passed + canonical SHA256SUMS 24/24 OK + JSON 契约断言 22 项全过 + 秘密扫描 0 命中 + `git diff --check` 干净。零生产触碰（零容器/DB/MinIO/语音/secrets 变更、零部署、零审批接触、零 provider/soak 重跑）。证据 `docs/evidence/m14-125-current-main-release-evidence/README.md`。

- M14-124 预审批生产构建证据回填（证据/docs-only 切片，分支 `ops/m14-124-preapproval-build-evidence`（独立 worktree，基于 main `684865d1212ca565182fd04edcb3f6a21c9ef88b`（PR #210 merge = M14-123 证据合入，fetch 后 origin/main 全 SHA 复核一致），单 local commit，push 分支并向 main 开 PR（任务书指令））：回填 supervisor 在干净构建 worktree `D:\AI Learning OS\ai-learning-os-worktrees\m14-124-production-build`（detached @ `684865d`）完成的**审批前生产镜像构建**——API `aios/api:m14-124-production` = `sha256:c99e28c905208bffbc1576f0c5c9e042af18fd356881cee967078ee38323781f`、Web `aios/web:m14-124-production` = `sha256:d596f0c726ab690359b196a3c3911f9842b94218b4361ee452413d420a38194b`，Web build arg `NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8000`（loopback 部署口径，M14-70/M14-117 生产镜像同款先例）；构建全程零生产触碰（未启停/重建任何运行容器，未接触生产 DB、MinIO、FunASR/CosyVoice 与任何 secret/env 值，未 push 镜像仓库、未打 git tag、未发 Release）。supervisor 独立对比 `m14-124-production` 与运行中的 `m14-117-production` 两代镜像（每服务分别成立）：**运行时 Config、History、RootFS layers 逐项一致，唯一差异为 BuildKit identity/build ref 元数据与 image descriptor**——运行时等价（git 侧依据：`2619ea7..684865d` 17 文件全部在镜像构建输入面外，11 docs + 3 测试 + 2 主机侧 ops 工具 + tools README；`services/api/app`、`apps/web`、alembic、requirements、VERSION、compose/Dockerfile 零变更）与全新构建 provenance 锚（实测 image Id 不同，非对旧 tag 的 re-tag）同时成立。本回填切片只读复核：两枚新镜像本地 image Id 与登记 digest 逐一一致；生产栈 7 容器全部 healthy 且仍运行 `m14-117-production`（API `a10b4b626b8a` / Web `95aff24f17fd`，与 M14-117 README §3 digest 双锚一致）。证据 README 附**切换窗口检查单**（8 步：审批 hash-bound 绑定基点+digest → baseline → 备份 → 只读 preflight → env 两键手术 → `up -d --no-build --no-deps` api→web → 验收矩阵 → 可选 provider 冒烟；全部未执行）与**回滚锚 `m14-117-production`**（镜像在库；回滚路径与数据侧保护材料登记；未演练，不得宣称已验证）。**诚实边界：切换未发生、审批未发生——release-approval hash-bound human-only 仍是唯一 required 发布门，本切片零审批证据、不代拟、绝不合成；`release_ready=false` / `production_ready=false` 恒不变；M14-123 code-bound 证据存在 docs-only 漂移（d7072fd→684865d，PR #210 为 docs-only），接受或刷新由 supervisor 判断。**验证（docs-only，零代码变更不跑全量测试）：markdown 结构/链接 sanity + 新增文本秘密扫描 0 命中 + `git diff --check` 干净。证据 `docs/evidence/m14-124-preapproval-production-build/README.md`。

- M14-123 final-current 发布证据刷新（证据/docs-only 切片，分支 `ops/m14-123-final-current-release-evidence`，基于 main `d7072fdcd97b233a58386693e27bcd8288975cca`（PR #209 merge = M14-122 合入，精确基点 = 当前 HEAD——final-current 口径：证据基点即切片执行基点，无中间合并漂移），单 local commit，push 分支并向 main 开 PR（任务书指令））：M14-122 证据绑定执行基点 2b1c2dd，其 supervisor 合并轮引入 M14-121 真实测试文件（`test_monitoring_alert_dispatch_runtime.py` +3 测试）使代码绑定门相对合并头 stale，本切片真实重执行刷新——**ci-main**：gh api（本地代理 127.0.0.1:7892）归档 head d7072fd 的唯一 push/main run **35972347264**（run_number 539，completed success，created 2026-09-24T07:56:11Z / updated 08:01:23Z），jobs 5/5 精确集合全绿（API/Android/Docker/Release tools/Web，每 job head_sha==d7072fd），按 `_eval_ci_main` 契约断言驱动程序化派生 canonical `ci-main.json`（`d2a38c92…`，1202 bytes，raw 双响应归档）；**release-check**：干净 d7072fd 执行树从零隔离环境（uv venv 3.12.14 + 59 packages + npm ci 411 packages，运行前 HEAD==d7072fd 且 porcelain 空双核验留痕）full 重跑 **all_green 10/10**（pytest **4555 passed / 33 skipped** in 281.16s，较 M14-122 +3 恰为 M14-121 回环运行时测试对账；一次性 SQLite + 动态端口 62936 临时 API 已收尾 terminated；e2e 5 步 1093ms）；**provider-smoke 不重跑、只读复用 M14-117 生产切换后真实三步冒烟聚合**（与 M14-122 同源同哈希 `029ee84f…`，564 bytes，generated 2026-09-23T23:29:35Z，m14-117-production 栈——生产栈未变、无新切换事件打破语义有效性，原始时间边界显式保留：距聚合时点约 35 小时，窗口外状态不承诺）；**long-soak 不重跑、同哈希 `d939c652…` 只读复用**（817 bytes，窗口 2026-09-22→23 97 样本全 ok，**如实呈现该窗口早于生产切换且在 m14-70 栈、不制造新 24h 窗口**）；**evidence-cockpit**：6 个生产状态源 6/6 哈希 MATCH 复核后原样 staging（M14-83/M14-85/M14-87 canonical 不改写；M14-117 切换后 preflight 5/5 作为语义支撑事实引用——其 JSON 缺 `gate` 自声明按契约不能直接 stage，绝不手改补字段），staged 10 文件外部逐字节复核 10/10 IDENTICAL，**cockpit_ready=true、cockpit_blockers=[]、evaluator pass=9/pending=0/blocked=0/missing=2/malformed=0/tampered=0（release-approval not-staged human-only + turn-tls optional）**，两 code-bound 门均 current（ci-main 内嵌头 / release-check flag 声明头）；**release_ready=false / production_ready=false 恒不变**。聚焦契约测试 407 passed + ruff All checks passed + canonical SHA256SUMS 23/23 OK + JSON 契约断言 22 项全过 + 秘密扫描 0 命中 + `git diff --check` 干净。零生产触碰（零容器/DB/MinIO/语音/secrets 变更、零部署、零审批接触、零 provider/soak 重跑）。证据 `docs/evidence/m14-123-final-current-release-evidence/README.md`。

- M14-122 current-main 发布证据刷新（证据/docs-only 切片，分支 `ops/m14-122-current-main-release-evidence`，基于 main `2b1c2dd4783166576f00faf5088e7391ab4cc173`（PR #206 merge = M14-119 合入，精确基点），单 local commit，不 push，待 supervisor 复核）：PR #205/#206 两轮真实代码与测试变更（M14-118 watch 工具 +43 测试、M14-119 告警分发工具 +76 测试）使 M14-116 @ 2619ea7 代码绑定证据 stale，本切片真实重执行刷新——**ci-main**：gh api 归档 head 2b1c2dd 的唯一 push/main run **35952447109**（run_number 533，completed success，created 2026-09-24T03:40:43Z），jobs 5/5 精确集合全绿（API/Android/Docker/Release tools/Web，每 job head_sha==2b1c2dd），按 `_eval_ci_main` 契约断言驱动程序化派生 canonical `ci-main.json`（`e55e57f5…`，1188 bytes，raw 双响应归档）；**release-check**：干净 2b1c2dd 执行树从零隔离环境（uv venv 3.12.14 + 59 packages + npm ci 411 packages）full 重跑 **all_green 10/10**（pytest **4552 passed / 33 skipped** in 275.77s，较 M14-116 +119 恰为 43+76 新增测试对账；动态端口 53843 已收尾）；**provider-smoke 不重跑、只读复用 M14-117 生产切换后真实三步冒烟聚合**（`029ee84f…`，564 bytes，generated 2026-09-23T23:29:35Z，m14-117-production 栈——切换后时点源替代 M14-115 切换前聚合，哈希与 M14-117 README §10 登记逐字节一致）；**long-soak 不重跑、同哈希 `d939c652…` 只读复用**（817 bytes，窗口 2026-09-22→23 97 样本全 ok，**如实呈现该窗口早于生产切换**）；**evidence-cockpit**：6 个生产状态源 6/6 哈希 MATCH 复核后原样 staging（M14-83/M14-85/M14-87 canonical 不改写；M14-117 切换后 preflight 5/5 作为语义支撑事实引用——其 JSON 缺 `gate` 自声明按契约不能直接 stage，绝不手改），staged 10 文件外部逐字节复核 10/10 IDENTICAL，**cockpit_ready=true、cockpit_blockers=[]、evaluator pass=9/missing=2（release-approval not-staged human-only + turn-tls optional）**；**release_ready=false / production_ready=false 恒不变**。聚焦契约测试 407 passed + ruff All checks passed + canonical SHA256SUMS 23/23 OK + JSON 契约断言 22 项全过 + 秘密扫描 0 命中 + `git diff --check` 干净。零生产触碰（零容器/DB/MinIO/语音/secrets 变更、零部署、零审批接触）。证据 `docs/evidence/m14-122-current-main-release-evidence/README.md`。Supervisor 合并轮（2026-09-24）：按指令 fetch 并 merge current origin/main `f67cbe27a56d476fec2bdc23d51002b12c01219e`（PR #207/M14-121、PR #208/M14-120 已含），三本台账冲突按 M 号降序约定解决、三个切片条目全保留；**M14-122 证据不重跑、不迁移——ci-main/release-check 仍绑定执行基点 2b1c2dd，本条目不构成 f67cbe2 或合并头上的证据重跑、亦非 final-current 证据**（合并引入 M14-121 真实测试文件后，代码绑定门相对合并头即再 stale，刷新留待后续切片）；gitignored 原始证据原样保留；合并树上聚焦契约八套件复跑 **407 passed**（canonical venv、专用 basetemp）+ `git diff --check` 干净；分支按 supervisor 指令 push 并向 main 开 PR。

- M14-121 监控告警分发回环运行时闭环（测试/文档切片，分支 `ops/m14-121-alert-dispatch-loopback-runtime`，基于 main `2b1c2dd4`，单 local commit，不 push）：新增黑盒集成测试 `services/api/tests/test_monitoring_alert_dispatch_runtime.py`，闭合 M14-119 契约测试（FakeTransport 注入）留下的「真实 Transport 运行时行为未实证」边界——ephemeral 回环接收器（仅绑定 127.0.0.1 动态端口、用毕全清理、无法绑定即 skip；头契约仅内存断言、记录面只留布尔/哈希/固定词汇）+ 真实 CLI 子进程（`--allow-loopback-http --execute --confirm "EXECUTE MONITOR ALERT DISPATCH"`）实证：真实 2xx 交换（接收器恰一次 POST；Bearer/Content-Type/Accept/User-Agent 头契约在真线上成立；线上 body SHA-256/字节数与 dispatch 报告登记的 payload.sha256/bytes 逐字节对账；报告 SHA-256 独立重算对账；payload 键集精确）；sanitized 报告/台账（台账恰一行 15 键精确；token/完整 URL/127.0.0.1 字面量绝不出现在任何落盘工件与子进程输出）；幂等重复拒绝（同报告二次 execute → exit 2 + duplicate-dispatch + 零重发 + 台账/工件零追加）；fail-closed 豁免门运行时收紧（不加旗标 → scheme-not-https 拒绝、零请求零工件）。零工具源码改动（M14-119 fail-closed 语义零触碰）。测试 3 passed + 既有 76 项契约测试 + 监控家族 8 套件回归全绿 + ruff（默认+F,E9）+ py_compile + `git diff --check` 全净。诚实边界：仅本机回环（零外部端点/零 DNS/零生产接触）；TLS/远端失败面仍未实证，首次真实外发仍留待 supervisor 获准窗口；`production_ready=false` 恒不变。证据 `docs/evidence/m14-121-alert-dispatch-loopback-runtime/README.md`。
- M14-120 Harmony current-main 模拟器回归（构建 + 真实 auth smoke 全链路，分支 `harmony/m14-120-current-main-regression`，基于 main `2b1c2dd`，单 local commit，不 push）：对 current main 真实重跑 Harmony 发布链两步——① 模拟器门禁复核（未 stop/restart；目标恒为 Pura 90 模拟器 `127.0.0.1:5555`，boot=true / API 24 / emulator 6.1.0.117；同刻 `127.0.0.1:15566` 为 Kaihong BotBook，从未用作目标）；② `release_build.py --quiet` 构建通过（exit 0，unsigned HAP `entry-default-unsigned.hap` 220,008 bytes，SHA256 `64F344BE0DAFC143EABCCD19B4CD51AF13278939C710268671DC324E4D51C4D1`，certutil 独立复核一致，无签名材料参与）；③ `auth_smoke_launcher.py --execute --confirm-mutation --target 127.0.0.1:5555` 真实执行通过（exit 0，status=executed）：一次性 loopback 后端 AuthSmokeServer 127.0.0.1:62849（pid 52360，隔离 SQLite + 合成用户，stop_errors=[]），主机侧 auth 契约 7/7 matched，模拟器 UI 12 步 = 11 ok + 1 not_run（唯一 `auth_off_local` 为 expect_auth=on 设计性跳过），request_failures=[] / warnings=[] / toolchain_failures=[]，mutation/cleanup=true（收尾卸载还原）。验证：聚焦 pytest `tests/harmony_release` **524 passed, 1 skipped** + py_compile + ruff（E4,E7,E9,F；tools 全净，tests 仅 1 个 main 既有 E401 非本切片引入）+ `git diff --check` 全净。诚实边界：未签名 HAP、模拟器非真机、loopback 后端非生产后端——不构成签名/真机/生产就绪声明；零生产容器/DB/MinIO/语音/secret 接触；`production_ready=false` 不变。证据 `docs/evidence/m14-120-harmony-current-main-regression/README.md`（前一轮 2026-09-18 部分执行的诚实 not_run 门禁历史原样保留）。
- M14-119 监控告警外发分发最小闭环（工具/测试/文档切片，分支 `ops/m14-119-monitor-alert-dispatch`，基于 main `3d2874b9`，单 local commit，不 push）：新增 `tools/ops/monitoring_alert_dispatch.py`——为既有监控家族补上缺失的最小外部告警分发路径：校验既有 production_monitor JSON 报告（schema/身份常量复用 `monitoring_history` 单一事实源；counts ↔ alerts 与 overall ↔ counts/partial 重算对账——只对账不重判）后在既有 alerts 之上判定分发（warn/critical 告警或 incomplete 才发；ok 零告警 skipped-no-alerts exit 0）。默认 plan/validate 零网络零分发（Transport 绝不构造，计数工厂测试锁定）；execute 需旗标 + `--confirm "EXECUTE MONITOR ALERT DISPATCH"`（一字不差）+ 操作者 secret 文件三者齐备。单一通用 HTTPS webhook sink：URL/token 恒来自操作者 secret JSON，绝不回显/绝不入任何输出；URL fail-closed 校验（生产恒 https；http 仅经显式 test-only 旗标放行且仅限字面回环 IP；私网/链路本地/保留 IP 与 localhost 拒绝；userinfo/query/fragment 拒绝）。payload 版本化 + 固定词汇 + 有界（summary counts/status/alert codes ≤64 + 报告身份 stem/SHA-256/collected_at；ASCII-safe + 16 KiB 硬顶）——绝无原始日志/env/端点/token/容器体/DB URL/绝对路径/阈值 detail。fail-closed：malformed 报告、secret 缺失/非法、unsafe URL、非 2xx/超时/连接异常、输出 symlink、工件名防碰撞、台账 malformed/重复记账；失败的分发恒可见（dispatch_status=failed）且绝不入台账、绝不报告为 sent。sanitized 分发台账 `dispatch-ledger.jsonl` 仅成功后原子追加，同报告 SHA-256 重复分发拒绝（幂等门先于发送）。首片刻意最小：单 sink、单次发送、零重试、无 SMTP/Alertmanager/UI/调度。契约测试 `services/api/tests/test_monitoring_alert_dispatch.py` 76 项全过（全部注入 FakeTransport/FakeClock，构造上零网络）+ 监控家族回归全绿 + ruff（默认+F,E9）+ py_compile + `git diff --check` + 秘密扫描全净。诚实边界：本切片未联系任何真实外部端点，`production_ready=false` 恒不变，不解除任何 release blocker。证据 `docs/evidence/m14-119-monitor-alert-dispatch/README.md`。

- M14-118 post-cutover evidence watch 只读工具与契约测试（工具/测试/文档切片，分支 `ops/m14-118-post-cutover-watch`，基于 main `1a89559`，单 local commit，不 push）：新增 `tools/ops/post_cutover_watch.py`——把 M14-117 生产切换后 canonical 证据完整性检查（清单 + 哈希，非生产健康巡检）固化为单一 fail-closed 只读工具。默认 plan 零副作用（零读零写、stdout 不回显绝对路径/secret）；显式 `--execute` 才读取证据：SHA256SUMS 严格解析（64 位小写 hex + 两空格 + 相对 POSIX 路径；恰一个行尾 `\r` 容忍——实测 canonical 索引即 Windows CRLF 形态；空/畸形/重复/自引用/路径逃逸固定词汇拒绝）→ 9 项分组/关键文件集合契约（7 分组具名集合精确匹配 + key-files 8 文件 + index-integrity 恰 25 条目）→ 逐文件 symlink/缺失/读取/哈希复核 → 全新目录 JSON+MD 原子报告（仅相对路径/字节数/SHA-256/固定词汇，零墙钟逐字节确定性；`release_ready=false`/`production_ready=false` 恒不变，通过仅表示 evidence inventory verified）。退出码 0 plan / 1 verified / 2 可判定失败（诚实 failed 报告落盘）/ 3 结构性拒绝。零网络/零子进程/零 env 读取/零生产接触（token 扫描 + AST import 白名单 + socket/subprocess 双阻断锁定）。契约测试 `services/api/tests/test_post_cutover_watch.py` 43 项全过；真实 canonical 一次只读冒烟 exit 1 verified（25 条目、9 检查全过、25 文件哈希一致，时点事实）。诚实边界：本切片未执行生产巡检、未验证回滚、未解除 release-approval/human-only。证据 `docs/evidence/m14-118-post-cutover-watch/README.md`。

- M14-117 生产切换与运行验收证据收口（真实生产切换 + 验收/docs-only 回填；分支 `ops/m14-117-production-cutover-evidence`，文档基点 main `6cc20dfe9656c20f6663433c72c5441a62c9b574`，实际生产发布源 `2619ea77f3db291901e48eacdeea064b6f9b6fdb`——两 commit 差异仅 M14-116 docs-only，运行时代码一致）：切换前只读 preflight 5/5、`aios-backup-v1` 备份 30 表/2 文件（manifest SHA256 `09dd1d83…5716aa9`）、env 手术仅改 API/Web image tag 两键且键集合不变；生产 API/Web 切至 `m14-117-production`（镜像 digest 分别 `sha256:a10b4b62…8db37b5` / `sha256:95aff24f…aacd03c`，容器 `c240a736…16b8bfd` / `11cb1203…0bf7b0`，healthy），Postgres/Redis/LiveKit/MinIO/SearXNG 未重建且 healthy，FunASR/CosyVoice 未触碰。切换后 provider smoke local 三槽位 pass（search 4783ms results=5；ASR 1312ms/42 bytes + TTS 3079ms/226604 bytes RIFF WAV；LLM 11854ms rubric `[True,True]` conf=1.0，4 个失败 attempt 保留）、真实浏览器四路径 `OVERALL=PASS`（零 page error/意外 console error/横向溢出）、监控第二轮 34/0/0 且 partial=false、7 端点正式复测全 200（SearXNG 实际端口 8878，错误端口 attempt 保留）、API/Web 日志 secret 扫描均 `leaked_keys=NONE`、canonical env recovery dry-run OK（9/9 pin、6/6 healthy、语音 healthy untouched）。RC workflow run `35930556891` success，artifact `10780298803` digest `sha256:e86f9298…ab9727d`；本地隔离 RC 5 服务 healthy、8/8 probes pass、容器/卷清理 0 残留，报告 failed 仅因无关 `moneyprinterturbo-api` 状态文本漂移，不改写结论。诚实边界：`release-approval` human-only 从未发生，`release_ready=false` / `production_ready=false` 不变；时点验收不承诺窗口外状态；回滚演练未执行。证据 `docs/evidence/m14-117-production-cutover/README.md`（gitignored canonical 25 文件 + SHA256SUMS）。
- M14-116 current-main 发布证据刷新（ci-main + release-check 真实重跑 + provider-smoke 首次 stage + long-soak 只读复用 + cockpit 零 blocker 聚合）（证据刷新切片，ci-main/release-check 本轮真实重执行 + provider-smoke/long-soak 只读哈希锁定复用 + 文档，零应用代码/配置/工具改动；分支 `ops/m14-116-current-main-release-evidence`（独立 worktree，基于 main `2619ea77f3db291901e48eacdeea064b6f9b6fdb`（PR #202 merge = M14-115 合入，精确基点），单 commit，push 分支并开 PR（任务书指令，与 M14-105/M14-107 不 push 口径不同））：M14-107 证据 @ 22a9cbf 对 2619ea7 已 stale（区间多个 PR merge 含 M14-115 真实代码变更——preflight search 超时 30s 分档 + 1 契约测试）——本切片刷新代码绑定两门、**首次 stage provider-smoke 真实 pass 证据**（M14-115 supervisor 生产恢复轮 2026-09-23T18:57Z 三步冒烟聚合产物，SHA256 `899feecb…` 564 bytes 逐字节一致复用，零冒烟执行/零 provider 接触/源文件零改动）、long-soak 沿 M14-107 同款只读复用（同哈希 `d939c652…` 817 bytes，M14-106 运维轮 24h 窗口 2026-09-22T02:00:01Z→2026-09-23T02:00:01Z、97 ok/0 warn/0 critical、max gap 17.25m≤20、span 恰 1440），以 M14-91 cockpit 重新聚合；绝不手改 gate JSON、绝不合成 pass、绝不搬运哈希不符旧 JSON 冒充 current。ci-main：`gh api` 归档 head_sha=2619ea7 的 runs/jobs 原始 JSON（raw/gh-runs-2619ea7.json、raw/gh-jobs-35921247552.json），断言（push/main 唯一 run、conclusion=success、5/5 jobs 精确集合 API/Docker/Release tools/Android/Web、无重复、run_number 525）全过后按 `_eval_ci_main` 契约程序化派生 `ci-main.json`（run **35921247552**，created 2026-09-23T21:15:02Z，1193 bytes）。release-check：worktree 从零 uv venv CPython 3.12.14（59 packages）+ npm ci 411 packages，运行前复核 HEAD==2619ea7 且 porcelain 空（declared-head 诚实性前提），`release-check-isolated --json` **exit 0 / all_green=true / 10/10 pass**（generated_at 2026-09-23T21:45:36Z；api-test **pytest 4433 passed, 33 skipped, 1 warning in 269.80s**——较 M14-107 的 4233 恰 +200 = 22a9cbf..2619ea7 区间各切片新增测试累计对账，实测吻合非硬编码；migration head==0027_audit_chain/backup tables:30 files:1/voice local 17324 bytes/license/e2e 5 步 1003 ms 全过；临时 API 127.0.0.1 动态端口已收尾），原始产物逐字节复制为 canonical `release-check.json`（2491 bytes）。cockpit：docs 编辑前、HEAD 干净时重新聚合（6 个生产状态源文件 staging 前 sha256 复核与 M14-91 登记值全 MATCH 6/6：audit-chain-anchor/anchor-companion=M14-87、production-preflight/legacy-papers/draft-ownership=M14-83、backup-restore=M14-85），显式声明 current-head 与 release-check head=2619ea7。结果：**evaluator pass=9 / pending=0 / blocked=0 / missing=2 / malformed=0 / tampered=0**，**cockpit_ready=true、cockpit_blockers=[]、required_not_staged=[]、exit 0——M14-91 cockpit 落地以来首次**（M14-105 pass=7→M14-107 pass=8→本轮 pass=9，blocker 2→1→0）；ci-main/release-check stale=**current**、provider-smoke 首次 staged 即 pass（local 拓扑三槽位 pass）、long-soak staged pass；**release_ready=false、production_ready=false 不变**——not_pass_required 恰为 `release-approval`（human-only 从未发生，cockpit 按策略永不接受、不计 blocker——「无技术 blocker」与「不可放行」同时成立），not_pass_optional 为 `turn-tls`（optional 不阻断）；staged 10 文件（9 门 + anchor companion）工具内建断言 + 外部独立复核 **10/10 IDENTICAL**（清单归档 canonical staged-inventory.txt）。验证：聚焦契约八套件（cockpit 三件套 + release 三件套 + provider 三件套）**407 passed, 1 warning**（6.83s；Windows 坑如实记录：pytest --basetemp 不自动创建缺失父目录链，先 mkdir -p 再跑，否则 tmp-fixture 测试全部 setup-error）+ `ruff check services/api` 全绿（零 Python 改动基线复核）+ canonical 完整性 `tr -d '\r' < SHA256SUMS | sha256sum -c -` **18/18 OK**（SHA256SUMS CRLF 行尾，M14-50 已知形态）+ JSON 契约断言脚本 **53 项全过** + canonical 18 文件秘密扫描五类模式 **0 命中** + `git diff --check` 干净（docs-only）。证据 `docs/evidence/m14-116-current-main-release-evidence/README.md`（唯一入库证据文件；gitignored canonical `.verify/artifacts/m14-116-current-main-release-evidence/` 18 文件 + SHA256SUMS：四 gate JSON、raw gh-runs/gh-jobs、cockpit-report、staged-inventory、八份执行日志、两份空 stderr 捕获）。诚实边界：cockpit_ready=true ≠ 可发布（release-approval human-only 缺席即不放行）；provider-smoke/long-soak 均为各运维轮时点证据不承诺窗口外状态；production-state 五门为历史 canonical 快照呈现、效力判断留 supervisor；生产仍运行 m14-70 镜像，零生产触碰、不授权任何部署；代码绑定门只对 2619ea7 成立、main 再前移即再 stale。同步更新 ROADMAP（M14-116 状态更新）与 PROJECT_STATUS 顶部任务结构（M14-116 接替顶部、M14-115 移为次席）。
- M14-112 provider-smoke 前置只读预检与失败归因面（实现/测试/文档切片，新 ops 模块 + CLI 子命令 + 契约测试 + 文档，不 push；分支 `ops/m14-112-provider-smoke-preflight`（独立 worktree，基于 main `2b81ec841a9a9f30917961a2058f0f33688cd5b4`（PR #199 merge = M14-111 合入，精确基点），单 local commit）：把 M14-104 实证的「冒烟失败先于冒烟脚本即可判定」（SearXNG 在线但上游引擎全数不可达、Ollama 端点进程缺席、注册表代理劫持 loopback 探测）固化为**可检视的只读预检面**——新模块 `services/api/app/ops/provider_smoke_preflight.py` + CLI `python -m app.ops.cli provider-smoke-preflight [--voice-mode {local,hybrid,cloud}] [--search-endpoint/--asr-endpoint/--tts-endpoint/--llm-endpoint/--llm-model] [--json]`：对三个门 provider 做有界只读 HTTP 预检（10s 固定超时、不追 redirects、GET-only）——search/SearXNG 只读 `/search?format=json` 形状判定 + `unresponsive_engines` 上游归因（新/旧自报形态都解析）；local 拓扑 ASR/TTS `/health` listener 就绪（与 smoke_local_voice 同契约）；cloud/hybrid 拓扑语音槽位**不检凭据**如实 `not_probed/external_credentials_not_inspected`；LLM/Ollama 兼容网关 `/api/ps` 模型驻留探测，清晰区分端点缺席/模型缺席/超时/HTTP 失败/响应畸形。固定词汇闭集（status ready/not_ready/not_probed、overall pass/blocked/partial、11 种 reason、6 种全部指向**外部**动作的 recommendation、确定映射）；providers 键序与语音拓扑**直接 import** release-readiness `SMOKE_PROVIDERS`/provider-smoke-evidence `VOICE_MODES` 权威常量（零复制防漂移，测试交叉锁定）；loopback 探测恒 `trust_env=False`（M14-100/106 同口径）且显式观测 ambient 代理压力（getproxies/proxy_bypass 布尔判定，**代理值绝不进入输出**——可能内嵌凭据；endpoint URL 含 userinfo（user-only 与 user:password 两形态）/query//fragment 一律**先于探测 fail-closed 拒绝**且不回显——凭据绝不进入探测请求与报告；远端自报字符串（unresponsive 引擎名/错误类、驻留模型名）进入报告前逐项剔除控制字符并截断到 128 码点，叠加名单条数上限——任意外形/体量的 provider 响应都有确定的报告体量上界（supervisor 修正 Round 1/2）。只读与诚实护栏：stdout-only 零子进程/零文件写入/零服务生命周期变更/零 secret 读取（源码级 ast 守卫测试锁定）；不生成 provider-smoke.json、不触碰任何 release gate——报告恒 `production_ready=false`/`release_readiness_evidence=false` 自声明，喂给 release-readiness provider-smoke 门评估器必 `MalformedEvidence` 拒收（测试锁定），摘要含「预检 pass 不代表 provider-smoke 已通过」固定边界；预检 pass 只代表前置可观测就绪。既有 provider-smoke 行为零改动（provider_smoke_evidence.py 与三个冒烟脚本零触碰）。验证：新契约测试 `tests/test_provider_smoke_preflight.py` **54 passed**（零网络零子进程——fake get 替身 + MockTransport + socket 拨号禁令）+ 邻域回归十一套件 **359 passed** + CLI 依赖面六套件 **234 passed, 2 skipped** + ruff（默认与 `--select F,E9`）+ py_compile + `git diff --check` 全净；并在当前 main 基点真实只读预检（修正前后各一次、归因一致；默认端点，零环境注入）：voice ready（8010/8011 双 200）、search not_ready/upstream_failure（SearXNG 200 但五引擎全 `HTTP connection error` → repair_upstream_network_externally）、llm not_ready/endpoint_absent（11434 连接被拒 → start_externally_then_rerun）、overall blocked exit 1——与 M14-104 blocker 归因一致且先于冒烟即得；全程零服务变更。**诚实边界：预检 pass != provider-smoke 通过；本切片未运行任何冒烟、未生成 provider-smoke.json、不解除任何 release gate；search/llm 的解除是外部运维动作留 supervisor 决策；`production_ready=false` 不变。**证据 `docs/evidence/m14-112-provider-smoke-preflight/README.md`（真实运行原始证据 gitignored SHA256SUMS 锚定）。同步更新 DEVELOPMENT（M14-112 章节）、ROADMAP（M14-112 状态更新）与 PROJECT_STATUS 顶部任务结构（M14-112 接替顶部、M14-111 移为次席）。
- M14-111 监控管道四步序列自然调度验收（docs-only 证据回填，零生产触碰、零代码/测试/CI/调度配置/脚本/tracked JSON 改动，不 push；分支 `ops/m14-111-monitoring-pipeline-natural-acceptance`（独立 worktree，基于 main `196da05a6e1e3c0971c1f93c84d9bcb1d46f6e62`（PR #198 merge = M14-110 合入，精确基点），单 local commit）：把 M14-110 四步管道（monitor → history → insights → calibration）**合入后的第一个自然调度轮**回填为可审计仓库证据——计划任务 `AIOS-Monitoring-Pipeline` 于 2026-09-23T13:00:01Z–13:00:03Z 自行执行，本切片未运行任何管道/生产工具，仅对 supervisor 已验收事实在 canonical gitignored 证据目录只读复核（全部一致）后回填文档。验收事实：`schema_version=1`；`config.sequence` 精确 `[monitor, history, insights, calibration]`；`overall_status=ok`；各步 monitor ok/exit 0/1.210s、history ok/0/0.297s、insights ok/0/0.146s、calibration ok/0/0.138s；管道锁 acquired+released；calibration 命令身份精确 `['<python>','tools/ops/monitoring_threshold_calibration.py','--format','json']`（M14-110 固定形态，零校准注入）；`calibration.json` 8909 字节、SHA-256 `2b53fe9b82eea5534b44f4d31128b5c28ea78563a442bd7238da71b3d07ed9f0`、`persisted-from-stage-stdout`、ASCII-safe（零非 ASCII——M14-110 ensure_ascii 修复在真实调度链路按设计生效）——**第四步首次由真实调度轮产出**；六个被引用工件（`monitor-20260923-130001.json` 19005 B/`76aed8fe…69e4`、`history.jsonl` 755728 B/`8edcf9d4…14a2`、`history-summary.md` 1892 B/`4912daa0…8385d`、`insights.json` 12180 B/`51fb7900…d0a1`、`insights-summary.md` 4704 B/`378b57d2…9af3`、`calibration.json` 8909 B/`2b53fe9b…ed9f0`）哈希/尺寸独立重算全 MATCH（复核完成于 13:15 后续自然轮之前；固定名工件（history.jsonl/insights.*/calibration.json）为**最新成功轮产物**、后续成功轮按设计覆写——13:00 首轮产物的权威绑定 = 13:00 报告内 SHA-256/bytes，后续轮覆写致当前固定名文件哈希不同**属预期、非篡改**；后续 2026-09-23T13:15:01Z–13:15:03Z 自然轮亦已全步 ok 并触发该预期覆写）；标定窗口 scanned 500/取最新 200（ok=200/warn=0/critical=0、newest 2026-09-23T13:00:01Z），建议仅咨询性（advisory）、**零阈值变更**；13:00 轮为该目录首个四步报告（12:45 及更早均三步口径）。**诚实边界：仅证明 M14-110 合入后第一个自然四步轮端到端 ok（单轮 ≠ 长期稳定性，不证明调度连续性/重建/重置路径）；不解除 provider-smoke、release approval 或任何 release gate；`production_ready=false` 不变，不授权任何部署；M14-110 切片自身零 execute 的历史边界保持不变（自然轮互补非改写）。**验证：自然轮报告 JSON 字段逐键断言 + 六工件 SHA-256/bytes 独立重算 MATCH + ASCII-only 复核 + `git diff --check` 干净（docs-only，仅五个预期 docs 路径）。证据 `docs/evidence/m14-111-monitoring-pipeline-natural-acceptance/README.md`（唯一入库证据文件；canonical 工件 gitignored 只读核验不入库）。同步更新 ROADMAP（M14-111 状态更新）、PROJECT_STATUS 顶部任务结构（M14-111 接替顶部、M14-110 移为次席）与 tools/ops/README.md（仅把 M14-110 状态文本中「真实调度轮尚未发生」更新为自然验收事实，`production_ready=false` 保留）。
- M14-110 监控阈值标定管道集成（实现/测试/文档切片，不 push；分支 `ops/m14-110-monitoring-calibration-pipeline`（独立 worktree，基于 main `abdde29c700dd15ea5ad15a703c2009e3962d579`（PR #197 merge = M14-109 合入，精确基点），单 local commit）：把 M14-109 `monitoring_threshold_calibration.py` 集成为 `monitoring_pipeline.py` 的**显式可测试第四步**——序列升级 monitor → history → insights → calibration。**管道集成契约**：calibration 仅前三步全 ok 后运行（任一前置失败/跳过 → skipped + 固定词汇原因 `insights-status-<status>`，前置事实绝不遮蔽）；固定命令白名单第四形态 = `<python> monitoring_threshold_calibration.py --format json`（仅形态旗标——JSON 产物契约所必需；恒不带 --history/--samples/阈值参数，输入面全部经校准工具既有默认值生效；管道 CLI 结构性零校准注入面）；**唯一 stdout 捕获步**——stdout 捕获为内存产物 → JSON 产物契约校验（顶层对象且 schema_version/tool 与受支持契约**精确匹配**，管道侧常量经回归测试与 standalone 工具常量交叉 pin；malformed/版本或身份不匹配 = 可见失败 `calibration-output-not-json`，绝不静默接受）→ redact 终防线 + symlink 拒绝 + 原子写固定名 `calibration.json`（管道工件目录内；**管道独占持久化**——校准工具零文件写入契约不变，history.jsonl 绝不改动）；非零退出/超时/执行错误/写入拒绝均为可见失败，失败/跳过轮绝不写、绝不引用旧 calibration.json；超时预算 calibration **1–5s（默认 5s，supervisor Round 1 边界——不把 PT12M 用满）**：四步硬顶之和 540+120+50+5=715s < PT12M=720s 且**恒留 ≥5s** 给管道自身开销（启动/锁/证据报告/调度器余量），三步既有硬顶 710s pin 不变，默认总和 590s；报告 schema **保持 v1**（add-stage-keep-version，M14-21 加第三步同款先例——stages/config 加键扩展、既有键语义零变化）；plan 惰性不变（四步全 planned、零 Runner 构造、零 calibration 产物）。**standalone 工具唯一调整**：json 模式输出恒 **ASCII-safe**（ensure_ascii 转义——JSON 文档语义逐键等值，M14-109 既有 57 项测试零改动全过；summary 人读模式不变）——根因（supervisor 冒烟实证）：真实调度链路在 Windows ACP=cp936 且无 PYTHONUTF8 时子进程以 GBK 写含中文 JSON、管道 UTF-8 捕获必然字节损坏，ASCII-safe 使输出任意子进程编码下字节恒定（回归测试 pin 全 ASCII + 语义还原 + 无 PYTHONUTF8 真实子进程两轮字节逐位相同）。**消费面最小同步**：`pipeline_incident_review.py` stages 键集 +calibration（子集校验——旧两步/三步与新四步报告同面可解析）+ 归因循环涵盖第四步 + calibration「退出 0 失败」按 stage failure_category 原固定词汇引用。**验证**：监控家族九套件全绿（supervisor 终验命令口径）+ 真实 standalone 冒烟（supervisor 已执行：无 PYTHONUTF8、canonical history.jsonl 只读——输入 SHA-256 前后不变，输出两轮 SHA-256 相同 `FEAFBDE8…494DF`、9061 字节、零非 ASCII）+ py_compile + ruff（默认与 `--select F,E9`）+ `git diff --check` 全净。**本切片零真实管道 execute、零调度注册/改动；第四步真实调度轮尚未发生（切片时点快照；已由 M14-111 自然轮验收补齐：2026-09-23T13:00Z 首个自然四步轮全 ok）；不构成 production readiness 宣称，不解除任何 release gate；`production_ready=false` 不变。**证据 `docs/evidence/m14-110-monitoring-calibration-pipeline/README.md`。同步更新 tools/ops/README.md（管道节四步 + M14-110 状态 + M14-109 管道集成注记）、ROADMAP（M14-110 状态更新）与 PROJECT_STATUS（M14-110 接替顶部任务）。
- M14-109 监控阈值标定/评估工具（实现/文档切片，新 ops 工具 + 契约测试 + 文档，不 push；分支 `ops/m14-109-monitoring-threshold-calibration`（独立 worktree `m14-109-monitoring-threshold-calibration`，基于 main `ef95ab699f900c416850a62762521b69681a549f`（PR #196 merge = M14-108 合入，精确基点），单 local commit）：填补 monitoring 家族「阈值随时间的标定」工程缺口——把 M14-13 `monitoring_history.py` 已产出的 canonical `history.jsonl` 固化为**离线、只读、fail-closed 的监控阈值标定/评估面**——新工具 `tools/ops/monitoring_threshold_calibration.py`（CLI：`--samples` 有界样本窗口（默认 200、界 1–5000，窗口 = 最新 N 条实际观测样本 + 显式 truncated_older_count；**全文件行级校验恒先行**——窗口外交替 malformed 行仍整体拒绝，不伪造时序/不填充缺失点）、评估配置 `--latency-warn-ms`/`--latency-critical-ms`/`--log-error-warn`/`--log-error-critical`（缺省 = production_monitor 既有默认阈值 source=existing-defaults，显式提供 source=explicit；有限性/配置界/严格 warn<critical 校验）；标定面 = 五端点 latency_ms + 六服务 log_error_totals 的分位数 min/p50/p90/p95/p99/max（**nearest-rank**，rank=ceil(fraction·n)）+ 候选阈值建议（warn=窗口 p95/critical=窗口 p99，`applicable` 机械判定——严格 p95<p99 且双双落在 production_monitor 配置界内，不适用固定词汇原因 degenerate-window/below-minimum/above-maximum，建议值如实保留绝不抬升）+ 阈值评估（告警语义 `value >= warn`/`>= critical` 含边界与 production_monitor 同口径；coverage_rate/alarm_rate/critical_rate；**ok_status_conflict = 阈值评估结果与历史 overall_status==ok 样本的代理分歧**（系统自身历史聚合分类的代理口径，不是误报率/真值标注），ok_status_conflict_rate 分母 = 窗口样本总数）；配置阈值与建议阈值双评估并排 = 建议与既有阈值对比；**restart 阈值为 M14-23 增量语义，累计 restart_counts 不作标定输入——诚实排除**）；stdout-only 双 format（summary 人读 / json 单文档机器可读，边界注记双形态恒包含）；绝无原始日志/密钥/secret/env 值/绝对本机路径；任何拒绝固定词汇 + exit 2 + **零部分输出**；零墙钟（同参数两次运行 stdout 逐字节相同）。单一事实源（零平行 schema）：画像/schema 常量与行级加载复用同仓 `monitoring_history` + `monitoring_insights.parse_history_text` 已测语义（M14-108 同款），**既有阈值基准与配置界复用同仓 `production_monitor` 常量**（仅导入常量定义，从不调用其任何采集/网络/子进程面）——三既有工具零行为改动（监控家族回归 300 passed 实证）。只读纪律：零网络/零子进程/零 env 读取/零计划任务/零生产容器·DB·MinIO·secrets 接触/零服务启停/**零文件写入**（只读 Store 协议层面即无写面——exists/is_dir/is_symlink/read_bytes 四方法，只写 stdout；绝不改动/删除输入工件）；symlink 目标/现存 symlink 祖先/缺失/目录形态一律拒绝；malformed/乱序/重复/混档/超 5000 一律拒绝。新契约测试 `services/api/tests/test_monitoring_threshold_calibration.py` **57 项**（结构契约 4——源码禁止副作用 token + socket/subprocess 双阻断端到端 + 零新增文件 + ops README 文档化 + 单一事实源常量复用（含 production_monitor 阈值基准）；参数 fail-closed 17 参数化（参数拒绝路径 RealStore 零构造结构性证明）；路径防御 5（真实面 symlink + FakeStore）；行校验透传 13；标定语义 14（nearest-rank 精确值/建议规则与 applicable 三原因/含边界评估语义/默认评估=既有阈值/窗口取最新+全文件校验先行/无 ok 参考时 ok 分歧恒 0/restart 不入标定面）；输出卫生 4（summary 与 json 逐字节可复现/投毒不泄漏/边界注记双形态/拒绝零正文）），tmp_path/FakeStore 模式与既有 test_monitoring_history_query.py 风格一致。验证：聚焦契约测试 **57 passed** + 监控家族回归（calibration/history/insights/query 四套件）**357 passed** + ruff（默认规则与 `--select F,E9`，新脚本+新测试）全绿 + py_compile 通过 + 真实 CLI 端到端 smoke（canonical venv 直跑，fixture 经 producer 函数 `monitoring_history.validate_report`+`build_record` 生成 canonical 形状行——标定面与产出面同构实证，summary/json 双形态 rc=0，nearest-rank 分位数精确对账 p50=64/p95=73/p99=74、建议 warn=73/critical=74 applicable=true、既有阈值评估告警 0/20、建议阈值评估告警 2/20（ok 分歧率 0.100000——代理分歧口径，非误报率）——建议与既有阈值对比完整可见）+ `git diff --check` 干净。证据 `docs/evidence/m14-109-monitoring-threshold-calibration/README.md`。**诚实边界：这是离线标定/评估工具，不改变生产阈值、不接外部告警、不解除 provider-smoke/long-soak/release gates，不授权任何部署；本切片从未对真实生产 history.jsonl 执行过标定/评估（全部验证基于合成 fixture——真实生产延迟低于 production_monitor 配置下界时建议恒 below-minimum 如实呈现）；production_ready=false 不变。**同步更新 tools/ops/README.md（M14-109 章节）、PROJECT_STATUS 顶部任务结构（M14-109 接替顶部、M14-108 移为次席）与 ROADMAP（M14-109 状态更新）。
- M14-108 监控历史时序查询工具（实现/文档切片，新 ops 工具 + 契约测试 + 文档，不 push；分支 `ops/m14-108-monitoring-history-query`（独立 worktree `m14-108-monitoring-history-query`，基于 main `9729fa5b1b5bddba1331ef599911e9d2c832c15a`（PR #195 merge = M14-107 合入，精确基点），单 local commit）：把 M14-13 `monitoring_history.py` 已产出的 canonical `history.jsonl` 固化为**安全、离线、可测试的只读查询面**——新工具 `tools/ops/monitoring_history_query.py`（CLI 查询：`--start`/`--end` UTC 时间窗（**两端含边界**，start>end 拒绝）、`--status` 恒 ∈ {ok,warn,critical}、`--service`/`--endpoint` 维度选择（恒 ∈ 六服务/五端点画像——切片聚合与记录投影而非记录过滤，canonical 记录是完整栈样本）、`--limit` 默认 50 界 1–500（保留最新 N 条 + 显式 truncated_older_count；**聚合恒全窗口口径**，limit 只界记录列表）；stdout-only 双 format（summary 人读 / json 单文档机器可读——仅从合法历史记录派生的聚合与有界记录投影，绝无原始日志/密钥/secret/env 值/绝对路径）；有界参数全 fail-closed 且先于任何读取（参数拒绝路径 RealStore 零构造结构性证明）；任何拒绝固定词汇 + exit 2 + **零部分输出**；零墙钟（同参数两次运行 stdout 逐字节相同）。单一事实源（零平行 schema）：schema/画像常量复用同仓 `monitoring_history`，canonical 行级校验**委托** `monitoring_insights.parse_history_text` 已测语义（行 schema 严格校验/行序严格递增 (collected_at, source_stem)/单一 project/样本量界 1–5000，固定词汇拒绝原因透传）——两既有工具零行为改动（监控家族回归 300 passed 实证）。只读纪律：零网络/零子进程/零 env 读取/零计划任务/零生产容器·DB·MinIO·secrets 接触/零服务启停/**零文件写入**（只读 Store 协议层面即无写面——exists/is_dir/is_symlink/read_bytes 四方法，只写 stdout；绝不改动/删除输入工件）；symlink 目标/现存 symlink 祖先/缺失/目录形态一律拒绝。新契约测试 `services/api/tests/test_monitoring_history_query.py` **57 项**（结构契约——源码禁止副作用 token + socket/subprocess 双阻断端到端 + 零新增文件 + 常量单一事实源；参数 fail-closed 21 参数化；路径防御 6（真实面 symlink + FakeStore）；行校验透传 13；查询语义 14（happy/json 结构/含边界/组合/limit 截断/空命中合法/restart_evaluation/投毒不泄漏）；输出卫生 2（逐字节可复现/拒绝零正文）），tmp_path/FakeStore 模式与既有 monitoring_history 测试风格一致。验证：聚焦契约测试 **57 passed** + 监控家族回归（query/history/insights 三套件）**300 passed** + ruff（新脚本+新测试）全绿 + py_compile 通过 + 真实 CLI 端到端 smoke（canonical venv 直跑，fixture 经 producer 函数 validate_report+build_record 生成——查询面与产出面同构实证，summary/json 双形态正确 rc=0）+ `git diff --check` 干净。诚实边界：**这是查询工具切片，不是生产查询服务**；本切片从未对真实生产 history.jsonl 执行过查询（全部验证基于合成 fixture，canonical `.verify` 零触碰）；不构成 provider-smoke、release-check、long-soak 或任何 release blocker 的解除；`production_ready=false` 不变，不授权任何部署。证据 `docs/evidence/m14-108-monitoring-history-query/README.md`；同步更新 tools/ops/README.md（M14-108 章节）、ROADMAP（M14-108 状态更新）、PROJECT_STATUS 顶部任务结构（M14-108 接替顶部、M14-107 移为次席）。

- M14-107 current-main 发布证据刷新（ci-main + release-check + 首次 staged long-soak + cockpit 聚合）（证据刷新切片，ci-main/release-check 真实重跑 + long-soak 只读校验复制 + 文档，零应用代码/配置/工具改动、不 push；分支 `ops/m14-107-current-main-evidence-refresh`（独立 worktree `m14-107-current-main-evidence-refresh`，基于 main `22a9cbf89472faf8cbcef3bbfc2fb2329371287e`（PR #194 merge = M14-106 合入，精确基点），单 local commit）：M14-105 证据 @ e5d5d3a 对 22a9cbf 已 stale（PR #193 证据 docs + PR #194 M14-106 **真实代码变更**——本地语音 provider 与冒烟健康探测 loopback `trust_env=False` 加固 + 新增 6 个契约测试）——本切片刷新代码绑定两门、**首次 stage supervisor 已复核的 24h long-soak pass 证据**、以 M14-91 cockpit 重新聚合；绝不搬运旧 JSON、绝不手改 gate JSON、绝不合成 pass。ci-main：`gh api` 归档 head_sha=22a9cbf 的 runs 与 jobs 原始 JSON，断言（push/main 唯一 run、conclusion=success、5/5 jobs 精确集合 API/Docker/Release tools/Android/Web、无重复）全过后按 `_eval_ci_main` 契约程序化派生 `ci-main.json`（run **35811421324**/run_number 509，created 2026-09-23T02:42:25Z；断言脚本 ruff 通过）。release-check：从零 uv venv CPython 3.12.14 + api/dev requirements（`NO_PROXY='*'` 直连镜像）+ npm ci 411 packages，运行前复核 HEAD==22a9cbf 且 porcelain 空，`release-check-isolated --json` **exit 0 / all_green=true / 10/10 pass**（generated_at 2026-09-23T03:04:52Z；api-test **pytest 4233 passed, 33 skipped, 1 warning in 296.02s**——较 M14-105 的 4227 恰 +6 = M14-106 新增 6 个测试的预期对账，实测吻合非硬编码；migration/backup tables:30 files:1/voice local 17324 bytes/license/e2e 全过），原始产物逐字节复制为 canonical `release-check.json`（byte-identical=True）。long-soak：**不重跑、零生产/计划任务接触**——只读校验主仓 `.verify/tmp/m14-106-supervisor-long-soak-rerun/evidence/long-soak.json` 源 SHA256 = `D939C6528B9FE739270FE6EA706837FFA9DC13115665DC90740E6DB53A1056EC`（与任务指定值一致）后逐字节复制为本切片 canonical（817 bytes 同哈希 + JSON 契约断言：audit_schema_version=2、策略 1440/15/20/500、classification=pass）；窗口事实：**24h 2026-09-22T02:00:01Z → 2026-09-23T02:00:01Z，97 ok / 0 warn / 0 critical，max gap 17.25m ≤ 20**。evidence-cockpit：tracked docs 编辑前、HEAD 干净时重新聚合（6 个生产状态源文件 staging 前 sha256 复核与 M14-91 登记值全 MATCH 6/6：audit-chain-anchor/anchor-companion=M14-87、production-preflight/legacy-papers/draft-ownership=M14-83、backup-restore=M14-85），显式声明 current-head 与 release-check head=22a9cbf；**provider-smoke 不 stage**（本基点最新真实执行即 M14-104 的 search/llm 失败轮，aggregate 未运行、无 provider-smoke.json，required 未 stage 按收紧语义如实阻断，不搬运 M14-88/M14-98 旧 JSON 冒充 current）。结果：evaluator **pass=8 / pending=0 / blocked=0 / missing=3 / malformed=0 / tampered=0**，**cockpit_blockers = `provider-smoke:not-staged-required`（唯一，较 M14-105 双 blocker 收窄——long-soak 缺口已由 supervisor 复核的 pass 证据闭合）**；ci-main/release-check stale=**current**、long-soak staged pass（真实 24h 稳定窗口经 `_eval_long_soak` 全语义校验）；release_ready=false、production_ready=false、cockpit_ready=false、exit 1（诚实预期，不强制 0）；staged 9 文件（8 门 + anchor companion）工具内建断言 + 外部独立复核 **9/9 IDENTICAL**（清单归档 canonical staged-inventory.txt）。验证：cockpit 三件套 **145 passed**（2.17s）+ release-check 三件套 **137 passed, 1 warning**（2.86s）+ `ruff check`（4 个断言/复核脚本 + services/api 全量）全绿 + canonical 8 份 JSON `json.load` 通过 + SHA256 复核（release-check canonical==隔离原始、long-soak canonical==M14-106 源）+ `git diff --check` 干净（docs-only）。证据 `docs/evidence/m14-107-current-main-release-evidence/README.md`（唯一入库证据文件；gitignored canonical `.verify/artifacts/m14-107-current-main-release-evidence/` 13 文件 + SHA256SUMS：三 gate JSON、raw gh-runs/gh-jobs、cockpit-report、staged-inventory、执行日志）。诚实边界：long-soak pass 是 M14-106 运维轮时点证据（窗口外状态不承诺）；provider-smoke 解除（出站网络 + Ollama 在场 + GPU 空闲窗口重跑 + aggregate）是后续运维动作留 supervisor 决策；release-approval human-only 从未发生；production-state 五门为历史 canonical 快照呈现、效力判断留 supervisor；生产仍运行 m14-70 镜像，零生产触碰、不授权任何部署。同步更新 ROADMAP（M14-107 状态更新）与 PROJECT_STATUS 顶部任务结构（M14-107 接替顶部、M14-105 移为次席）。
- M14-105 current-main 代码绑定门证据刷新 + evidence-cockpit 聚合（证据刷新切片，真实重跑 + 文档，零应用代码/配置/工具改动、不 push；分支 `ops/m14-105-current-main-release-evidence`（独立 worktree `m14-105-current-main-release-evidence`，基于 main `e5d5d3a9580d355458a8159e5fa936d30e0b2a73`（PR #192 merge = M14-104 合入，精确基点），单 local commit）：M14-97 证据 @ b374aa5 对 e5d5d3a 已 stale（b374aa5..e5d5d3a 9 个 PR merge、32 文件 +5049/−80，services/api 测试集大量真实新增）——本切片对 current main 只刷新代码绑定两门并以 M14-91 cockpit 重新聚合，绝不复制 M14-97 产物（全部本轮新执行）、绝不手改 gate JSON、绝不搬运 M14-88/M14-98 旧 provider-smoke JSON 冒充 current。ci-main：`gh api` 归档 head_sha=e5d5d3a 的 runs 与 jobs 原始 JSON，断言（push/main、唯一 run、conclusion=success、5/5 jobs 精确集合 API/Docker/Release tools/Android/Web、无重复）全过后按 `_eval_ci_main` 契约程序化派生 `ci-main.json`（run **35805140338**/run_number 505，created 2026-09-23T01:09:40Z；断言脚本 ruff + py_compile 通过）。release-check：从零 uv venv CPython 3.12.14 + api/dev requirements（`NO_PROXY='*'` 直连镜像）+ npm ci 411 packages，运行前复核 HEAD==e5d5d3a 且 porcelain 空，`release-check-isolated --json` **exit 0 / all_green=true / 10/10 pass**（generated_at 2026-09-23T01:32:37Z；api-test **pytest 4227 passed, 33 skipped, 1 warning in 313.06s**——较 M14-97 的 4158 恰 +69 预期对账；migration/backup tables:30 files:1/voice local 17324 bytes/license/e2e 1446 ms 全过），原始产物逐字节复制为 canonical `release-check.json`（byte-identical=True）。evidence-cockpit：tracked docs 编辑前、HEAD 干净时重新聚合（6 个生产状态源文件 staging 前后两次 sha256 复核与 M14-91 登记值全 MATCH：audit-chain-anchor/anchor-companion=M14-87、production-preflight/legacy-papers/draft-ownership=M14-83、backup-restore=M14-85）；**provider-smoke 本轮不 stage**——本基点最新真实执行即 M14-104 的 search/llm 失败轮（aggregate 未运行、无 provider-smoke.json），required 门未 stage 按收紧语义如实阻断。结果：evaluator **pass=7 / missing=4 / blocked=0 / malformed=0 / tampered=0**，**cockpit_blockers = `long-soak:not-staged-required` + `provider-smoke:not-staged-required`**（较 M14-97 多出 provider-smoke——诚实语义从"呈现 M14-88 旧 pass"切换为"required 未 stage 阻断"）；ci-main/release-check stale=**current**；release_ready=false、production_ready=false、cockpit_ready=false、exit 1（诚实预期，不强制 0）；staged 8 文件工具内建断言 + 外部独立复核 **8/8 IDENTICAL**。验证：cockpit 三件套 **145 passed**（2.24s）+ release-check 三件套 **137 passed, 1 warning**（3.88s）+ `ruff check services/api` 全绿 + canonical 7 份 JSON `json.load` 通过 + `git diff --check` 干净（docs-only）。证据 `docs/evidence/m14-105-current-main-release-evidence/README.md`（唯一入库证据文件；gitignored canonical `.verify/artifacts/m14-105-current-main-release-evidence/` 13 文件 + SHA256SUMS：ci-main/release-check gate JSON、raw gh-runs/gh-jobs、cockpit-report、staged-inventory、执行日志）。零生产触碰（容器/计划任务/DB/MinIO/语音/代理/soak/审批/部署零接触；唯一网络访问 = GitHub 只读 API + 包安装）。同步更新 ROADMAP（M14-105 状态更新）与 PROJECT_STATUS 顶部任务结构（M14-105 接替顶部、M14-104 移为次席）。
- M14-104 current-main provider-smoke 门证据刷新（证据刷新切片，真实重跑 + 诊断 + 文档，零应用代码/配置/工具改动、不 push；分支 `ops/m14-104-current-main-provider-smoke`（独立 worktree `m14-104-current-main-provider-smoke`，基于 main `aa4bb55397dba7317f632cfae485867360b85d49`（PR #191 merge = M14-99 合入，精确基点），单 local commit）：M14-98 后 main 前移六个 PR、M14-100 交付的 llm 超时/预算控制（`LLM_TIMEOUT_SECONDS`/`LLM_SMOKE_MAX_TOKENS` + gateway loopback `trust_env=False`）尚未经任何 live 重跑验证——本切片在精确基点从零 worktree venv（uv Python 3.12.14）以仓库既有 `provider-smoke-export` 按 M14-98 同拓扑真实重跑三件套（绝不复用旧 JSON、绝不手改 gate JSON）。结果（窗口 2026-09-23T00:37:12Z–00:49:05Z）：search **fail**（exit 1/5407ms/0 条结果——SearXNG 127.0.0.1:8878 自身 200 但五上游引擎 brave/duckduckgo/google cse/wikidata/wikipedia 全 "HTTP connection error"，宿主直连 google 超时/baidu 200 = 境外网络不可达、出站代理未运行且约束禁启，确定性复现故不重试）；local-voice attempt1 **fail**（4376ms，两 `/health` 报不可达而 curl 同时 200——新发现：Windows 注册表系统代理 `127.0.0.1:7892`（未运行）经 `urllib.getproxies()` 回退劫持 httpx `trust_env` 回环调用，httpx 默认 3/3 ConnectError 10061 vs `trust_env=False` 3/3 200，python 环境变量零代理项）→ attempt2 **pass**（exit 0/29284ms，ASR local-funasr 8926ms/42 字节真实中文转写、TTS local-cosyvoice 19769ms/226604 字节 RIFF WAV；仅以 `NO_PROXY=127.0.0.1,localhost` 调用环境绕过——M14-66/M14-100 既有控制类，理由先录后跑，零代码/服务/判定变更，M14-98 同步为 97934ms）；llm 单次真实尝试 **fail**（exit 1/2575ms `LLM 端点不可用: LLM 传输失败: ConnectError`——Ollama 11434 无监听无进程、服务未运行；M14-100 控制显式套用并回显 `LLM_TIMEOUT_SECONDS=300`/`LLM_SMOKE_MAX_TOKENS=256` 但端点缺席未获实测；重试前置条件"只读核验模型已驻留"无法满足（/api/ps 不可达）故无第二次尝试，启动 Ollama 为安全约束所禁；GPU 100%/15837/16303 MiB 争抢背景如实记录）。**aggregate 未运行、无 provider-smoke.json**（任一步失败即停止）；`release_ready=false`/`production_ready=false` 不变。验证：聚焦契约六件套（provider_smoke_evidence/release_readiness/smoke_llm/smoke_search/smoke_voice_local/provision_ollama_model script）**226 passed**（5.14s）+ ruff（services/api）全绿 + `git diff --check` 干净。证据 `docs/evidence/m14-104-current-main-provider-smoke/README.md`（唯一入库证据文件；gitignored 原始证据 28 文件 + SHA256SUMS，含 attempt1 失败留档、重试理由、注册表代理诊断与运维注记——首轮 `../` 相对输出误落 `services/.verify/`，三 gate JSON 以 mv 字节原样迁回、零内容编辑）。同步更新 ROADMAP（M14-104 状态更新）与 PROJECT_STATUS 顶部任务结构（M14-104 接替顶部、M14-99 降级为前一任务）。
- M14-103 CI-only Compose 断言回归修复（test-only，零生产/compose/runner 改动、不 push；分支 `fix/m14-103-ci-smoke-tag-assertion`（独立 worktree `m14-103-ci-smoke-tag-assertion`，基于 main `0c750aa9eb6a87c92606867d8bd1b142cbb62976`（PR #189 merge = M14-102 合入，精确基点），单 local commit）：GitHub main API job `106986557842` 失败——`services/api/tests/test_rc_smoke_rehearsal.py::test_smoke_compose_render_fails_closed_without_tag_env` 断言 stderr 必含 `AIOS_RC_SMOKE_API_TAG`，但 CI 的 Docker Compose（2.337 时代）首个报错缺失变量为 `AIOS_RC_SMOKE_WEB_TAG`（本机 Compose v5.5.0 实证两变量都报、API 在前——本地恒过，故 CI-only）。fail-closed 行为本身正确（非零退出码成立），测试过度耦合 compose 报错顺序。窄修复：`returncode != 0` 断言原样保留（不弱化），stderr 断言放宽为「必点名 `AIOS_RC_SMOKE_API_TAG` 或 `AIOS_RC_SMOKE_WEB_TAG` 至少其一」。验证：焦点测试 1 passed + 全文件 `test_rc_smoke_rehearsal.py` **59 passed**（3.58s）+ ruff（test 文件）全绿 + py_compile + `git diff --check` 干净。同步更新 ROADMAP（M14-103 状态更新）与 PROJECT_STATUS 顶部任务结构（M14-103 接替顶部、M14-102 移为次席）。
- M14-102 监控自然窗口证据回填（docs-only，零生产触碰、零代码/测试/工作流改动、不 push；分支 `docs/m14-102-monitoring-natural-evidence`（独立 worktree `m14-102-monitoring-natural-evidence`，基于 main `3bb95a17898d3e4aea71570deee9d173945b5f80`（PR #188 merge = M14-101 合入，精确基点），单 local commit）：把 M14-101 合入（2026-09-23 06:45:08 +0800 = 2026-09-22T22:45:08Z）15 分钟后计划任务 `AIOS-Monitoring-Pipeline` 的第一次自然调度运行（2026-09-22T23:00:01Z，本地 07:00:01 GMT+8，PT15M :00 边界）回填为可审计仓库证据——**本切片未触发任何运行**（被动观测回填：工件 mtime 2026-09-23 07:00:04 +0800 与报告 ended_at 精确一致，由该轮自身写出；未运行/未查询/未修改计划任务）。canonical 工件（gitignored，只读核验不入库）`.verify/artifacts/m14-14-monitoring-pipeline/pipeline-20260922-230004.json`：**5871 bytes / SHA-256 `F913CEE7078DC308F7E77DB8954011FC865B7C94C3933981B107DFDCE01BFC04`**（wc -c + sha256sum 与 Python hashlib 双轨复核一致）；`overall_status=ok`，monitor ok/exit 0/**1.375s**（预算 480s）、history ok/exit 0/**1.263s**（预算 90s，未超时）、insights ok/exit 0/**0.208s**（预算 15s），lock acquired+released（23:00:01Z），全部步骤产物带 SHA-256 引用。接续判定：history 步回到 M14-79 正常轮量级（0.3–7.2s），M14-101 针对的 ~90s 冷缓存超时形态未再出现；报告 boundaries 含 M14-101 同轮 provenance 边界原文（该文本只存在于 M14-101 后的 `PIPELINE_BOUNDARIES`）+ 固定名产物以 SHA-256 引用（非 stale-preexisting-not-cited）+ PR #188 合并早于运行 15 分钟——该轮运行的是合入后管道代码；超时数值未放宽（history 仍 90s）。诚实边界：单轮 ok ≠ production readiness、不授权 cutover；`release_ready=false`/`production_ready=false` 不变，发布门状态不因本切片改变（long-soak:not-staged-required 口径不变）；生产仍运行 m14-70 镜像（current main 生产切换未另行完成则不变）；M14-101 本身未运行计划任务的历史事实保持（本切片是其合入后自然窗口观测，互补非改写）。验证：工件哈希/字节独立重算 + JSON 字段逐键断言全过；`git diff --check` 干净。证据 `docs/evidence/m14-102-monitoring-natural-evidence/README.md`（唯一入库证据文件），同步更新 ROADMAP（M14-102 状态更新）与 PROJECT_STATUS 顶部任务结构（M14-102 接替顶部、M14-101 移为次席）。
- M14-101 监控历史聚合性能修复 + 管道固定名产物同轮新鲜度（实现/文档切片，分支 `ops/m14-101-monitoring-history-performance`（独立 worktree `m14-101-monitoring-history-performance`，原基于 main `a583f918fba4ea6223b08afc275d909fefef152b`，后受控 rebase 到 main `df24125f131de64c8c8d4b5c675b228646b9ea8a`（PR #187 / M14-100 已合入；rebase 仅解决三台账 docs 冲突，代码零变更），单 local commit，不 push）：修复计划任务 `AIOS-Monitoring-Pipeline` LastTaskResult=1 背后的两处代码级根因（monitor ok、history 聚合 ~90.202s 超时；源 ~946 份 monitor JSON）——① `tools/ops/monitoring_history.py` 算法浪费消除：基线实现对每个候选文件重复 walk 同一祖先 symlink 检查链（每文件 ~17 次 stat × 946 ≈ 1.7 万次 stat 代理调用，~89% 纯冗余；冷缓存毫秒级/次即 ~90s——与生产超时定量吻合）；新增 `PathSafetyCache`（run 内单一缓存贯穿发现与写出，「已确认存在且非 symlink」的祖先不再重复 stat，逐文件祖先检查摊还 O(1)，`O(N·d)→O(N+d)`），fail-closed 语义逐项保留（缓存只记正向结论；不存在路径永不缓存；mkdir 后 TOCTOU 复查恒走无缓存完整检查；`symlink-target`/`symlink-in-path`/`symlink-source` 拒绝词汇与双层检查不变——既有 symlink 契约测试全数通过）；实测 N=946 stat 代理 17,044→~1,900（−89%）、ancestor_checks=8（与 N 无关）、N=1200 全程 0.172s（热缓存）；**零超时数值变更**（history 默认 90s 保持，修复针对根因而非放宽上限）。② `tools/ops/monitoring_pipeline.py` 固定名产物同轮新鲜度：基线实现 history/insights 步产物发现无 per-run 基线——超时/失败轮会把上轮遗留的 `history.jsonl` 等固定名文件列为该步 artifacts（带 SHA-256），报告无法证明该文件是失败轮产出（supervisor 观测确认的歧义）；修复为步骤前对每固定名采集 `(size, mtime_ns)` 指纹基线（`Fs` 注入点新增 `stat_fingerprint`），步骤后仅新建/指纹变化者带 SHA-256 引用，指纹未变者记 `stale-preexisting-not-cited`（sha=null，绝不引用为本轮产物），另有 `created-this-run`/`removed-this-run`/`symlink-not-hashed`/`baseline-unreadable-not-cited` 固定词汇——mtime 指纹可区分「重写产出逐字节相同内容」（history 零墙钟可复现，内容哈希不可区分）与「没写」；monitor 步差集基线语义不变；超时半写（已原子落盘一半）如实分列。新增确定性回归/性能契约测试 `test_m14_101_monitoring_history_performance.py` **16 passed**（1000+ 合成 monitor JSON 规模端到端/排序/malformed 拒绝/去重/冲突；N=300 vs N=900 操作计数断言 exists 调用次数完全相等且 ancestor 检查不随候选数重复；同轮 provenance 全场景含超时+预存旧产物零引用；零子进程/零网络/零 env/零墙钟）。验证：聚焦回归六件套（history/pipeline/insights/pipeline_task/m14-101/production_monitor）**652 passed**（10.15s）；ruff + py_compile + `git diff --check` 全绿。**诚实边界：真实 Windows 计划任务本切片未运行未触碰**（冷缓存推算为合成证据）；零生产触碰（容器/计划任务/DB/MinIO/语音/secrets/日志/代理零变更，canonical `.verify` 证据历史零接触）。证据 `docs/evidence/m14-101-monitoring-history-performance/README.md`（唯一入库证据文件），同步更新 ROADMAP（M14-101 状态更新）与 PROJECT_STATUS 顶部任务结构（M14-100 降级为前一任务）。
- M14-100 本地 LLM 冒烟超时与生成预算显式化（实现/测试/文档切片，分支 `ops/m14-100-local-llm-timeout-budget`（独立 worktree `m14-100-local-llm-timeout-budget`，基于 main `a583f918fba4ea6223b08afc275d909fefef152b`（PR #186 merge = M14-98 合入，本地全 SHA 复核一致），单 local commit，不 push）：把 M14-98 实证的 llm 冒烟失败边界修复为显式、可配、离线可测的契约面——**零 live provider/GPU 探测、零生产变更**。① `LlmGateway(timeout_seconds=…)`（>0 校验、bool 拒绝、与显式 transport 注入互斥）+ `Settings.llm_timeout_seconds`（env `LLM_TIMEOUT_SECONDS`，空串归一 None = gateway 既有默认 30s，cloud 语义零漂移；docker-compose.yml/rc-smoke/.env.example 同槽位 `AIOS_LLM_TIMEOUT_SECONDS:-` 空默认接线）+ main.py/build_llm_judge 装配全透传；② `HttpxTransport` 对 loopback URL（localhost/127.0.0.0/8/::1，`ipaddress.is_loopback` 判定）构造 client 强制 `trust_env=False`——Windows 系统代理环境变量不得劫持本机 LLM 请求（M14-98 attempt1 traceback 含 httpcore http_proxy 帧的根因），云端/内网 URL 保持 httpx 默认 trust_env（部署代理配置照常生效，语义零漂移）；③ httpx `TimeoutException`/`HTTPError` 统一映射 `LlmUnavailable`（此前 ReadTimeout 裸穿透 `except LlmUnavailable`；消息只含异常类型名与超时秒数，不含 URL/headers——api_key 绝不进异常文本，redaction 测试锁定）；④ `infra/smoke_llm.sh` 简单探针有界输出预算默认 256（`LLM_SMOKE_MAX_TOKENS` 可覆写；2048 已实证在饱和 GPU 上生成 >30s（M14-98）、32 级小预算有 thinking-only 空 content 风险（M14-71 教训）——256 为未实测折中，真实重跑切片可按实测调整），rubric judge 探针不传 max_tokens 保持 gateway 生产默认 1024（冒烟不改变生产 chat 语义）；两探针透传 `LLM_TIMEOUT_SECONDS` 且构造包 `except ValueError` 干净 FAIL（bash 侧只拦非数字形态，>0 值语义由 gateway 构造校验兜底）。API 契约决策：留在 OpenAI 兼容 `/v1` + 既有 `max_tokens` 字段——预算已被本地端点实证消费（max_tokens=8 探针 200/6.4s）；未实证的 reasoning 控制字段不进 payload（M14-71 options.num_ctx「Ollama /v1 不可靠消费」教训），native `/api/chat` think 适配器留待带 live 验证的后续切片。验证：新契约套件 `services/api/tests/test_llm_gateway_timeout_budget.py` **27 passed**（超时构造校验/互斥、默认构造零参数（30s 零漂移）、显式超时传播 gateway→transport→httpx.Client、settings 空串归一与非法值拒绝、装配透传、max_tokens 预算序列化、loopback 四形态强制 trust_env=False、云端三形态保持默认、ReadTimeout/ConnectError/非 JSON/HTTP 500 → LlmUnavailable、全失败形态 api_key 不泄漏——全部 fake transport/monkeypatched httpx.Client/本地 Response，零网络零 GPU）+ 脚本契约 `test_smoke_llm_script.py` 7 passed + gateway/provider-smoke/config/compose/rc-smoke 聚焦回归全绿 + 全量离线套件 **4211 passed / 33 skipped** + ruff（services/api）全绿 + py_compile（gateway/rubric_judge/config/main + 三测试文件）+ `bash -n infra/smoke_llm.sh` + `git diff --check` 干净；M14-96 生产文件 pin（docker-compose.yml）按机制**显式更新**（新增空默认槽位，生产渲染零漂移；另两文件 pin 未动）。证据 `docs/evidence/m14-100-local-llm-timeout-budget/README.md`（设计/M14-98 事实基础/API 契约依据/测试矩阵/边界全录）。**边界：本切片未重跑任何 live LLM/provider/GPU 探测——llm provider-smoke 步在当前机器拓扑下仍为未验证状态**，真实重跑（GPU 空闲窗口 + 运维选定 `LLM_TIMEOUT_SECONDS`/`LLM_SMOKE_MAX_TOKENS`）与（若仍有界预算不足）reasoning 控制评估是后续运维/切片动作（M14-98 §4 纪律不变）。
- M14-99 Harmony 登录回归（实现/文档切片，分支 `harmony/m14-99-post-login-regression`（独立 worktree `m14-99-harmony-post-login-regression`，原基于 main `841b36f`（PR #185 merge = M14-95 合入，精确基点），后受控 rebase 到 main `0982c24`（PR #190 / M14-103 已合入；rebase 仅解决三台账 docs 冲突，代码零变更），单 local commit，不 push）：① `tools/harmony_release/auth_smoke.py` 新增 `_poll_home_zones_settled`（有界轮询布局 dump，判定 Home 六区是否加载完成，post-login 回归路径下防止持续 LOADING 状态误判）；② `tests/harmony_release/test_auth_smoke.py` 新增 6 个测试（4 个 `_poll_home_zones_settled` 场景 + 2 个默认工厂 wire mock 用例，49 → 55）。Harmony 模拟器 `127.0.0.1:5555` 真实执行：HAP 533946 bytes SHA256 `91596B12DA6871C41B8581B7B3D6D51549B352585B701DFB9C99FFA67701C21F`（未签名）；12 步 = 11 ok + 0 failure + 1 not_run（唯一 `auth_off_local`/`auth_phase_skip`）；warnings=0、request_failures=0、mutation=true、cleanup=true；launcher status=executed；宿主后端 OS 动态 loopback 端口 57250（事实，非秘密）、设备侧 `http://10.0.2.2:57250/`；首次 launcher 尝试 `server_start_failed` → 重跑成功。证据 SHA256 锚定 `auth_smoke_launcher.json` `801f62ec9e3035aadca3058a6e35d6e8b3bc33b65a3d6f53404096476902d518`（6065 bytes）与 `auth_smoke_on.json` `4ed6c7248fdb5555a6df8def1235c738269ac565dc269adcad8092d444e1ad0c`（5294 bytes）（原始证据 gitignored）。验证：`test_auth_smoke.py` **55 passed**、`test_auth_smoke_launcher.py` **20 passed**、py_compile/ruff（F,E9,W605）/`git diff --check` 全绿。诚实边界：未签名 HAP；Harmony 模拟器 `127.0.0.1:5555`（非真机、未触碰 Android 真机）；零生产容器/DB/MinIO 接触；`production_ready=false` 不变。证据 `docs/evidence/m14-99-harmony-post-login-regression/README.md`（唯一入库证据文件），同步更新 ROADMAP（M14-99 状态更新）与 PROJECT_STATUS 顶部任务结构（M14-95 降级为前一任务）。
- M14-98 current-main provider-smoke 门证据刷新（实现/文档切片，分支 `ops/m14-98-current-provider-smoke`（独立 worktree `m14-98-current-provider-smoke`，基于 main `841b36f48378108a1dd51d39896922ab58c1eb82`（PR #185 merge = M14-95 合入，精确基点，fetch 后 origin/main 全 SHA 复核一致），单 local commit，不 push）：对 current main 重新真实执行易失 provider-smoke 三件套；绝不复用 M14-88 JSON 冒充当前、绝不手改 gate JSON、绝不合成 pass；零生产触碰（容器/计划任务/DB/MinIO/语音/secrets/代理生命周期零变更，对既有端点只读使用）。环境：worktree 从零 uv venv CPython 3.12.14 + api/dev requirements，canonical `.venv` 零触碰；执行窗口 2026-09-22T16:54:20Z–17:07:08Z（本地 2026-09-23 00:54–01:07 GMT+8），窗口内端点预检全绿（SearXNG/FunASR/CosyVoice/Ollama alias/7892/ASR 样例）。真实结果：**search PASS**（exit 0，6449ms，results=5，authorities=community——当前真实返回，非 M14-88 旧证据）；**local-voice PASS**（exit 0，97934ms，ASR local-funasr 5102ms/transcript 42 bytes，TTS local-cosyvoice 92410ms/218924 bytes RIFF WAV，`asr=PASS tts=PASS`）；**llm 两跑真实 FAIL**（exit 1，32402ms/30506ms，`httpx.ReadTimeout`）：attempt1 模型冷加载 >300s（16GB GPU 与语音/训练/VMware 进程共存争抢）+ gateway 默认 30s 超时 + 当次 shell NO_PROXY 参数展开传递异常（traceback 含代理帧，留档）；attempt2 字面量 NO_PROXY 直连（代理帧消失）且模型已驻留 VRAM 后仍超时——thinking 模型 max_tokens=2048 在 GPU 100% 争抢下生成 >30s（warm 旁证：max_tokens=8 直连 200/6.4s）。判定为**本地资源/超时边界**（非 provider 不可用、非工具/脚本缺陷、非代理阻断），未重启任何进程（服务不可用是 blocker 不是重启理由）；吞吐多档测量被中止未完成（如实记录）。**provider-smoke-aggregate 未运行**（链未全 pass 按纪律停止；无 provider-smoke.json），provider-smoke 门本轮未通过；本切片不刷新 ci-main/release-check、不重新聚合 cockpit，`release_ready=false`/`production_ready=false` 不变，发布审批 human-only。验证：聚焦契约六件套（provider_smoke_evidence/release_readiness/searxng_local_provider/smoke_search/smoke_voice_local/provision_ollama_model）**235 passed**（4.61s，全部离线不依赖 live provider）；ruff（services/api）全绿（零 Python 变更基线复核，无 py_compile 触及范围）；`git diff --check` 干净。证据 worktree `.verify/artifacts/m14-98-current-provider-smoke/` 13 文件 sha256 锚定（4 个工具生成 JSON 含 2 份 llm 失败证据 + stdout/window 留档 + 脱敏诊断/预检记录），README `docs/evidence/m14-98-current-provider-smoke/README.md`（唯一入库证据文件），同步更新 ROADMAP（M14-98 状态更新）与 PROJECT_STATUS 顶部任务结构（M14-95 降级为前一任务）。
- M14-97 current-main 代码绑定门证据刷新 + evidence-cockpit 聚合（实现/文档切片，分支 `ops/m14-97-current-main-release-evidence`（独立 worktree `m14-97-current-main-release-evidence`，基于 main `b374aa5227aafbbbc94282fcb948dcf60223602a`（PR #183 merge = M14-96 RC 彩排冒烟合入，精确基点，fetch 后 origin/main 复核一致），单 local commit，不 push）：对 current main `b374aa5` 只刷新**代码绑定门**（ci-main/release-check）并以 M14-91 evidence-cockpit 重新聚合发布证据；沿用 M14-94/M14-92 证据契约/流程，绝不手改 gate JSON、不合成 pass、不复制 M14-94 产物（CI run/隔离环境/release-check 运行全部本轮新执行）、不搬运旧生产状态证据冒充新执行；零生产触碰（零容器/计划任务/DB/MinIO/语音/secrets/soak 历史/审批，零部署，零 VPN/代理状态操作；唯一网络访问=GitHub 只读 `gh api` + fetch（经宿主已在跑的 sing-box 回环端口以 shell 环境变量借用）+ worktree 从零包安装）。基点增量（001af38→b374aa5，4 commits/9 文件 +2847/−1）：PR #182 M14-94 证据（docs）+ PR #183 M14-96 RC 彩排冒烟（**真实代码**：rc_smoke_rehearsal.py +957/tests +1126/compose.rc-smoke.yml +154）——services/api 测试集 +59，代码绑定门必须真实重新执行。刷新（canonical `.verify/artifacts/m14-97-current-main-release-evidence/` 6 文件 sha256 锚定）：① **ci-main** `gh api`（runs?head_sha=b374aa5… + runs/35738367558/jobs，raw 归档）命中真实 push/main run **35738367558**（该 SHA 唯一 run，run_number 486；created 2026-09-22T14:09:40Z，conclusion=success，**5/5 jobs success**——API/Docker/Release tools/Android/Web，job 名集合精确断言），按 `_eval_ci_main` 契约由断言脚本（失败即非零退出不产出，ruff+py_compile 通过）从 raw 事实程序化派生（1123 bytes，未复用 M14-94 run 35719771321）；② **release-check** 从零重建环境（uv venv CPython 3.12.14 + npm ci 411 packages）新工作区跑 `release-check-isolated` full——运行前前置核验执行树 `git rev-parse HEAD`==b374aa5 且 porcelain 为空（declared-head 诚实性前提），**all_green=true 10/10 pass**（pytest **4158 passed/33 skipped** in 261.05s，较 M14-94 的 4099 恰 +59=PR #183 新增 rc-smoke 测试的预期对账；migration head==0027_audit_chain；backup/voice(17324 bytes)/license/e2e(5 步 3301 ms) 全过），产物逐字节复制改名（byte-identical=True）；③ **evidence-cockpit 聚合**（docs 编辑前、HEAD 仍为干净 b374aa5 时运行；canonical 源路径逐一取自 M14-91/M14-94 staged-inventory 登记，staging 前 7 个既有源文件 sha256 与登记值逐一 MATCH）：staged 本切片新 ci-main/release-check + 既有 M14-83/85/87/88 canonical 六门 + anchor companion，`--gate-declared-head release-check=b374aa5`（执行树核验成立）——**pass=8/pending=0/blocked=0/missing=3/malformed=0/tampered=0**，ci-main（embedded）/release-check（flag）stale=**current**，**blockers 仅剩 `long-soak:not-staged-required`**，`release_ready=false`/`production_ready=false`/cockpit_ready=false、**exit 1 如实**（不以任何方式强制 exit 0）；staged 9 文件外部复核 **9/9 IDENTICAL**。验证：cockpit 三件套 **145 passed**（3.02s）+ release-check 三件套 **137 passed, 1 warning**（3.09s）；canonical 五文件 json.load 通过 + staged/canonical 哈希一致性复核；`git diff --check` 干净（docs-only）。诚实边界：long-soak 24h 审计未发生（M14-79 权威锚最早审计 2026-09-22T15:00:01Z 未届满，cockpit 生成于 14:39:55Z 早于该时点约 20 分钟；已合入的 M14-93 runner 到期后对真实 history 的执行是后续运维动作，本切片零 soak 接触）；release-approval human-only 从未发生；production-state 六门为各切片时点快照呈现不 block（效力判断留 supervisor + 声明通道；provider-smoke 易失性如 M14-88 记录）；turn-tls optional；生产仍运行 m14-70 镜像；M14-96 RC 彩排冒烟已随基点合入（CI/release-check 覆盖其合入后状态，镜像构建/起栈结论以 M14-96 canonical 为准）；代码绑定门只对执行时点树成立、main 再前移即再 stale。证据 `docs/evidence/m14-97-current-main-release-evidence/README.md`（唯一入库证据文件），同步更新 ROADMAP（M14-97 状态更新）与 PROJECT_STATUS 顶部任务结构（M14-96 降级为前一任务）。
- M14-96 RC 本地彩排冒烟（实现/文档切片，分支 `ops/m14-96-release-candidate-smoke`（独立 worktree `m14-96-release-candidate-smoke`，基于 main `c9de72214fbe07f41f5d6706e1c72ccb7e60cac3`（PR #182 merge = M14-94 证据合入，精确基点），单 local commit，不 push）：与运行中生产栈（`aios-m14-03-production-rehearsal`）并存的隔离 RC 彩排机制 + 一次真实执行（**结论 build-failed:api——诚实失败**）。新增 ① `infra/docker-compose.rc-smoke.yml`：任务自有 compose（name `aios-m14-96-rc-smoke`，恰五服务 pg/redis/minio/api/web，零 build 段 + 全服务 `pull_policy: never`，api/web tag 必填变量注入（缺 env 即渲染失败），数据面零宿主端口、边缘面仅 127.0.0.1:18096/13096（与生产 compose 端口全集零交集，契约测试静态断言），零 restart、卷仅项目级、api environment 逐键复制生产 compose（唯一差异 CORS 指向 13096），默认 no-op（生产 compose/RC 构建器/冒烟脚本零引用，测试断言；不用 overlay 的原因：compose ports 合并为拼接、无法摘除生产硬编码端口）；② `tools/ops/rc_smoke_rehearsal.py`：M14-93 同款单文件纯标准库 fail-closed runner（子进程/HTTP/bind/时钟注入可测）——前置校验（HEAD==--base-sha、porcelain 脏文件必须在镜像构建输入面之外、项目零残留、唯一 tag `aios/{api,web}:m14-96-rc-smoke-<HEAD>` 不存在（绝不覆盖 v0.1.0/生产 tag）、infra 镜像在库绝不 pull、端口 bind 预检、compose config 渲染精确）→ 唯一 tag 构建（Web build-arg 指向冒烟 API）→ 隔离 up（env 全量剥离宿主 AIOS_*、只注入纯 tag 后缀）→ 五服务健康轮询 → docker port loopback 独占证明 → 八项 loopback 探针（/health、version==VERSION、auth_enabled、匿名 /papers 401、匿名 /resources/upload 401（既有 require_user 契约）、Web / 与 /login、CORS 回显）→ 恒拆本项目（down --volumes）+ 残留复核 → 前后全机 ps/volume/network/compose-ls 快照等价证明（零外部漂移即失败）→ 证据 + SHA256SUMS；运行期 assert_safe_argv 白名单护栏（compose 恒 -f 冒烟文件 + -p 项目名，stop/rm/push/system 等动词拒绝）；退出码 0/1 refused/2 failed/3 用法。真实执行（2026-09-22T13:46:06–10Z，canonical gitignored `.verify/artifacts/m14-96-release-candidate-smoke/` 7 文件 + SHA256SUMS）：前置校验全绿（HEAD==c9de722、porcelain 恰 3 个 tooling 新文件且全部在镜像构建输入面外=build_inputs_clean、真实 docker compose config 渲染通过、全机 before 快照（生产 7 容器 healthy Up 33h））、构建在 `FROM python:3.12-slim` metadata 解析失败——本机 daemon registry mirror（daocloud）经静态系统代理 127.0.0.1:7892（当时无监听）不可达，且本地镜像库无 python/node 基镜像（只读核查）→ 离线构建不成立；按 supervisor 纠正边界（禁启停 VPN/代理/daemon）诚实停止，不再重试。fail-closed 按设计生效：compose 从未 up、零容器/零卷创建（复核项目 label 0）、无清理面、生产零触碰；执行暴露并已修复真实缺陷（env 注入完整 ref 造成 compose 镜像名双重前缀——修复为纯 tag 后缀 + 回归测试锁定；栈未起零影响）。零生产触碰（未停/未启/未改任何生产容器/卷/服务/计划任务/语音/代理/daemon；未读 env.production-recovery 或任何 secret；不推仓库/不打 tag/不发 Release）；`release_ready=false`/`production_ready=false` 不变，发布审批 human-only。验证：聚焦契约 **59 passed**（compose 静态 15 + 真实渲染 3 + 生产字节级 pin/语义回归 5 + runner 36）+ 邻域回归 **176 passed, 3 skipped**（release_candidate/release_check_isolated/compose_profiles/compose_restart_policy 零回归）+ `ruff check services/api tools/ops/rc_smoke_rehearsal.py` 全绿 + py_compile + `git diff --check` 干净。生产面三文件（docker-compose.yml/build_release_candidate.sh/smoke_docker.sh）LF 归一化字节级 sha256 pin 到基点 c9de722 blob（任何改动击穿 pin）。诚实边界：起栈/健康/探针/拆栈证明未发生（构建失败是前置）；运行时生产并存未被执行证明（静态契约+快照+零容器事实支撑）；VPN 事件披露（纠正前误启 vpn-manager 拉起 sing-box 7892 监听，纠正后零 VPN 操作，Stop 钩子兜底）。证据 `docs/evidence/m14-96-release-candidate-smoke/README.md`（唯一入库证据文件），同步更新 ROADMAP（M14-96 状态更新）、PROJECT_STATUS 顶部任务结构（M14-94 降级为前一任务）与 tools/ops/README.md 工具注册。
- M14-95 Harmony 真实认证冒烟（实现/文档切片，分支 `harmony/m14-95-real-auth-smoke`（独立 worktree `m14-95-harmony-real-auth-smoke`，真实执行/代码基点 = main `001af38e8786c9578076143351978b96d0332874`（PR #181 merge = M14-89 合入）；单 local commit 后受控 rebase 至 current origin/main `c0610e9e2ed13864a0bd00df2e213ab13b4830d8`（PR #184 merge = M14-97 合入）——rebase 仅解三台账 docs 冲突零代码变更，不 push）：把 M14-89 认证会话冒烟的认证面对象从 mock 服务器升级为**仓库真实 FastAPI 认证后端**——① 新模块 `services/api/app/ops/auth_smoke_server.py`（`AuthSmokeServer`：直接复用 `create_app()`（M9-01/M9-04/M9-06 门禁 + M10-03 cookie 行为）零重复造认证，隔离 SQLite 文件库不碰主库，`bind(0)` OS 分配任务自有 loopback 端口绝不写死，种子合成用户走**真实 bcrypt 登录路径**，受保护 `GET /api/v1/smoke/protected` 证明业务门禁真实生效，AUTH_SECRET 显式提供且 ≥32 字节否则拒绝启动，全输出对 secret/口令/token 脱敏，冷重启=同库+同 secret 新进程）；② 新工具 `tools/harmony_release/auth_smoke_launcher.py`（默认 **plan-only 零副作用**（不执行时 server 工厂从不调用、不触 sys.path），`--execute` 才起后端并把动态 base 注入冒烟，`finally` 只停自有后端，报告永不携带口令/令牌/secret/绝对私有路径（db_path→`<task-work-dir>`），直接脚本导入回退 + `--help` 零副作用）；③ M14-89 工具增强 `device_api_base()`（从已验证 loopback `--api-base` 动态端口派生设备侧 10.0.2.2 URL，fail-closed 拒绝一切未验证形态，Settings 输入/断言改用派生值）。轮次史（全部真实）：B3 失败——相对 db_path 在宿主种子 cwd 与 uvicorn 子进程 cwd 间漂移致登录 401（遗留 `services/api/m14-95-auth-smoke.db` gitignored 未入库）；B4 修复相对 db_path 解析到 work_dir 下；B5 复跑仍失败——work_dir 本身可为相对路径仍漂移（证据 `server_start_failed`/RuntimeError）；B6 修复——work_dir 构造时 `Path.resolve()` 绝对化 + sqlite URL 保持 `Path.as_posix()` + launcher 直接脚本导入回退 + 零副作用 `--help`；**B7 真实 Harmony 模拟器复跑通过**——exit 0，**12 步 = 11 ok + 1 not_run**（唯一 `auth_off_local`/`auth_phase_skip`），install/start/settings/home/wrong-password/login/cold-restart/logout/background/uninstall 全 ok，宿主契约 7/7 matched（**`login_200_token` 200 usable_token=True token_type_bearer=True**），warnings=0、request_failures=0、mutation/cleanup=true；后端 127.0.0.1:52439（OS 动态端口）设备侧派生 `http://10.0.2.2:52439/`；HAP 533946 bytes SHA256 `A8348FDEF303A63F95F4C380F32F016B6F6F4E047624A3FB5736BBB5893F78BB`（未签名）；证据 SHA256 锚定 `auth_smoke_launcher.json` `6E9B300FC688D7649643155ABB4ED14ADFABB8C1CB65823122572F6C34F1B166`（5658 bytes）与 `auth_smoke_on.json` `1E87FA99AAA08BFDBEF155570F9013629CAE0B1B449B0461A8B8E1E814E22818`（4573 bytes）；server log 0 字节如实记录；布局证据=摘要哈希+节点数（content_recorded=false，无截图不虚构）。边界：突变仅限目标 HAP 且收尾已卸载，Android 真机 EYFBB22923201473 未触碰，模拟器与生产服务未重启/停止/触碰；真实后端≠生产后端（loopback 一次性隔离 SQLite+合成凭据）；未签名 HAP 不构成发布授权；`production_ready=false` 不变。验证（canonical venv）：API 聚焦 **24 passed**、launcher 聚焦 **20 passed**、`test_auth_smoke.py` **49 passed**（基线 34+15 新参数化项）；py_compile/ruff（F,E9,W605）/`git diff --check` 全绿（rebase 后复跑同绿）。证据 `docs/evidence/m14-95-harmony-real-auth-smoke/README.md`（唯一入库证据文件），同步更新 ROADMAP（M14-95 状态更新）与 PROJECT_STATUS 顶部任务结构（前一任务降级）。
- M14-94 current-main 代码绑定门证据刷新 + evidence-cockpit 聚合（实现/文档切片，分支 `ops/m14-94-current-main-release-evidence`（独立 worktree `m14-94-current-main-release-evidence`，基于 main `001af38e8786c9578076143351978b96d0332874`（PR #181 merge = M14-89 auth session 合入，精确基点，fetch 后 origin/main 复核一致），单 local commit，不 push）：对 current main `001af38` 只刷新**代码绑定门**（ci-main/release-check）并以 M14-91 evidence-cockpit 重新聚合发布证据；沿用 M14-92/M14-90 证据契约/流程，绝不手改 gate JSON、不合成 pass、不复制 M14-92 产物（CI run/隔离环境/release-check 运行全部本轮新执行）、不搬运旧生产状态证据冒充新执行；零生产触碰（零容器/计划任务/DB/MinIO/语音/secrets/soak 历史/审批，零部署；唯一网络访问=GitHub 只读 `gh api` + fetch + worktree 从零包安装）。基点增量（ddec7df→001af38，6 commits/18 文件 +5529/−43）：PR #179 M14-92 证据（docs）+ PR #180 M14-93 runner（**真实代码**：long_soak_release_window.py +554/tests +686）+ PR #181 M14-89 harmony auth session（**真实代码**：AuthPane/AuthSession/TokenVault + auth_smoke.py +1925/harmony_mock +465/test_auth_smoke +520）——services/api 测试集 +45，代码绑定门必须真实重新执行。刷新（canonical `.verify/artifacts/m14-94-current-main-release-evidence/` 6 文件 sha256 锚定）：① **ci-main** `gh api`（runs?head_sha=001af38… + runs/35719771321/jobs，raw 归档）命中真实 push/main run **35719771321**（该 SHA 唯一 run，run_number 482；created 2026-09-22T11:08:11Z，conclusion=success，**5/5 jobs success**——API/Docker/Release tools/Android/Web，job 名集合精确断言），按 `_eval_ci_main` 契约由断言脚本（失败即非零退出不产出，ruff+py_compile 通过）从 raw 事实程序化派生（1120 bytes，未复用 M14-92 run 35670971994）；② **release-check** 从零重建环境（uv venv CPython 3.12.14 + npm ci 411 packages）新工作区跑 `release-check-isolated` full——运行前前置核验执行树 `git rev-parse HEAD`==001af38 且 porcelain 为空（declared-head 诚实性前提），**all_green=true 10/10 pass**（pytest **4099 passed/33 skipped** in 238.33s，较 M14-92 的 4054 恰 +45=PR #180 新增 soak-window runner 测试的预期对账；migration head==0027_audit_chain；backup/voice(17324 bytes)/license/e2e(5 步 1179 ms) 全过），产物逐字节复制改名（byte-identical=True）；③ **evidence-cockpit 聚合**（docs 编辑前、HEAD 仍为干净 001af38 时运行；canonical 源路径逐一取自 M14-91 README/staged-inventory/cockpit-smoke 登记，staging 前 7 个既有源文件 sha256 与 M14-91 登记值逐一 MATCH）：staged 本切片新 ci-main/release-check + 既有 M14-83/85/87/88 canonical 六门 + anchor companion，`--gate-declared-head release-check=001af38`（执行树核验成立）——**pass=8/pending=0/blocked=0/missing=3/malformed=0/tampered=0**，ci-main（embedded）/release-check（flag）stale=**current**，**blockers 仅剩 `long-soak:not-staged-required`**，`release_ready=false`/`production_ready=false`/cockpit_ready=false、**exit 1 如实**（不以任何方式强制 exit 0）；staged 9 文件外部复核 **9/9 IDENTICAL**。验证：cockpit 三件套 **145 passed**（1.44s）+ release-check 三件套 **137 passed, 1 warning**（3.22s）；canonical 六文件 json.load 通过 + staged/canonical 哈希一致性复核；`git diff --check` 干净（docs-only）。诚实边界：long-soak 24h 审计未发生（M14-79 权威锚最早审计 2026-09-22T15:00:01Z 未届满，cockpit 生成于 11:30Z 早于该时点；已合入的 M14-93 runner 到期后对真实 history 的执行是后续运维动作，本切片零 soak 接触）；release-approval human-only 从未发生；production-state 六门为各切片时点快照呈现不 block（效力判断留 supervisor + 声明通道；provider-smoke 易失性如 M14-88 记录）；turn-tls optional；生产仍运行 m14-70 镜像；代码绑定门只对执行时点树成立、main 再前移即再 stale。证据 `docs/evidence/m14-94-current-main-release-evidence/README.md`（唯一入库证据文件），同步更新 ROADMAP（M14-94 状态更新）与 PROJECT_STATUS 顶部任务结构（M14-93 降级为前一任务）。
- M14-93 长稳到期审计/导出 runner（实现/文档切片，分支 `ops/m14-93-long-soak-window-runner`（独立 worktree `m14-93-long-soak-window-runner`，基于 main `0bfd560`（PR #179 merge = M14-92 证据合入，精确基点），单 local commit（含 supervisor correction R2 amend），不 push）：新工具 `tools/ops/long_soak_release_window.py` + 契约测试 `services/api/tests/test_long_soak_release_window.py`（45 项）——把 M14-79 权威锚定窗口到期后的「重跑 soak 审计 + 逐字节导出 long-soak 门证据」从人工命令拼装固化为单一 fail-closed 仓库工具：① 锚定记录严格校验（九键全集/schema_version/tool/follow_up_audit_tool 逐字匹配、window_minutes 必须等于审计策略窗口 1440、earliest_audit_collected_at 必须恰等于锚点+窗口、generated_at==锚点零墙钟产锚不变式、precondition 取值域（tail_non_ok_count==0——锚只可能产自 open 门）、boundaries 与产锚工具逐字一致——手改锚提前到期或篡改前置即拒绝）；② 到期判定零墙钟（最新历史样本对比 earliest_audit_collected_at，绝不读系统钟；未到期固定词汇 not-due 拒绝=零审计零证据，exit 1；样本早于锚点本身=history-before-anchor 拒绝）；③ 审计语义零重复实现（路径解析/逐行严格解析/全局校验/留存/分类全部直接调用既有 soak_stability_audit 函数，策略固定 release-readiness 接受口径 1440/15/20/500 且不暴露策略参数）；④ 导出纪律（pending 拒绝导出 exit 2；只有 pass/blocked 把 soak-audit-report.json **逐字节复制**为 `evidence/long-soak.json`——utf-8 往返预检 + 写后重读复核 + 双 sha256 必须相等 + 审计输入哈希后置断言，绝不改写/重序列化门证据；blocked 照常导出诚实 blocked 证据 exit 3；pass exit 0）；⑤ 输出仅安全元数据，CLI stdout 与 argparse help 同纪律（R2：help 只作通用输入描述、绝不插值 DEFAULT_* 绝对路径值，stdout 只打印文件名/状态/时间戳/固定词汇原因、绝不回显 args 路径——默认路径行为不变、默认值仍注册并被测试断言）、全新输出目录强制（已存在/symlink 拒绝）、零子进程/零网络/零计划任务/零 env 读取/零生产触碰、生成时间戳取自最新样本（同输入重跑逐字节相同）。测试锚定记录 fixture 由真实 `soak_window_gate --anchor` 在合成历史上产出；覆盖四态/not-due/篡改锚/损坏写入 read-back 拒绝/历史拒绝面/输出目录护栏/零墙钟重跑一致/隐私标记不泄漏/CLI 默认值/R2 回归（成功与拒绝路径 CLI stdout+stderr 及 parser help 逐字扫描：无盘符/绝对路径形态、无 DEFAULT_* 插值、无 REPO_ROOT）。验证：聚焦 **45 passed**（0.96s）+ 邻域（test_soak_window_gate/test_soak_stability_audit/test_release_readiness）**157 passed** 零回归（合计 202）；py_compile/ruff（工具与测试双绿）/`git diff --check` 干净。诚实边界：本 runner 不使 long-soak 通过（blocked 导出的就是 blocked 证据）；真实 24h 审计未发生（全部验证基于合成 fixture，M14-79 锚 2026-09-22T15:00:01Z 到期后的真实执行是后续运维动作）；`release_ready=false`/`production_ready=false` 不变；发布审批 human-only。证据 `docs/evidence/m14-93-long-soak-window-runner/README.md`（唯一入库证据文件），同步更新 ROADMAP（M14-93 状态更新）与 PROJECT_STATUS 顶部任务结构（M14-92 降级为前一任务）。
- M14-92 current-main 代码绑定门证据刷新 + evidence-cockpit 聚合（实现/文档切片，分支 `ops/m14-92-current-main-code-evidence`（独立 worktree，基于 main `ddec7df463d2ae7d751e82a0b4fd319c1439c391`（PR #178 merge，精确基点，fetch 后 origin/main 复核一致），单 local commit，不 push）：对新 main 只刷新**代码绑定门**（ci-main/release-check），并以新合入的 M14-91 evidence-cockpit 首次作为 current 刷新聚合器重新汇总发布证据；绝不手改 gate JSON、不合成结果、不复制 M14-90 产物（CI run/隔离环境/release-check 运行全部本轮新执行）、不搬运旧生产状态证据冒充新执行；零生产触碰（零容器/计划任务/DB/MinIO/语音/secrets/soak/审批，零部署；唯一网络访问=GitHub 只读 `gh api` + fetch + worktree 从零包安装）。基点增量（7cca73f→ddec7df，5 commits/8 文件 +1923）：PR #177 M14-90 证据（纯 docs）+ PR #178 M14-91 cockpit（**真实运行时改动**：evidence_cockpit.py +507/cli.py +155/tests +723）。刷新（canonical `.verify/artifacts/m14-92-current-main-code-evidence/` 6 文件 sha256 锚定）：① **ci-main** `gh api`（runs?head_sha=ddec7df… + runs/35670971994/jobs，raw 归档）命中真实 push/main run **35670971994**（该 SHA 唯一 run；created 2026-09-22T00:12:27Z，conclusion=success，**5/5 jobs success**——API/Docker/Release tools/Android/Web），按 `_eval_ci_main` 契约由断言脚本（失败即非零退出不产出，ruff+py_compile 通过）从 raw 事实程序化派生，未复用 M14-90 run 35642190403；② **release-check** 从零重建环境（uv venv CPython 3.12.14 + npm ci 411 packages）新工作区跑 `release-check-isolated` full——运行前前置核验执行树 `git rev-parse HEAD`==ddec7df 且 porcelain 为空（declared-head 诚实性前提），**all_green=true 10/10 pass**（pytest **4054 passed/33 skipped** in 238.32s，较 M14-90 的 4024 恰 +30=PR #178 新增 cockpit 测试的预期对账；migration head==0027_audit_chain；backup/voice(17324 bytes)/license/e2e(5 步 1259 ms) 全过），产物逐字节复制改名（byte-identical=True）；③ **evidence-cockpit 聚合**（docs 编辑前、HEAD 仍为干净 ddec7df 时运行；canonical 源路径逐一取自 M14-91 README/staged-inventory/cockpit-smoke 登记，staging 前 7 个既有源文件 sha256 与 M14-91 登记值逐一 MATCH）：staged 本切片新 ci-main/release-check + 既有 M14-83/85/87/88 canonical 六门 + anchor companion，`--gate-declared-head release-check=ddec7df`（执行树核验成立）——**pass=8/missing=3/blocked=0/malformed=0/tampered=0**，ci-main/release-check stale=**current**（M14-91 冒烟的两项 stale blocker 消失），**blockers 仅剩 `long-soak:not-staged-required`**，`release_ready=false`/`production_ready=false`/cockpit_ready=false、**exit 1 如实**（不以任何方式强制 exit 0）；staged 9 文件外部复核 **9/9 IDENTICAL**。验证：cockpit 三件套 **145 passed**（1.59s）+ release-check 三件套 **137 passed, 1 warning**（2.64s）；canonical 六文件 json.load 通过；`git diff --check` 干净（docs-only）。诚实边界：long-soak 24h 审计未发生（M14-79 权威锚最早审计 2026-09-22T15:00:01Z 未届满，cockpit 生成于 00:3xZ 早于该时点）；release-approval human-only 从未发生；production-state 六门为各切片时点快照呈现不 block（效力判断留 supervisor + 声明通道）；turn-tls optional；生产仍运行 m14-70 镜像；M14-89 无 PR 未合入不预判；代码绑定门只对执行时点树成立、main 再前移即再 stale。证据 `docs/evidence/m14-92-current-main-code-evidence/README.md`（唯一入库证据文件），同步更新 ROADMAP（M14-92 状态更新）与 PROJECT_STATUS 顶部任务结构（M14-91 降级为前一任务）。
- M14-89 Harmony 认证会话闭环（实现/文档切片，worktree `m14-89-harmony-auth-session`，基于 main `5ff1e68`（PR #174 merge），单 local commit，不 push）：新增认证会话 UI 冒烟工具 `tools/harmony_release/auth_smoke.py`（计划/确认两态、`--confirm-mutation` 才触设备、凭据/令牌永不入档、fail-closed 契约继承 device_smoke/backend_smoke）+ mock 认证服务 `--auth` 模式（登录/门禁/401 契约 + 契约测试 79/79）+ 应用侧 AuthPane/AuthSession/TokenVault（安全存储会话恢复/登出）。验证：android mock pytest 36 passed；全量 `tests/harmony_release` 通过；compileall/ruff（F,E9,W605）通过；release 构建 exit 0 → unsigned HAP 219684 bytes SHA256 `D1FB2C30…EFC1`；真实 auth-on 冒烟（emulator 127.0.0.1:5555 + 本机 mock 8765）两轮全绿——R13（ok=11/12）与 R14d 新 HAP 复跑（exit 0；total=12，ok=11，failure=0，not_run=1（唯一 auth_off_local/auth_phase_skip）；warnings=0；request_failures=0；mutation_performed=true；cleanup_attempted=true，HAP 哈希与 R14b 产物一致）。诚实边界：未签名 HAP（未触发 sign_hap 回退、零签名材料接触）；认证针对 mock 合成凭据（非生产认证）；production_ready=false，不声明 Harmony 生产就绪；零生产容器/DB/MinIO/语音/secret 接触。证据 docs/evidence/m14-89-harmony-auth-session/README.md（唯一入库证据文件），同步更新 ROADMAP（M14-89 状态更新）与 PROJECT_STATUS 顶部任务结构（M14-84 降级为前一任务）。
- M14-84 Harmony 模拟器真实 API 后端冒烟（实现/文档切片，未签名、模拟器专用，分支 `harmony/m14-84-emulator-real-api-smoke`（独立 worktree，基于 main `ddcaa229d308a8e5a46e46dae3a9d7a10ac6640e`（PR #173 merge）），单 local commit，不 push）：新增设备驱动后端冒烟工具 `tools/harmony_release/backend_smoke.py`（默认 dry-run 仅宿主预检零设备触碰，`--confirm-mutation` 才触设备，`--api-base` 仅接受 loopback 起点）+ 全 fake 注入单测 `tests/harmony_release/test_backend_smoke.py` 22 项；真实 confirm 于本地模拟器 `127.0.0.1:5555` 对**本机 loopback 开发后端**（宿主 uvicorn 开发面，非生产容器栈）——**`status=ok exit=0`，7 步全部 ok**（host_preflight/install/start/settings_ui/home_view/background/uninstall，cleanup ok 已卸载），Home 断言 **`"0.1.0": 1`、`"请求失败 (HTTP 401)": 3`**（真实后端诚实答案：version 渲染 0.1.0，auth-gated 端点未认证态如实 401）；冒烟并真实抓出并修复应用侧 `AiosApi.ets getJson` 双斜杠 URL 拼接缺陷（base 尾 `/` + endpoint 头 `/` → `//health` → FastAPI 404，首次 confirm home_assertion_missed 如实失败，重建 HAP 后全绿）。验证：聚焦 22 passed（2026-09-22 复跑）、全量 `tests/harmony_release` 449 passed/1 skipped、ruff F,E9,W605 通过、`git diff --check` 干净（全量为 2026-09-21 执行窗口记录）。诚实边界：未签名 HAP（signedness_verified=false）、仅本地模拟器、仅本机开发后端——不声明 Harmony 生产就绪、不构成发布/部署授权；零生产容器/DB/MinIO/语音/secret 接触。证据 `docs/evidence/m14-84-harmony-real-api-smoke/README.md`（唯一入库证据文件，原始证据 gitignored sha256 锚定）。
- M14-86 current-main 代码绑定门证据刷新（实现/文档切片，分支 `ops/m14-86-current-main-code-evidence`（独立 worktree，基于 main `f1dfcbbbb2a64746aebd89d10ce38d4c65539e82`（PR #172 merge，精确基点）），单 local commit，不 push）：按 M14-81 精确契约/流程对新 main 基点只刷新**代码绑定门**（ci-main / release-check）并重新聚合 readiness，绝不手改 gate JSON、不合成 pass、不搬运旧生产状态证据冒充 current、不伪称 production readiness（`release_ready=false`/`production_ready=false` 全程不变）。零生产触碰（零容器/计划任务/DB/MinIO/语音/生产日志/secrets/soak 历史/审批接触，零部署；唯一网络访问=GitHub 只读 `gh api`（直连）+ worktree 从零包安装 uv/npm）。基点增量（e1f128b→f1dfcbb，7 commits/7 文件 +1127/−0）：PR #169 M14-81 证据切片 + PR #170 M14-82 harmony 冒烟 + PR #171 M14-83 生产只读证据 + PR #172 M14-85 backup-restore 演练——**全部为 docs**（台账+四份 evidence README），运行时服务面零改动，但代码绑定门证据只对执行时点的树成立，docs-only 增量同样如实重推导（不以"仅文档"为由跳过）。刷新（全部真实执行，canonical `.verify/artifacts/m14-86-current-main-code-evidence/` 5 文件 sha256 锚定）：① **ci-main** `gh api`（runs?head_sha=f1dfcbb… + runs/35632399209/jobs，raw 响应归档）命中真实 push/main run **35632399209**（created 2026-09-21T17:30:05Z，conclusion=success，**5/5 jobs success**——API/Docker/Release tools/Android/Web），按 `_eval_ci_main` 契约由断言脚本（断言失败即非零退出不产出）从 raw 事实程序化派生 ci-main.json（904 bytes）；② **release-check** 于 f1dfcbb worktree 从零环境（uv venv CPython 3.12.14 + npm ci 411 packages）跑 `app.ops.cli release-check-isolated` full（一次性 SQLite + 127.0.0.1 临时 API + 环境剥离，零生产面）——**all_green=true 10/10 pass**（generated_at 2026-09-21T17:45:54Z；pytest **4024 passed/33 skipped** in 239.41s，与 M14-81 @ e1f128b 完全一致——纯 docs 增量零测试变更的预期对账；migration current==head==0027_audit_chain；backup tables:30；voice local 17324 bytes；license；e2e 5 步 1390 ms），产物逐字节复制改名（程序化比对 byte-identical=True，2491 bytes）；③ **release-readiness** 聚合 M14-86 canonical 证据目录（只放两个真实重推导的代码绑定门）——**pass=2（ci-main/release-check）/ missing=9**（required 八项：preflight/backup-restore/audit-chain-anchor/legacy-papers/draft-ownership/long-soak/provider-smoke/release-approval；optional turn-tls），malformed=0/tampered=0，manifest 内嵌 sha256 与实际文件哈希程序化交叉核验一致，**`release_ready=false`、exit_code=1 如实**。验证：聚焦契约三件套 **137 passed, 1 warning**（2.63s，release_readiness/release_check_isolated/release_checklist）；canonical 五 JSON 解析/契约消费通过、release-check 与隔离产物逐字节一致；`git diff --check` 干净（docs-only，无 Python 改动）。诚实边界：八个生产状态门 + long-soak + release-approval 全部如实 missing（各门最新真实记录见 M14-83（@ 5829ad9，provider-smoke blocked 如实）与 M14-85（@ f47a1e4，backup-restore verified）各自 canonical，不搬运冒充 current）；M14-79 权威 soak 锚最早审计时点 2026-09-22T15:00:01Z 未届满、24h 审计未发生，long-soak 不预宣称；M14-83 发现的 search/llm provider 失败无恢复记录；生产仍运行 m14-70 镜像，不授权任何部署。证据 `docs/evidence/m14-86-current-main-code-evidence/README.md`（唯一入库证据文件），同步更新 ROADMAP（M14-86 状态更新）与 PROJECT_STATUS 顶部任务结构（M14-85 降级为前一任务）。
- M14-85 current-main backup-restore 发布门演练（实现/文档切片，分支 `ops/m14-85-backup-restore-drill`（独立 worktree，基于 main `f47a1e460db4a6aa06a815488300a2a4af200444`（PR #171 merge，精确基点）），单 local commit，不 push）：按 M14-83 证据 README §7 精确安全计划，用仓库既有工具（M6-06 backup/restore CLI + M11-04 backup-restore-evidence + M10-11 release-readiness）执行真实生产备份→一次性隔离恢复演练→门证据导出。生产边界全程遵守：生产 DB（ai_learning_os）只读（备份反射 SELECT + audit-chain-verify 前后对照 byte-identical=零写入佐证）；恢复只落一次性隔离库 `ai_learning_os_drill_m14_85`（test_gate 白名单前缀变体；恢复前三重隔离验证=URL 白名单纯解析 + current_database() 回连 + 空库断言；guarded DROP 用后即删，pg_database 复原为演练前精确集合）；对象备份纯读（list_keys/get，恢复侧零 S3 参数零 put）；配置备份只取公开文件（compose + env.example，真实 secret 文件 env.production-recovery 零接触零回显，S3 凭据从 compose 程序化提取经 env 注入）；零容器启停/重建（演练前后 docker ps + StartedAt 七容器 ID/镜像/启动时刻逐项相同）；绝不覆盖 m14-75 既有备份（新目录 artifacts/m14-85-backup）。执行结果（全部真实，canonical `.verify/artifacts/m14-85-backup-restore/` 2 文件哈希锚定）：① 三件套备份 exit 0——30 表/总行数 32（与 m14-75 演练一致，生产数据未变）/对象 1 件（同款唯一对象）/公开配置 2 件，manifest sha256 `3678f9d5…59459e4b4c`；② 恢复演练——首次对未迁移空目标 plain restore 被 fail-closed 拒绝（BackupIntegrityError 目标库缺表，缺表检查先于任何写入、目标复核零触碰，如实记录）；正确顺序 alembic upgrade head（0027_audit_chain）→ restore exit 0 回灌 32 行；逐表 COUNT 对账 **30/30 表与 manifest 全等**；③ `backup-restore-evidence` exit 0——**verified=true、inserted_rows=32**，manifest_sha256 与备份 manifest 字节哈希绑定复核一致；④ release-readiness 聚合 M14-85 canonical 目录——**pass=1（backup-restore）+ required missing=9 + optional missing=1**，malformed=0/tampered=0，**`release_ready=false`、exit 1 如实保留**（其余门属独立切片 scope，不搬运旧 canonical 冒充 current）。验证：聚焦契约测试 **108 passed, 3 skipped**（backup_drill/backup_restore_evidence/release_readiness 三件套；3 skip=真实 PG 门控项未设 env 按设计跳过，真实 PG 全链路已由本切片在隔离库真跑）；canonical 两 JSON 解析+交叉断言通过；`git diff --check` 干净（docs-only 零代码改动）。诚实边界：证据只覆盖演练时点备份（非持续可恢复）；恢复演练只回灌 DB（对象/配置完整性由 verify_manifest 哈希覆盖，端到端对象回传未演练）；生产 PG 存在历史遗留隔离库（drill/drill_m14_75，本切片未触碰）；备份三件套在 worktree gitignored 目录（长期归档需运维决策）；生产仍运行 m14-70 镜像，不授权任何部署。证据 `docs/evidence/m14-85-backup-restore/README.md`（唯一入库证据文件），同步更新 ROADMAP（M14-85 状态更新）与 PROJECT_STATUS 顶部任务结构（M14-83 降级为前一任务）。
- M14-83 current-main 生产只读证据刷新（实现/文档切片，分支 `ops/m14-83-production-evidence-refresh`（独立 worktree，基于 main `5829ad9c7dbdfbcf0fc71728dbc2ecec2012135d`（PR #170 merge，精确基点）），单 local commit，不 push）：对可在不改变生产状态的前提下重推导的生产状态门做 current 刷新——零容器启停/重建、零计划任务、零 Ollama/WSL/代理触碰（Ollama 发现 inactive 未代启）、零 DB 写入、零锚文件写入（verify-only）、零 secrets/env 读取（DB 连接串取自 `infra/docker-compose.yml` 第 100 行仓库公开硬编码值 + 宿主 `127.0.0.1:5433` 固定 loopback 映射，未打开 env.production-recovery，零值回显）。刷新结果（全部真实执行，canonical `.verify/artifacts/m14-83-production-read-only-evidence/` 17 文件哈希锚定）：① `production-preflight --phase post-migration`（current main 代码 + 生产 DB 只读 + canonical m14-42 锚副本 verify-only 交叉校验）**5/5 pass、0 pending/fail**（alembic current==head==0027_audit_chain、审计链 valid 0 entries、治理三项计数 0、锚 up-to-date）；② `legacy-paper-report`/`draft-owner-report` total=0 → `governance-evidence` 推导两门 **pending_count=0**（pass）；③ `audit-chain-verify` valid（0 entries/0 audit rows）+ `audit-chain-anchor --verify-only` up-to-date（written=false 零写入，raw 归档）；④ 本地拓扑 provider 冒烟如实三态——local-voice **pass**（FunASR 真实转写 2911ms + CosyVoice RIFF WAV 241,964 bytes）、search **fail**（SearXNG 存活但上游引擎 brave/duckduckgo/google/wikidata/wikipedia 全部出站连接错误，按边界不动代理/容器）、llm **fail**（127.0.0.1:11434 连接拒绝，WSL Ollama inactive）→ 聚合 provider-smoke 门 blocked；⑤ `release-readiness` 对 M14-83 canonical 目录聚合——**pass=3（preflight/legacy-papers/draft-ownership）+ blocked=1（provider-smoke）+ required missing=6（ci-main/release-check/backup-restore/audit-chain-anchor/long-soak/release-approval）**，malformed=0/tampered=0，`release_ready=false`、exit 1 如实保留；audit-chain-anchor 门 missing（verify-only 佐证在 raw，完整 worm 三块形态需运维窗口，不手工拼装 gate JSON）；preflight 证据按 M14-78 ci-main 同款程序化转录模式（tool/gate/step 头 + 与 raw 工具报告逐键断言一致）。验证：聚焦契约测试 **461 passed, 4 skipped**（八文件：readiness/governance/provider-smoke/preflight/audit-chain×2/legacy/draft）；`git diff --check` 干净（docs-only）。README 含精确 backup-restore 演练独立窗口安全计划（只读预检→备份→一次性恢复库回灌→backup_restore_evidence 导出→中止条件）。证据 `docs/evidence/m14-83-production-read-only-evidence/README.md`（唯一入库证据文件），同步更新 ROADMAP（M14-83 状态更新）与 PROJECT_STATUS 顶部任务结构（M14-82 降级为前一任务）。
- M14-82 Harmony current-main 模拟器未签名发布链验证（verify-only 文档切片，零生产触碰、零发布链工具改动、不 push；worktree `m14-82-harmony-current-main-smoke`，分支 `harmony/m14-82-current-main-smoke`，基于 main `e1f128be80fee736d5326272bcecebc1c729f0fb`（PR #168 merge），单 local commit）：在 PR #167（M14-80 sign_hap claimed-signed fail-closed 收口）与 PR #168（M14-79 soak 恢复门）合并后，真实重跑模拟器面未签名发布链并刷新 current-main 证据。链路（全部真实执行，原始证据 gitignored `.verify/m14-82-harmony-current-main-smoke/` 16 文件 SHA256SUMS 锚定）：① 模拟器状态：`hdc list targets` 两 loopback 目标中选定 `127.0.0.1:5555`（`const.product.name=emulator`、API 24、`bootevent.boot.completed=true` + foundation/appspawn 进程佐证；`127.0.0.1:15566` 为 Kaihong BotBook VM，不在范围）；② preflight `--expect-unsigned` exit 0、`status=blocked_by_external_materials`（signing_configs_count=0、三材料 env 未设置），`--require-materials` 变体 exit 2——诚实未签名边界语义保持；③ release_build clean/assemble 双 exit 0，unsigned HAP 188,984 bytes / SHA-256 `584E5D47…B341`（与 M14-76 大小相同、内容哈希不同——HAP zip 归档时间戳已知非确定性，不声称字节级一致）；④ device_smoke 先 plan-only（5 mutation step 全 not_run）后 `--confirm-mutation` 真实冒烟——**6/6 命令过**（install / aa start / dumpLayout / file recv / force-stop / uninstall），cleanup+卸载成功，layout 落盘 53,798 bytes；⑤ device_preflight plan-only exit 0（loopback 在 check/true-device 模式被拒绝的语义保持，未跑 true-device）；⑥ pytest `tests/harmony_release` **427 passed, 1 skipped**（与 M14-80 持平）+ mock contract **54/54 passed**（installed UI 网络降级契约）。诚实边界：**未签名 / 无 AGC / 无已签名 HAP / 不声明生产就绪**（未设置任何 AIOS_HARMONY_* 材料变量、未接触签名材料）；布局漂移如实记录（82 原始节点 vs M14-76 76 attr 节点——模拟器采样时点动态内容差异，两口径均真实）；模拟器 UI 网络降级态为预期（无后端）。证据 `docs/evidence/m14-82-harmony-current-main-smoke/README.md`（唯一入库证据文件），同步更新 ROADMAP（M14-82 状态更新）与 PROJECT_STATUS 顶部任务结构（M14-81 降级为前一任务）。
- M14-81 current-main release 证据刷新·实现/文档切片（分支 `ops/m14-81-current-main-release-evidence`（独立 worktree，基于 main `e1f128b`（PR #168 merge，精确基点）），单 local commit，不 push）：沿用 M14-78 模式只刷新**代码绑定门**并重新聚合，零生产触碰、零 secrets/soak 历史/审批接触、零部署（唯一网络访问 = GitHub 只读 `gh api` + worktree 从零包安装）。基点增量：b7db88c→e1f128b 共 10 commits/20 文件（PR #165 M14-78 证据 + PR #166 M14-79 harmony gate-drift + PR #167 M14-80 sign-claim 加固 + PR #168 M14-79 soak 恢复门——运行时服务面零改动，但代码绑定门必须真实重执行）。① **ci-main** 刷新为真实 push/main run **35589879598** @ e1f128b（created 2026-09-21T10:39:12Z，conclusion=success，**5/5 jobs**——Web/API/Docker/Android/Release tools；raw `gh api` 响应归档且断言由脚本复核 raw 数据而非仅信简报）；② **release-check** 于 e1f128b worktree 从零环境（uv venv 3.12 + npm ci）跑 `release-check-isolated`（一次性 SQLite + 127.0.0.1 临时 API + 敏感环境剥离）——**all_green 10/10**（pytest **4024 passed**/33 skipped in 228.85s，较 M14-78 的 3939 +85 恰为 M14-79 ops 面新契约测试对账；migration head 0027_audit_chain；backup/voice/license/e2e 全过），产物逐字节复制改名（sha256 复核一致）；③ **release-readiness** 聚合 M14-81 canonical 证据目录（只放两个真实重推导的代码绑定门，生产状态门不搬运防过度宣称）——**pass=2 / missing=9**（required 八项：preflight/backup-restore/audit-chain-anchor/legacy-papers/draft-ownership/long-soak/provider-smoke/release-approval；optional turn-tls），malformed=0/tampered=0，**release_ready=false、exit 1 如实**。验证：聚焦契约三件套 **137 passed**；canonical 五 JSON 解析/契约消费通过、release-check 与隔离产物逐字节一致；`git diff --check` 干净（docs-only 切片，无 Python 改动）。诚实边界：生产仍运行 m14-70 镜像；supervisor 已运行 `soak_window_gate --anchor` 完成**正式锚定**（权威锚点 2026-09-21T15:00:01Z、最早审计时点 2026-09-22T15:00:01Z、尾部 8 干净样本——锚定记录阻止重锚、后续样本不移动锚点，14:45:01Z 仅为锚定前检查显示值）——修复后干净尾部与 M14-79 预期恢复方向一致、非独立因果证明；**锚定 ≠ long-soak 通过、不授权 readiness**，24h 审计未发生故 long-soak 门仍如实 missing；`release_ready=false` / `production_ready=false` 不变。证据 `docs/evidence/m14-81-current-main-release-evidence/README.md`（唯一入库证据文件；canonical 5 文件 SHA-256+bytes 锚定于 gitignored `.verify/artifacts/m14-81-current-main-release-evidence/`），同步更新 ROADMAP（M14-81 状态更新）与 PROJECT_STATUS 顶部任务结构（M14-78 降级为前一任务）。
- M14-79 生产 soak 恢复与发布门证据推进（分支 `ops/m14-79-soak-recovery-gates`（独立 worktree，基于 main `376c4ee`（PR #165 merge）），首个 commit + supervisor 复核后**一个 follow-up commit**，不 push）：把 2026-09-21 管道超时/恢复事件转为可审计证据并固化 soak 窗口重启门禁，零生产触碰（零容器/零计划任务/零 secrets/零审批接触）。新增 `tools/ops/pipeline_incident_review.py`——pipeline 报告 × history.jsonl 交叉只读复盘，把「pipeline exit 1」拆为三类语义：monitor 非零但有样本工件 = **状态域裁决**（skipped 是设计内门控后果）、非零且无工件 = **执行域失败**（槽位零样本）、history/insights 超时 = **执行域瞬态**（样本由后续运行增量补录，超时不改记成功）；逐运行固定词汇归因 + 事件窗口恢复归因 + 双面判定（pipeline × 状态，绝不合并遮蔽）；canonical 取证：pipeline=recovered / status=degraded（尾随 warn 未消退），exit 1 如实。新增 `tools/ops/soak_window_gate.py`——尾部 `--consecutive-ok N`（默认 8）连续 ok 且间隔 ≤ max-gap 才允许锚定全新 24h 窗口（锚点 = 最新样本，零墙钟）；warn/critical/partial 残留即 closed 并逐条列出；`--anchor` 原子写锚定记录、已存在即拒绝（防静默重锚）；canonical 取证 closed（尾部 8 行全非干净 + gap 超限）——当前拒绝开窗的原因即该清单。**follow-up（supervisor 复核整改）**：① `production_monitor.py` log-errors 根因修复——`docker logs --tail` 全尾计数无时间界致陈旧错误永久阻塞恢复（postgres tail 78 行同 6 条陈旧错误、最新 04:29:19Z，13:15/13:30 无新错误仍 warn）；改为**时间戳感知当前区间记账**：`docker logs` 恒带 `--timestamps`（只读输出旗标入白名单，布尔/带值旗标拆分校验），仅计时间戳 ≥ 基线（最新合法 prior 完整工件 started_at_utc，与 M14-23 restart 基线同源）的错误行，早于基线计入 `stale_error_lines` 显式入档，**时间戳不可解析 fail-closed 恒计入当前区间**（`unparsed_error_lines` 计数），基线缺失回退 full-tail（= 修复前保守口径）；`error_total_tail`/`latest_error_at`/`accounting` 照实入档，阈值/退出码零变更，schema 向后兼容；一并修复评审发现的 `DOCKER_LOG_TS_RE` 捕获组无 Z 却按含 Z 格式解析的实现 bug（专用 `DOCKER_LOG_TS_FORMAT`）；e2e 验收同 6 条陈旧错误在基线后 error_total=0 恢复 ok、无前缀错误行触发可见 warn、基线后新错误照常 warn（无遮蔽双向证明）。② history 步超时边界漂移（12:00 45.206s / 12:45 46.955s / 13:45 45.522s 三次刚过 45s 即杀）有依据上调 `HISTORY_TIMEOUT_DEFAULT` 45s→**90s**（≈1.9× 最坏观测、正常轮 0.3–7.2s；硬顶 120 不变；默认总和 585s < PT12M=720s，调度器内层超时仍恒先于外层时限；超时事实照常入档绝不隐藏；零计划任务改动——任务调用管道脚本、管道默认值生效；新增 pin 测试）。③ 修复 `test_pipeline_incident_review.py` 三处 ISC004 隐式拼接。测试：新增两件套 **69** + follow-up 轮聚焦回归九件套 **831 passed**（monitor 243 含时间界 15 新增 / pipeline 70 含超时 pin / pipeline_task 79 / history 119 / insights 125 / incident_review 38 / soak_gate 31 / soak_audit 51 / release_readiness 75）；ruff（含 `--select ISC` 复核）/py_compile/`git diff --check` 干净。诚实边界：锚定 ≠ soak 通过（窗口结局由 24h 后 soak_stability_audit 判定）；生产仍运行 m14-70 镜像，log-errors 修复与超时上调均为待合并代码变更（合并前 warn 尾部与超时事实不自愈）；long-soak 门仍 blocked（待尾部干净→锚定→真实 24h）；12:30 运行实况为 monitor 无工件（history 超时在 12:00/12:45/13:45 三轮，证据以工件为准）；`release_ready=false` / `production_ready=false` 不变。证据 `docs/evidence/m14-79-soak-recovery-gates/README.md`（唯一入库证据文件）。
- M14-78 current-main release 证据刷新·实现/文档切片（分支 `ops/m14-78-release-evidence-refresh`（独立 worktree，基于 main `b7db88c`（PR #164 merge，精确基点）），单 local commit，不 push）：m14-75 收口证据 14 文件逐文件 staleness 审计（代码绑定门 ci-main/release-check stale——已真实刷新；生产状态绑定门 11 项 blocked——快照仍最新但重推导需生产访问，不搬运冒充）；ci-main 刷新为真实 push/main run 35548392898 @ b7db88c（conclusion=success，5/5 jobs，raw `gh api` 响应归档）；release-check 以 `release-check-isolated` 于 b7db88c 从零环境重跑 all_green 10/10（pytest 3939 passed）；release-readiness 聚合 pass=2/missing=9、`release_ready=false`（exit 1 如实）。零生产触碰、零 secrets/soak/审批接触、零部署；聚焦契约测试 137 passed。证据 `docs/evidence/m14-78-release-evidence-refresh/README.md`（唯一入库证据文件）。
- M14-77 语音健康 sidecar 看护计划任务 readiness（分支 `ops/m14-77-voice-sidecar-resilience`（独立 worktree，基于 main@2a0e911（PR #162 merge）），单 local commit，不 push）：**韧性修复开发切片，全部加法式——零改动 production_monitor / monitoring_pipeline / voice_health_sidecar{,_control}.py / 既有 VBS 与任务契约；零生产触碰（零注册、零 wsl.exe、零引擎/sidecar 启停）**。触发事实（2026-09-21 生产）：FunASR/CosyVoice 引擎均 managed-running、health 200，但 sidecar PID 6660 于 01:00 后静默退出——15 分钟监控管道（monitor 固定 argv `--voice-health-source sidecar`，manifest 仅静态校验不核验进程存活）因 sidecar 端点不可达连续约 7 小时 monitor exit 2，history/insights 连锁 skipped，long-soak 被污染。根因缺陷＝**死亡后无自恢复**：sidecar 是生产拓扑中唯一「spawn 一次、无看护」的未托管组件，控制器 `start` 幂等自愈早已存在（stale manifest → 清理 → 全新启动）但生产中无任何周期性调用者（PID 漂移 701→6660 旁证历史死亡-重启循环；01:00 直接诱因离线不可定证，H1 WSL VM/中继回收最可能、H2 OOM、H3 信号三假设如实列举，均收敛同一修复）。交付：① `tools/voice/voice_sidecar_watchdog_task.py`（M14-14 monitoring_pipeline_task 同款纪律：GatedSchtasks 四形态结构性白名单、install/uninstall 精确确认短语 `EXECUTE VOICE SIDECAR WATCHDOG SCHEDULER CHANGE`（与 M14-14 隔离）、绝不覆盖同名、归属判定 fail-closed（归一化省略默认值条件认可）、/XML 字节形态严格四形态解码、DOCTYPE/ENTITY 解析前拒绝、generate UTF-16 with BOM + 回读复核）；② `tools/voice/run_voice_sidecar_watchdog_silent.vbs`（与 M14-14 VBS diff 结构同构：静默幂等 ensure 调既有 controller `start`——活着跳过/死了以全部既有生产保护核验重启/WSL 不可用 rc 3 可见失败，退出码原样透传）。任务参数（测试交叉 pin）：`AIOS-Voice-Sidecar-Watchdog`、TimeTrigger PT5M（死亡暴露窗收敛到一个看护周期且 < 监控管道 PT15M）> ExecutionTimeLimit PT4M > 90s 单轮 ensure 预算（与控制器常量交叉 pin）；独立任务独立时限不挤占管道 PT12M/710s 预算链；IgnoreNew + ControlLock 双重防重叠。**production_monitor 只读/fail-closed/不伪造健康语义原样保留**——sidecar 死亡轮 monitor 照样如实 exit 2，本切片只把断档从「人工介入前无限」收敛到「注册后 ≤5 分钟」。测试：新增 `test_voice_sidecar_watchdog_task.py` **77 passed**（Task XML 关键字段/预算链交叉 pin/verify 四态含归一化/decode 四形态/白名单门含 POSIX tempfile 回归/plan/generate/status 五态/install-uninstall 短语门禁与精确形态/VBS 契约/与既有任务零身份冲突/源码契约）；聚焦回归五件套 **566 passed**（watchdog 77 + sidecar 113 + pipeline task 79 + pipeline 69 + production monitor 228）；ruff/py_compile/`git diff --check` 全过。诚实边界：交付的是 readiness——真实注册（supervisor 获准窗口七步指引见证据 §5）、受控破坏-自愈演练与长期观察均未发生（看护当前不在生产运行）；`production_ready=false` 不变。证据 `docs/evidence/m14-77-voice-sidecar-watchdog/README.md`，同步更新 ROADMAP（M14-77 状态更新）、PROJECT_STATUS 顶部任务结构（M14-74 降级为前一任务）与 tools/voice/README.md（M14-77 节）。
- M14-74 provider 收口拓扑调和（分支 `ops/m14-74-provider-closure-topology`（基于 main@b05a449），单 local commit，不 push）：production-evidence-gap 的 provider-smoke 类别 steps 由演练步改为 **provider 槽位**（voice/search/llm，与 `release_readiness.SMOKE_PROVIDERS` 交叉锁定、与演练 step id 不交），类别状态 **defer 到 release-readiness 的 provider-smoke 门**（固定映射：pass/pending/blocked 同名透传、missing→not_executed、malformed/tampered→blocked；**missing/malformed/tampered/fail 保持 fail-closed**），顶层 provider_smoke 块透出权威门状态与拓扑选轨（local→local-voice-smoke、hybrid/cloud→cloud-voice-smoke，拓扑未知如实为 null）；release_closure_manifest 仍只消费 gap/readiness 产物（零语义重复，source-guard 测试实证），下一步指引按 M14-70 拓扑形态修正（`--voice`/`--voice-mode`、双语音导出轨道）并由七条扩为**八条**；cutover-rehearsal **13 步时间线不变**（新增聚合文件兼容性测试）。验证：focused **248 passed**（supervisor 复核）/ Claude focused **422 passed**；ruff/py_compile/npm typecheck/npm lint（11 既有 warning、0 error）/npm build 全过；全量 API **3859 passed/33 skipped**（3 例本地 WSL-bash 环境失败，改选 Git Bash 后 test_smoke_search_script.py 7/7 通过）。supervisor 真实形状只读验证（真实脱敏 M14-71 证据 + 真实 M14-73 soak 报告）：provider 门 pass/local、long-soak blocked（97/94/3/0）、cutover-approval not executed、closure **production_ready=false（12 blockers）**。诚实边界：`production_ready=false` 不变，不声称 release approval/生产切换。证据：`docs/evidence/m14-74-provider-closure-topology/README.md`（唯一入库证据文件，输入/输出 sha256/bytes 如实记录）。
- M14-73 long-soak 发布门（分支 `ops/m14-73-long-soak-release-gate`（基于 main@05c7aea），单 local commit，不 push）：把 M14-72 长稳审计接入 `release-readiness` 为 **fail-closed 必需门 `long-soak`**——证据文件 `long-soak.json`（= 工具报告 `soak-audit-report.json` 逐字节复制/改名，不得手改/重新序列化），门序在 draft-ownership 之后、provider-smoke 之前。工具侧 `tools/ops/soak_stability_audit.py` `AUDIT_SCHEMA_VERSION` 升 2 并新增顶层 `gate="long-soak"` 自声明（M14-72 v1 报告不再被门接受），确定性与其余语义零变更。评估器 `_eval_long_soak` 严格校验：gate 自标识、audit_schema_version=2、tool 路径、策略四值恰为 1440/15/20/retention 500、输入 SHA-256+字节数、行数不变式（analyzed+omitted==row_count、omitted==max(0,row_count-500)、selected≤analyzed）、锚点−窗口起点恰 1440 分钟、状态计数恰 ok/warn/critical 三键且非负求和==selected、non_ok∈[warn+critical, selected]；分类映射 pass→pass / pending→pending / blocked→blocked 仅在全部语义检查通过之后——语义外未知/矛盾（如 pass 带 reasons、pending 带非干净原因、blocked 声称 non-ok 但 non_ok=0、策略漂移、计数矛盾、96/97 边界不足）一律 malformed。blocked 校验为单方向蕴含（与工具 if/elif 单原因发射一致——non-ok 与 gap 同时成立时仅报 non-ok 是合法工具输出）。GATE_IDS/审批哈希绑定/`not_pass_required` 自动扩展为**十一门**（十 required + 一 optional），`release_ready` 在 long-soak 真实 pass 前恒 false；`release-closure-manifest` 下一步指引扩为七条（新增：离线跑 soak 审计后把 `soak-audit-report.json` 复制/改名为 `<evidence-dir>/long-soak.json`），manifest 保持只读聚合器零语义重复。canonical 真实历史只读干跑（主仓 M14-13 `history.jsonl`，396 行/578635 bytes/SHA-256 `65470fc6…783c`，锚点 2026-09-20T06:15:01Z）：**blocked（non-ok-status-in-window，exit 2，报告已落盘）**——窗口内 97 行 ok=94/warn=3/critical=0，span 1439.617 分钟、max-gap 15.033 分钟；干跑报告被 `_eval_long_soak` 直调消费判 **blocked**（非 malformed）——真实工具输出与门语义闭环互证；绝不伪造 pass。测试：`test_soak_stability_audit.py`（v2 gate 绑定契约）+ `test_release_readiness.py`（6b 专节：pass 门语义/release_ready 需该门、pending/blocked 各原因变体、30 例 malformed 矩阵、审批篡改 binding）+ `test_release_closure_manifest.py`（十一门口径）→ 三套件 **162 passed**；ruff/py_compile/`git diff --check` 干净。诚实边界：本切片只是把长稳审计接入发布门——canonical 真实历史仍无连续 24h 干净窗口（blocked 如实），不构成真实 24h soak 的完成，也不构成 production readiness 宣称（`production_ready=false` 不变）。证据 `docs/evidence/m14-73-long-soak-release-gate/README.md`（唯一入库证据文件，干跑输入/输出以 SHA-256+字节数锚定），同步更新 ROADMAP（M14-73 状态更新）、PROJECT_STATUS 顶部任务结构（M14-72 降级为前一任务）、DEVELOPMENT.md（release-readiness 节门矩阵/收口节步数）与 tools/ops/README.md（M14-72 节补 M14-73 门绑定）。

- M14-72 长稳审计（分支 `ops/m14-72-long-soak-audit`（基于 main@8559c24），单 local commit，不 push）：新增离线只读审计工具 `tools/ops/soak_stability_audit.py`——消费 M14-13 `history.jsonl`，判定真实连续 24h 稳定窗口：分类 pass（exit 0）/ pending（exit 1）/ blocked（exit 2），全程 fail-closed（固定词汇原因：non-ok-status-in-window / excessive-gap-in-window / insufficient-clean-coverage / insufficient-sample-count / duplicate-timestamp / non-chronological-history / conflicting-project / malformed-row / row-limit-exceeded / empty-history / history-path-missing / symlink-target 等）；schema 复用 `monitoring_history` 单一事实源（常量/时间戳解析/project 白名单/Store 协议/RealStore 原子写/symlink 拒绝；非 str 的 overall_status 先 isinstance 再成员测试——list/dict 落入受控拒绝而非 TypeError）；零子进程/零网络/零计划任务/零 env 读取/零墙钟（窗口起点与报告时间戳取自锚样本，两次运行输出逐字节相同）；输出确定性 JSON+Markdown 至 gitignored `.verify/m14-72-long-soak-audit/`，绝无原始日志行/密钥/secret/env 值/URL/token/主机标识。**数据域 blocked（warn/critical/partial 在窗口内、间隔超限）= 合法审计结论，照常写出报告后 exit 2；输入拒绝（缺失/symlink/解析/重复/非时序/项目冲突/行数/参数/写失败）= 零输出 exit 2。** 诚实边界：pass 仅源于窗口内逐样本 ok/partial=false + 覆盖自窗口起点 + 相邻间隔 ≤ max-gap + 样本数 ≥ 闭区间最小样本数（window//interval + 1，24h/15m = 97；96 行即使跨度覆盖窗口仍 pending），绝不从总历史跨度/insights 聚合/合成 soak 时长/墙钟推导；canonical 真实历史干跑 = **blocked（non-ok-status-in-window，exit 2，报告已落盘）**（输入 391 行/571084 bytes/SHA-256 `4e416bbc…b0af4`，锚点 2026-09-20T05:00:01Z，窗口内 ok=94/warn=3，最后一次 warn 后仅 465 分钟干净）——绝不宣称 24h pass；本工具只是长稳审计门禁，不构成真实 24h soak 的完成，也不构成 production readiness 宣称（`production_ready=false` 不变）。测试 `services/api/tests/test_soak_stability_audit.py` 604 行契约测试 + 既有 monitoring_history 契约全绿（169 passed），ruff/py_compile/`git diff --check` 干净。证据 `docs/evidence/m14-72-long-soak-audit/README.md`（真实干跑输入以 SHA-256+字节数锚定，输出文件哈希/字节数如实记录），同步更新 ROADMAP（M14-72 状态更新）与 PROJECT_STATUS 顶部任务结构（M14-71 降级为前一任务）。

- M14-71 本地真实 provider 冒烟闭环（分支 `ops/m14-71-provider-smoke-local-trial`，单 local commit）：本地三槽位真实冒烟全过并产出工具生成证据——search（SearXNG 真实端点）、local-voice（FunASR ASR + CosyVoice TTS）、llm（固定别名 `aios-qwen3.5-9b-4096` 冷启动，rubric judge 结构化判定）；`provider-smoke-aggregate --voice-mode local` 全 pass，`release-readiness` 消费后 provider-smoke 门禁 = pass（其余门禁 missing、`release_ready=false` 如实）。新增 `infra/provision_ollama_model.ps1`：幂等、fail-closed 的 Ollama 固定模型别名供给脚本（aios-qwen3.5-9b-4096 = FROM qwen3.5:9b + 模型层 num_ctx 4096；qwen3:4b 显式拒绝；不隐式 pull；create 后独立 show 复核）。新增离线测试：供给脚本与 `infra/smoke_llm.sh` 文本契约（`test_provision_ollama_model_script.py` / `test_smoke_llm_script.py`）。

### Changed

- M14-71 LLM_NUM_CTX 语义纠正：Ollama /v1 实证不可靠消费顶层 `options.num_ctx`（OpenAI 规范外字段）——compose/config/gateway/rubric_judge/main/smoke 脚本注释措辞统一改为「provider 特定可选请求 Hint，兼容性不保证」，不据此声称生效；本地冒烟固定走模型层别名并保持 LLM_NUM_CTX 未设置。`infra/smoke_llm.sh` 新增 thinking 模型空 content 守卫（0 字节/thinking-only 不算通过），简单探针 max_tokens 提至 2048。`test_llm_gateway.py` 扩展：num_ctx payload 携带/省略、非法值拒绝、Settings 空白/非法归一、build_llm_judge 透传（全零网络）。证据 `docs/evidence/m14-71-provider-smoke-local-trial/README.md`（唯一入库证据文件，5 份 gitignored 源证据 sha256/bytes 锚定）。

- M14-70 production current-main 切换证据回填（docs-only，零生产触碰、零代码/测试/工作流改动、不 push、不建 PR；分支 `docs/m14-70-production-cutover` 基于 `main@976798f2567018552b2e892bc334a66098cb951a`（PR #156 merge，provider smoke voice topology 合入后 final main），单 local commit）：把 supervisor 完成的第三次生产最小化切换转为可审计仓库证据（证据 `docs/evidence/m14-70-production-cutover/README.md`，唯一入库证据文件）。切换事实：切换前后 git HEAD `976798f2` tracked-clean 双锚；构建 `aios/api:m14-70-production`（digest `sha256:9a4e4e16…9179c8`）与 `aios/web:m14-70-production`（digest `sha256:083a525c…f19006`）；compose 仅重建 api/web 两容器（api `3ddde9463a1f`→`95e45740cc08`、web `1dc9ec94435d`→`fcce394b1a56`，均 healthy），postgres/redis/livekit/minio/searxng 五容器 ID 未动且 healthy（七容器全绿）；匿名端点 6 GET 全 200 + `POST /api/v1/sources` 预期 401；真实 Chromium 双视口（desktop 1440x900 + mobile 390x844）验收 OVERALL=PASS；`production_recovery.py --dry-run` exit 0；生产监控一轮 ok=34/warn=0/critical=0；源证据 MANIFEST 35 条目独立核验 35/35 哈希/大小一致。诚实边界：不声称真实 provider 冒烟、release/cutover 审批、soak 长稳；Web 镜像内容与 M14-69 字节等价（构建区间 `apps/web` 零改动、BuildKit 全层缓存命中，sha256 差异仅 tag/label 元数据），升级点仅在 api 侧；`production_ready=false` 不变。同步更新 ROADMAP（M14-70 状态更新与 M14 开放项台账）与 PROJECT_STATUS 顶部任务结构（M14-69 降级为前一任务）。
- M14-66 本地 SearXNG provider 栈（开发切片，零真实 secret 入库、零生产触碰、不 push、不建 PR；worktree `m14-66-searxng-local-provider` 分支 `feature/m14-66-searxng-local-provider` 基于 `origin/main@13fdcbe`，单 local commit）：compose 新增 `searxng` 服务（挂独立 `search` profile——与语音 profile 相互独立，显式部署控制）——官方镜像 digest 精确 pin、仓库配置 `infra/searxng/settings.yml` 只读挂载（`use_default_settings: true` + `formats: [html, json]`——json 未启用 JSON API 即 403；`limiter/public_instance: false` 私有实例语义）、命名缓存卷、`/healthz` 健康检查、宿主暴露恒 `127.0.0.1:8878:8080`（loopback-only，本机 8080 被无关进程占用绝不映射）、`unless-stopped`；secret 注入链 `AIOS_SEARXNG_SECRET:-SEARXNG_SECRET:-dev 占位` 嵌套插值（占位在 compose 与 settings.yml 是同一字面量，跨文件漂移锁强制成对修改）；api 接线是部署侧显式注入（`AIOS_SEARCH_MODE=cloud` + `AIOS_SEARCH_CLOUD_ENDPOINT=http://searxng:8080`），fail-closed 三门判定与默认空槽位原样保留——非搜索路径零隐式出站；修复 `infra/smoke_search.sh` WSL 继承代理下 loopback 请求被发给系统代理的缺陷（对 NO_PROXY/no_proxy 双变量幂等追加回环条目，仅追加不删改、不触碰代理变量本体）。测试：聚焦六件套 96 passed 2 skipped（静态契约 16 项 + 渲染面 6 项 + 冒烟契约 3 行为 + restart/minio 扩展）+ ruff / `git diff --check` / compose config 双形态；live 验证（任务自有隔离容器，gitignored `.verify/`）：`/healthz` 200、JSON API 未 403、真实 CloudWebProvider 冒烟两段如实（直连出站 engine timeout → 宿主代理形态重建后 `results=5` PASS）+ 假代理敌意环境复跑仍 PASS（绕过修复对抗性证明），容器/卷清理零残留。**监督修正轮（出站代理显式透传产品化）**：compose 新增 `AIOS_SEARXNG_HTTP_PROXY` / `AIOS_SEARXNG_HTTPS_PROXY` / `AIOS_SEARXNG_NO_PROXY` 三槽位——默认恒空 = 直连出站（空值被 urllib getproxies 忽略，不产生代理行为）；AIOS 单链、无通用回落（宿主 shell 代理 env 绝不隐式进容器）；仅大写单形（SearXNG 出站栈 httpx 经 urllib getproxies 大小写不敏感读取即全量生效；镜像 busybox wget 只读小写故容器内回环健康检查恒不经代理）；compose 零硬编码代理地址/端口（静态 + 渲染测试双锁）；`smoke_search.sh` 回环旁路原样未改。修正轮 compose 形态 live 验证（任务自有隔离 compose 项目 `--profile search` 只拉 searxng，gitignored `.verify/m14-66-searxng-local-provider-compose-live/`，真实代理值全程未回显）：默认直连渲染 healthy@20s + 容器代理 env 全空 + 全新查询 results=19（本机直连当前可通——与初始轮相反，边界随网络姿态漂移如实记录）；显式代理注入（部署 env 注入，容器内透传且无小写镜像）healthy@20s + healthz 200 + results=20 + 真实 CloudWebProvider 冒烟全过 EXIT=0；`AIOS_SEARXNG_NO_PROXY` 槽位原样透传实证；`down -v` 清理零残留、生产容器全程未动。诚实边界：本机出站边界随系统级网络/代理姿态漂移（初始轮直连全引擎 timeout、修正轮同机直连可通）——本机部署需要显式代理设置时，具体地址/端口只放部署 env/secret，绝不入库、不回显；compose 全栈真启动冒烟是门控测试本环境跳过；`production_ready=false` 不变。证据：`docs/evidence/m14-66-searxng-local-provider/README.md`
- M14-65 云端 TTS 音色配置（开发切片，零真实 provider 调用、零生产触碰、不 push、不建 PR；worktree `m14-65-cloud-tts-voice` 分支 `feature/m14-65-cloud-tts-voice` 基于 `origin/main@cdd27ae`，单 local commit）：新增端到端 `AIOS_TTS_CLOUD_VOICE`（默认 `tongtong`——BigModel 官方 `glm-tts` 预置音色，OpenAI 兼容 `/audio/speech` 请求体 `voice` 字段）——`config.py` Settings `tts_cloud_voice` 剥空白归一（空=请求不带 voice，端点侧默认音色）；`CloudOpenAiTtsProvider` 构造与共用 `_openai_compatible_synthesize` 加可选 `voice`（非空才写键——本地 CosyVoice 请求体逐字节不变，云端音色不发给本地 provider）；`_build_tts` 云端分支布线；compose `TTS_CLOUD_VOICE: ${AIOS_TTS_CLOUD_VOICE:-tongtong}`（未设/置空均回落，与 `TTS_CLOUD_MODEL` 同款）；`smoke_voice_cloud.sh` 第三个可选覆盖（置空回落 tongtong，不回显）。测试：provider 聚焦 35 passed（+5 新增）、smoke 脚本契约 + 隐私守卫 13 passed、compose 渲染 8 passed 1 skipped（门控真启动，环境性跳过）；真实端点冒烟留给运维显式执行。证据：`docs/evidence/m14-65-cloud-tts-voice/README.md`
- M14-63 Release Candidate 独立验收证据回填（docs-only，零生产触碰、零代码/测试/工作流改动、不 push、不建 PR；分支 `docs/m14-63-release-candidate-evidence` 基于 `main@6ef12f878e1e3c774404478dc80099208edcbb57`（PR #145 merge——功能提交 `b5d458ef66d1d7e780f066ca18658904c6ea22a8` 为 RC builder 本地 MinIO 镜像修复，MinIO 不入 API/Web 归档与 manifest；PR #145 checks run `35425541504` 与合并后 main CI run `35425724400` 两组五项 job 全部 success），本 Claude 回填回合独占 worktree 单 local commit 不 push）：把 supervisor 完成的 v0.1.0 Release Candidate 构建与独立文件级校验转为可审计仓库证据（证据 `docs/evidence/m14-63-release-candidate-verification/README.md`，唯一入库证据文件）。验收事实：RC workflow run `35425921605`（`Release Candidate (manual only)` 手动触发，head=main `6ef12f8…`，tag `v0.1.0`，2026-09-19T06:11:08Z→06:15:53Z）conclusion success，唯一 job `Build RC package (local scope, no publish)` 的构建、独立校验（no docker load）、上传 artifact 步骤全 success；artifact `10579069779` `release-candidate-v0.1.0` outer 197,012,661 bytes，GitHub API digest `sha256:097b324a…c46b0` 与本地 gh API 原样下载实测 SHA-256 逐字节互证一致；包内恰 4 文件逐档哈希锚定：`aios-api-v0.1.0.tar` 331,864,576 bytes / `61881604…4402`、`aios-web-v0.1.0.tar` 239,172,096 bytes / `8adf4466…9f50`、`release-manifest.json` 2,022 bytes / `03d5113b…a4e5`、`SHA256SUMS` 260 bytes / `b7ea75b2…def93`（两个 `.tar` 未打开未解析，内容事实全部来自 manifest 与哈希互证）；manifest 自述 version 0.1.0 / tag v0.1.0 / git_commit `6ef12f8…` / scope `local-release-candidate`，compose smoke passed。supervisor 独立校验（主仓 canonical venv，于 services/api）：`python -m app.ops.cli release-candidate verify` exit 0、`ok=true`、`problems=[]`、6/6 checks pass（version_tag_consistency、version_file_consistency、checksums_coverage、archive_hash ×3），未加载任何 Docker 镜像（verify 设计即文件级校验；镜像可运行性以 RC workflow 内 compose 冒烟 smoke passed 为准，本回填不重复执行）。诚实边界：RC 是 workflow artifact 而非 GitHub Release——无 registry push、无 git tag 创建、无 GitHub Release 发布、无发布审批；GitHub artifact 保留期 expires_at 2026-10-03T06:15:30Z，到期后需重新触发 RC workflow 再验收；local Release Candidate 口径不是 production readiness、不授权任何部署；真实 provider 凭证与冒烟、soak 长稳、release readiness / 发布审批与 Harmony 真机收口仍开放；`production_ready=false` 不变。源证据为 gitignored `.verify/m14-62-release-candidate/run-35425921605/` 下 8 个小文件，外层 `.zip` 与两个 `.tar` 按纪律未打开、未读取任何 env/backup/secret。同步更新 ROADMAP（M14-63 状态更新与 M14 开放项台账）与 PROJECT_STATUS 顶部任务结构（M14-61 降级为前一任务）。
- M14-61 production current-main 切换证据回填（docs-only，零生产触碰、零代码/测试/工作流改动、不 push、不建 PR；分支 `docs/m14-61-production-current-main-cutover` 基于 `main@44af53f`（PR #143 merge `44af53fa`，合入后 main CI run `35417197684` 5 job 全部 success——API ruff/pytest/migration、Web test/typecheck/lint/build、Docker compose build+healthy+smoke、Android unit/lint/assemble、Release tools Python tests；PR CI run `35416912719` 全 success 为 supervisor 交接口径，证据目录不含该 run 工件），本 Claude 回填回合独占 worktree 单 local commit 不 push）：把 supervisor 在 current main 完成的生产栈最小化切换转为可审计仓库证据（证据 `docs/evidence/m14-61-production-current-main-cutover/README.md`，唯一入库证据文件）。切换事实：生产 API/Web 容器切至 `aios/api:m14-60-production`（digest `sha256:8e7e16e7…345c8`）与 `aios/web:m14-60-production`（digest `sha256:7cf12f0d…5eb99c`），新容器 `44076753e543` / `bb6ca07483f6` 均 healthy（捕获时 Up 2 minutes）；postgres `f928410e404e` / redis `6006a4c551e1` / livekit `4aa604546c80` / minio `8e4f3d855ffb` 未动（Up 30–45 hours、healthy）。切换后验证：9 URL 端点全 200（API `/health`、`/api/v1/version`，Web `/`、`/login`，FunASR 直连 8010、CosyVoice 直连 8011、sidecar 18010/18011 与 `/health/live`）；未认证 POST `/api/v1/search/queries`、`/api/v1/voice/sessions` 均 401；真实浏览器验收（标题 `AI Learning OS`、首页关键标题与登录控件、未认证 `/api/v1/auth/me` 401 ×2、0 阻塞页面错误）；`production_recovery.py --dry-run` 只读 OK（docker engine 29.7.2、compose config OK、pin 9/9 值不回显、stack 6/6 healthy 健康栈跳过 up、FunASR/CosyVoice healthy untouched leave）；生产监控 34 ok / 0 warn / 0 critical（2026-09-19T03:04:59Z–03:05:01Z **固定源快照口径、非持续状态**——其后 11:15 自然轮 warn-only：仅 API/Web 容器重建预期差异 container-recreated/started_at_changed、六服务五端点仍 healthy，supervisor 交接口径）；审计归档 readiness overall fresh、problems 空（anchor/offline_copy/worm_archive next_due 2026-10-17/2027-03-18/2026-12-18 全 fresh）。生产 env 仅改 `AIOS_IMAGE_TAG` 与 `AIOS_WEB_IMAGE_TAG` 两键为 `m14-60-production`（备份 `artifacts/ops/m14-60-production-cutover/20260919-110341/env.backup` SHA-256 `8CA2DA1F…DD349`、更新后 env SHA-256 `2AEFCE97…933D4`；env 与备份含密钥，回填全程零读取零打开）。源证据 16 文件 / 52,203 bytes 逐文件 SHA-256 锚定（gitignored `.verify/m14-61-production-current-main-cutover/`；不设聚合清单哈希）。诚实边界：部署 API 的 SEARCH/LLM/云 ASR/云 TTS 凭证与端点 11 键全 UNSET（`checked_key_names_only=true`）——不声称真实 provider 冒烟；无 soak / 长稳证据；release readiness / cutover 审批与 Harmony 真机收口仍开放；`production_ready=false` 不变。同步更新 ROADMAP（M14-61 状态更新）与 PROJECT_STATUS 顶部任务结构（M14-60 降级为前一任务）。

- M14-60 Harmony current-main 设备预检（dry-run）证据回填（docs-only，零设备运行、零生产触碰、零代码改动；分支 `docs/m14-60-harmony-current-main-preflight` 基于 `main@1233ef0`（PR #142 merge），本 Claude 回填回合独占 worktree 单 local commit 不 push）：把 supervisor 在 current main 完成的 Harmony 设备预检（PR #139 引入的 `tools/harmony_release` 只读预检工具）只读干跑验证转为可审计仓库证据（证据 `docs/evidence/m14-60-harmony-current-main-preflight/README.md`，唯一入库证据文件）。验证事实：plan 干跑（目标 `127.0.0.1:5555`）mode plan / status planned / exit 0、2 条命令 planned / 0 attempted / 0 executed、`hardware_touched=false`；带 bundle `com.ailearningos.app` 的 plan 干跑 3 planned / 0 attempted / 0 executed；check 门对同目标 blocked、exit 2、failures `signature_report_unreadable` + `target_loopback_forbidden`、0 条命令执行——loopback 目标不可覆盖 fail-closed 拒绝的安全语义实证；`hdc list targets` 仅 `127.0.0.1:15566` 与 `127.0.0.1:5555` 两个 loopback 目标（本机无非 loopback 物理设备）；stderr 0 bytes。源码等价：`2839114..1233ef0` 恰 2 提交（`7e2d54f` docs(android) + `1233ef0` merge PR #142）对 `apps/harmony`/`tools/harmony_release` 区间 diff 为空——预检即 current-main 口径。回填前只读复核：5 个源证据文件逐文件 SHA-256 锚定（plan 5,067 bytes / `12bd5454…b496`、plan-with-bundle 5,075 bytes / `854ffa38…4a95`、check 3,100 bytes / `acaabc5b…8e0c`、hdc-list-targets 33 bytes / `091c7de8…e0f0`、stderr 0 bytes / 空串标准值；不设聚合清单哈希）。诚实边界：无 AGC / 签名 / 签名 HAP、无非 loopback 物理真机、零设备命令执行（plan 与 check 均 0 executed——无设备身份/日志采集、无安装/卸载、无运行时验收）、零生产访问；`production_ready=false` 不变。同步更新 ROADMAP（M14-60 状态更新）与 PROJECT_STATUS 顶部任务结构（M14-59 降级为前一任务）。

- M14-59 Android current-main 真机物理冒烟证据回填（docs-only，零设备运行、零生产触碰、零代码改动；分支 `docs/m14-59-android-current-main-physical-smoke` 基于 `main@028e4bb`（PR #140 merge），本 Claude 回填回合独占 worktree 单 local commit 不 push）：把 supervisor 于 2026-09-19 04:03:13–04:05:34（GMT+8，duration 140.267316 s、exit_code 0）在验证 worktree（detached `main@38de33f`，PR #139 squash，接手时 tracked-clean，与回填同 worktree）完成的第三次 Android current-main 真机物理冒烟转为可审计仓库证据（证据 `docs/evidence/m14-59-android-current-main-physical-smoke/README.md`，唯一入库证据文件）。冒烟判定 **PASS**：Huawei MGA-AL00（serial `EYFBB22923201473`）、被测包 `com.ailearningos.app`、18/18 阶段全 passed、mock 契约 19 expected / 0 unexpected / 19 total（17 GET + 2 POST，task-owned mock 仅绑宿主 `127.0.0.1:8110` 经 `adb reverse` 通道，零生产请求）、logcat 4,744 行 fatal/ANR/本包 crash 全 0、`has_blocking_issue=false`（`androidruntime_crash_count=42` 为 uiautomator 工具进程 I/D 级噪音，E 级 AndroidRuntime 0 行）。源码等价：`38de33f..028e4bb` 恰 2 提交，对 `apps/android`/`tools/android_smoke`/`tests/android_smoke` 区间 diff 为空——冒烟即 current-main 口径。回填前独立复核（只读、不重跑设备）：源证据 19 文件 / 1,815,238 bytes 逐文件 SHA-256 重derive + 确定性聚合清单 SHA-256 `74cc3883…a8708f`、summary.json 3,455 bytes / `b480c774…1dce`（`"passed"` 恰 18 处）、APK 11,454,463 bytes / `da54763f…c570`（与 M13-04/M14-48/M14-50 已归档哈希相同，构建可复现）；与 M14-50 已归档 run 以 summary 哈希、logcat 4,744 vs 5,291 行、duration、执行窗口、mock 端口 8110 vs 8100 区分（本 run 无 REPORT.md；8 份布局 XML 中 7 份与 M14-50 逐字节相同，仅 05 因端口差异）。诚实边界：本冒烟仅证明 USB 真机 loopback mock 回归口径——不证明真实 provider / 生产 API / 生产 DB / 云语音检索 LLM / 长期稳定性；`production_ready=false` 不变。同步更新 ROADMAP（M14-59 状态更新）与 PROJECT_STATUS 顶部任务结构（M14-54 降级为前一任务）。

- M14-54 审计归档调度器生产验收证据回填（docs-only，零代码/测试/工作流改动、零生产触碰、本回填回合零调度器操作；分支 `docs/m14-54-audit-archive-scheduler-production` 基于 `main@5ab05c3`（PR #136 merge，merge 后 main CI run `35362172745` 五项 job 全部 success），本 Claude 回填回合独占 worktree 单 local commit 不 push）：把 supervisor 于 2026-09-18 在 canonical main 检出完成的审计归档调度器真实 Task Scheduler 生产验收转为可审计仓库证据（证据 `docs/evidence/m14-54-audit-archive-scheduler-production/README.md`，唯一入库证据文件）。验收事实：`plan` 全部 repo/VBS/venv/readiness 预检通过且初始 status `missing`；exact-owned `install` 携一字不差确认短语在**非提权** supervisor shell 成功注册隐藏每日任务 `AIOS-Audit-Archive-Readiness`（安装后 status=installed、State Ready、初始 LastTaskResult 267011、NextRunTime 2026-09-19T00:00:00+08:00）；真实调度**负路径**（2026-09-18T23:31:30+08:00，state/policy 缺席）LastTaskResult=2、仅创建 canonical gitignored 工件目录、无报告——fail-closed 缺输入行为验证；手工物化 canonical schema-v1 输入（state.json 896 bytes / policy.json 164 bytes，30/90/180 天间隔 + 24h 宽限，内容源自已验证的 M14-42/M14-43/M14-49 事实）后真实调度**正路径**（2026-09-18T23:32:07+08:00）LastTaskResult=0，readiness.json 955 bytes 与 `.sha256` sidecar 匹配、overall fresh、problems 空、全部任务 fresh（报告/输入 SHA-256 全锚定于证据 README）；终态任务 installed/exact-owned、tracked main 树 clean。诚实边界：state/policy 为手工物化样本（自动维持输入的 updater 仍缺位，后续真实运维依赖）；不声称审计归档本身已执行、未触碰 WORM/离线/S3/provider/Docker/生产数据；`production_ready=false` 不变。同步更新 ROADMAP（M14-54 状态更新）、PROJECT_STATUS 顶部任务结构（M14-53 降级为前一任务）与 `tools/ops/README.md`（M14-53 章节追加生产验收段）。

- M14-53 审计归档调度面 readiness 管理器（开发切片，零真实 schtasks 读/写、零生产触碰；分支 `ops/m14-53-audit-archive-scheduling` 基于 `main@92c8abc`（PR #135 merge），本 Claude 开发回合独占 worktree 单 local commit 不 push，remote 发布/CI/合并由 Codex 负责）：新增 `tools/ops/audit_archive_task.py`（Windows Task Scheduler readiness 管理器，单文件纯标准库）、`tools/ops/run_audit_archive_readiness_silent.vbs`（隐藏调度 wrapper）与 `services/api/tests/test_audit_archive_task.py`（53 项聚焦契约测试，全部经注入 FakeSchtasks）。**只管理调度 readiness，不实现/不执行审计归档本身**：管理隐藏每日计划任务 `AIOS-Audit-Archive-Readiness`（URI `urn:aios:m14-53:audit-archive-readiness` + Description 精确归属标记；TimeTrigger 重复间隔 `P1D` 无限期；`Hidden=true`、`InteractiveToken`/`LeastPrivilege`、`IgnoreNew`、`StartWhenAvailable=true`、`ExecutionTimeLimit=PT30M`、电池不禁启不停；Action `wscript.exe //B //Nologo "<repo>\tools\ops\run_audit_archive_readiness_silent.vbs"`、cwd=仓库根），把 M14-51 就绪 CLI 经 VBS 挂到每日触发，恒用 repo venv Python + canonical gitignored state/policy/output、不传 `--now`。纪律：结构性白名单门仅放行四形态 schtasks 命令（`/Run`/`/Change`/`/End`/带 `/F` 的 `/Create` 等一律执行前拒绝；plan/status/generate 恒只读门=零调度器改动）；install/uninstall 各需 `--confirm "EXECUTE AUDIT ARCHIVE READINESS SCHEDULER CHANGE"` 一字不差否则零调用；绝不覆盖同名任务（预检+双重 missing 复核+安装后 exact-owned 复查）；uninstall 仅删精确拥有任务（五态 installed/missing/foreign/malformed/unknown，其余零删除、missing 幂等）；exact-owned 校验含 URI 归一化条件认可 + 全字段逐项精确 + **结构收紧**（Task 根元素精确，恰好一个 Exec/TimeTrigger/Principal，多余条目一律 malformed 拒绝）；XML 生成/导出/临时件均为 UTF-16 with BOM 字节且落盘回读复核；`/XML` 四字节形态严格解码，解析前拒 DOCTYPE/ENTITY；零 env/零网络/零 `--python` 覆盖（源码契约测试锁定）。监督者（Codex）四项修正全部落实：① VBS canonical 工件目录逐级创建（`.verify` → `.verify\artifacts` → 叶子；干净 checkout 下 CreateFolder 非递归失败——专项测试锁定 + 专用退出码 5）；② 测试文件去除 Windows 绝对路径字面量；③ exact-owned 结构收紧 + 专项 malformed 测试；④ 文档补齐并重跑全部验证；⑤ 真实 supervisor cscript 干净仓库语法探针修正——VBS 内容/注释全 ASCII 重写（非 ASCII 注释在 cscript 默认代码页下编译失败 missing statement，任何预检前即失败；ASCII+LF 解析安全）+ `artifactsDir` 恰三级 stepwise `BuildPath` 构建（消除多余嵌套的 invalid BuildPath arguments），新增 `isascii()` 与精确构建形态契约。验证（canonical venv）：聚焦 **53 passed**、scheduler+readiness 联跑 **78 passed**（零回归）、`ruff check services/api tools/ops/audit_archive_task.py` 全过、双文件 `py_compile` 通过、`git diff --check` 干净。诚实边界：开发全程零真实调度器交互（全部 Fake 注入）、零安装/零卸载/零注册、未运行真实 readiness/归档、未接触 WORM/离线/S3/provider/Docker/生产，实际注册 supervisor-only；`pass` 不等于 production ready，`production_ready=false` 不变。证据 `docs/evidence/m14-53-audit-archive-scheduling/README.md`，同步更新 `tools/ops/README.md`（标题行 + 新工具章节）、ROADMAP（M14-53 状态更新）与 PROJECT_STATUS 顶部任务结构（M14-52 降级为前一任务）。

- M14-52 移动端验证证据回填（docs-only 上下文损坏恢复回合，零设备运行、零生产触碰、零代码改动；分支 `docs/m14-52-mobile-harmony-evidence-backfill` 基于 `main@fba3bb1`（PR #134 merge），本 Claude 回填回合独占 worktree 单 local commit 不 push）：把 supervisor 于 2026-09-18 在独立验证 worktree（detached `main@b9e8cc8ec7a5e158f1e99468b60b24a27a648c19`，PR #129 merge，起始 tracked-clean）完成的两轮移动端验证转为可审计仓库证据，两组证据各自独立入库 README。**Harmony Stage C 模拟器终验**（源 gitignored `.verify/m14-50-harmony-emulator-stage-c/`）：六项 phase 全 PASS——URL 持久化（真实 UI 长按→全选→剪切→输入→保存 `http://10.0.2.2:8765/`，post-save dump 确认 TextInput 与状态行）、五 pane 正向（Home/Study/Search/Voice/Governance 对 task-owned mock `aios-mock-android-smoke` v0.12.5-mock 渲染服务地址与 mock 数据、无 pane 卡加载）、受控 mock 停机→Study 出真实错误态+「重试」→新 mock 起后真实点击重试→三篇论文 ≤10 s 恢复且全程无 App 重启、稳定性/故障扫描（hilog dump 883,213 bytes 中 `cppcrash`/`jscrash`/`appfreeze`/`FaultLog` 计数全 0）、卸载证明（`bm dump -n` not-found + `bm dump -a` 0 次 ailearningos）、task-owned mock 树三 PID 终结且 `:8765` 监听归零；App PID **30005**（uid 20020069）贯穿全部 phase 稳定无重启；被测 HAP `entry-default-unsigned.hap` 188,984 bytes、SHA-256 `9d1b9609017f2b10e675c280f2ec04ef003b7b17b3e9591c4d57207e37534acb`（未签名、cleanup 时点复算一致）；模拟器保持运行，未触碰其他设备/进程。**Android current-main 真机第二次物理冒烟**（源 gitignored `.verify/android-smoke-20260918-main-d613667/`，同日独立于已归档首次冒烟）：2026-09-18 12:22:43–12:25:01 GMT+8（duration 138.344335 s、exit_code 0）、Huawei MGA-AL00 serial `EYFBB22923201473`、**18/18 阶段全 passed**、mock 契约 **19 expected / 0 unexpected / 19 total**（零生产请求）、logcat 5,291 行 fatal/anr/package_crash 全 0（`androidruntime_crash_count=49` 为 uiautomator 工具进程 I/D 级噪音、E 级 AndroidRuntime 为 0）、收尾 `adb reverse --list` 空、App 保留；APK 11,454,463 bytes、SHA-256 `da54763fd63454aaa80f3d00dac1f1bffeec6d534070cd1d9a34bbb89687c570`（与 M13-04/M14-48/首次冒烟同哈希，构建可复现）；与首次冒烟区分事实：summary.json 哈希 `f69c8e4d…418b` vs `fccca9a2…0496`、logcat 5,291 vs 5,769 行、duration 138.344 vs 135.092 s、执行窗口 UTC 04:22–04:25 vs 02:58–03:01。回填前独立复核（只读、不重跑设备）：Android 源 20 文件 / 1,885,407 bytes 逐文件 SHA-256 重derive + 确定性聚合清单 SHA-256 `a7a35fcd78bf8c112b25372bbd05317da90d80c25ae855d092630b21cb24e393`、summary.json 3,455 bytes / `"passed"` 恰 18 处、mock_requests.log 2,581 bytes / 19 行、logcat 行数实测一致、REPORT.md 3,407 bytes；Harmony Stage C 事实对源 REPORT 与工件逐项复核一致；git 区间核验 `b9e8cc8..fba3bb1` 10 提交对 `apps/harmony`/`apps/android`/`tools/harmony_release`/`tools/android_smoke`/`tests/android_smoke` 区间 diff 为空（验证源码与回填基线一致）。诚实边界：Harmony 侧 mock-only + 未签名模拟器路径（无 AGC/签名/真机）、Android 侧 USB 真机 loopback mock 回归口径——均不构成真实 provider / 生产 API / 生产 DB / 长稳 / 生产就绪证明；`production_ready=false` 不变。证据 `docs/evidence/m14-50-harmony-emulator-stage-c/README.md` 与 `docs/evidence/m14-50-android-current-main-physical-smoke/README.md`（各为该验证唯一入库证据文件，原始产物 gitignored 不入库），同步更新 ROADMAP（M14-52 状态更新）与 PROJECT_STATUS 顶部任务结构（M14-51 降级为前一任务）。

- M14-51 审计归档就绪报告 CLI（开发切片，零生产触碰、零调度器读改、零 WORM/离线访问；分支 `ops/m14-51-audit-readiness-input` 基于 `main@965eb91`（PR #133 merge），本 Claude 开发回合独占 worktree 单 local commit 不 push，remote 发布/CI/合并由 Codex 负责）：新增 fail-closed `tools/ops/audit_archive_readiness.py`（单文件纯标准库）与 `services/api/tests/test_audit_archive_readiness.py`（合计 978 行）——M14-50 已合并纯评估器 `audit_archive_scheduler.evaluate_readiness`（PR #132）的薄 CLI 封装，评估语义零新增零改动。**local-only 文件输入/报告输出**：读两个本地 schema-v1 文档（`--state`/`--policy`，仅普通文件，缺失/目录/symlink/不安全路径拒绝；单文档 1 MiB 上限读前后双检；严格 UTF-8 + 严格 JSON——重复键/`NaN`/`Infinity`/非 object 拒绝；输入绝不变异），就 `--now`（缺省当前 UTC，只解析 tz-aware ISO 8601）逐任务确定性分类，原子写 canonical 就绪报告（排序键、紧凑分隔符、恰好一个尾换行、二进制模式免疫 Windows 换行翻译——同输入 + 同 `--now` 字节相同）+ `<output>.sha256` sidecar（`<report-sha256>  <output-basename>\n`）——两者经 temp + `os.replace` 原子替换，写失败清 temp 非零退出零残骸；输出、sidecar 及其 tmp 中间路径绝不覆盖任一输入（supervisor review 落实的 tmp 路径 input-collision 守卫有专项回归测试）；绝不创建目录；报告只记逻辑 role + basename + 字节数 + SHA-256，绝不记绝对本地路径。退出码 `0` 成功生成报告（含 readiness 判 `due`/`overdue`/`blocked`——状态在报告 `overall` 字段）/ `2` 一切 usage/输入/输出失败。纪律：FS 与时钟全注入、零网络、零 env 访问、零子进程、零 DB/S3（源码契约测试锁定）。验证：聚焦套件 **44 passed**（FakeFS + `tmp_path` 真实盘双轨）、scheduler+readiness 联跑 **78 passed**、worm 邻居回归 `test_audit_anchor_archive.py` + `test_audit_worm_offline_copy.py` **270 passed**（零回归）、`ruff check services/api` 全过、两文件 `py_compile` 通过、`git diff --check` 干净、staged 新增行 secret 扫描 0 命中。诚实边界：全部验证为合成文档 + 临时文件，未跑真实调度链路/真实锚链状态；不自动发现证据、不集成 Windows Task Scheduler、不接触 WORM/离线存储、不执行生产、不访问任何 provider；`pass` 不等于 production ready，`production_ready=false` 不变。证据 `docs/evidence/m14-51-audit-readiness-input/README.md`，同步更新 `tools/ops/README.md`（标题行 + 新工具章节）、ROADMAP（M14-51 状态更新）与 PROJECT_STATUS 顶部任务结构（M14-50 Harmony 回填降级为前一任务）。

- M14-50 Harmony 模拟器 Stage B 交互验证证据回填（docs-only，零设备运行、零生产触碰、零代码改动；分支 `docs/m14-50-harmony-stage-b-backfill` 基于 `main@d613667`，PR #131 merge）：回填 supervisor 于 2026-09-18 11:54–12:01（GMT+8）在验证 worktree `m14-50-harmony-current-smoke`（detached `main@b9e8cc8ec7a5e158f1e99468b60b24a27a648c19`，PR #129 merge，起始 clean）完成的 Stage B 判定 **PASS**。`b9e8cc8..d613667` 共 6 提交（全为 docs + 归档调度器工具/测试），对 `apps/harmony`/`tools/harmony_release` 区间 diff 为空——验证源码与回填基线一致。核心事实（gitignored `.verify/m14-50-harmony-emulator-stage-b/`）：预构建未签名 HAP `entry-default-unsigned.hap` 188,984 bytes、SHA-256 `9d1b9609017f2b10e675c280f2ec04ef003b7b17b3e9591c4d57207e37534acb`（回填回合 certutil 独立重哈希一致；与 Stage A 移动端冒烟回填同一 HAP）普通 `hdc install -r` 即成功（无签名、无绕行），bundle `com.ailearningos.app` v1.0.0 确认；全程唯一目标 `127.0.0.1:5555`（所有 hdc 调用带 `-t`）；PID 3198（uid 20020069）单进程稳定无重启，Mission #43 focused，生命周期 onCreate→onWindowStageCreate→onForeground→WMSFocus→首帧→pages/Index；六个 tab（首页/学习/搜索/语音/设置/治理）经 `uinput -T -c` 真实点击，7 份 dumpLayout 哈希/尺寸互异（tab6 重试后转储同尺寸异哈希，布局确有变化）；治理页「重试」点击（12:00:29）触发全新 `GET /api/v1/version`（PID 3198 BUSSINESS_ISSUE_HTTP `effective_method:"GET"`、`curl_code:7`/`os_errno:111`、NETSTACK `errCode:2300007`；URL 在 hilog 中以 netstack CHR 逐字符隔星脱敏骨架呈现，明文 `api/v1` 0 次出现，掩码逐位还原+时间戳/PID/方法互证）；`127.0.0.1:8000` 在模拟器内解析到模拟器自身 → 全程预期 `2300007` 连接拒绝（只读失败态正确展示，未改任何 API base URL，host 侧 8000 从未被本验证接触）；hilog 全缓冲 `cppcrash`/`jscrash`/`appfreeze`/`FaultLog` 全 0，faultlogger 目录为空（freeze/ shell 无权限列出，如实记录，hilog 扫描补偿）；卸载后 `bm dump` 错误输出与安装前逐字节相同（bundle 不存在验证）、无残留进程、模拟器保持运行。独立复核：源证据 44 文件 / 4,190,967 bytes 逐文件 SHA-256 全锚定 + 确定性聚合清单 SHA-256 `3ff6f7b5ac951fc4baf9f1a2ec2942afdc71524717fccdd52d2aac52d01a9f09`（回填回合只读重derive 一致），关键原始产物（安装/卸载输出、PID 行、崩溃计数、时间线）抽查全吻合。诚实边界：无成功 API 数据渲染（模拟器内服务器不可达）、无 tab 栏动画验证、无深层流程（考试查询/设置保存未执行）、无签名/AGC/Harmony 真机、`see_image` 无文字描述（dumpLayout ground truth + 截屏留档）、治理「审计日志」区块在折叠线下未直接观测；`production_ready=false` 不变。证据 `docs/evidence/m14-50-harmony-emulator-stage-b/README.md`。

- M14-50 移动端 current-main 冒烟证据回填（docs-only，零设备运行、零生产触碰、零代码改动；分支 `docs/m14-50-mobile-smoke-backfill` 基于 `main@15580f2`，PR #130 merge）：回填 supervisor 于 2026-09-18 在两个独立验证 worktree（均 detached `main@b9e8cc8ec7a5e158f1e99468b60b24a27a648c19`，PR #129 merge）完成的移动端双冒烟。`b9e8cc8..15580f2` 仅 2 个 docs 提交（`849f49f` + merge），对 `apps/harmony`/`apps/android`/`tools/harmony_release` 区间 diff 为空——移动端源码与验证基线一致。Harmony（gitignored `.verify/m14-50-harmony-current-smoke/`，模拟器 `127.0.0.1:5555` 单目标、无 discovery）：release build ok；HAP `entry-default-unsigned.hap` 188,984 bytes、SHA-256 `9d1b9609017f2b10e675c280f2ec04ef003b7b17b3e9591c4d57207e37534acb`（未签名、零签名材料、`signedness_verified: false`；与 M13-16 的 452,446 bytes 尺寸差已解释——对方含 sourceMaps.map 119,689 + modules.abc 328,372，当前无 source map、modules.abc 184,708，`7c0f7c2..b9e8cc8` 无源码 diff）；device smoke `--confirm-mutation` 6/6 命令（install → 启动 EntryAbility → dumpLayout+recv → force-stop → uninstall）；layout 2,708 节点/53,798 bytes/SHA-256 `B31AECB7…CC2F1`，与 M13-16 语义对比 82 节点/26 文本节点结构一致（23 个字节相同、3 个仅时钟 `08:31`→`11:00`）；hilog 882,948 bytes，cppcrash/jscrash/appfreeze/FaultLog 全 0；卸载后 `bm dump` 证实 bundle 不存在；模拟器保持运行（修正轮已删除无凭据的主屏恢复声明）。Android（gitignored `.verify/android-smoke/`，USB 真机 Huawei MGA-AL00 serial `EYFBB22923201473`）：APK `app-debug.apk` 11,454,463 bytes、SHA-256 `da54763fd63454aaa80f3d00dac1f1bffeec6d534070cd1d9a34bbb89687c570`（与 M13-04/M14-48 归档哈希相同，构建可复现）；`overall_status=passed`（135.09s）、18/18 阶段、mock 契约 19 expected / 0 unexpected / 19 total、logcat FATAL 0 / ANR 0 / 本包 crash 0（`androidruntime_crash_count=47` 为 uiautomator 诊断噪音）、收尾 `adb reverse --list` 空、App 按物理冒烟 teardown 策略保留。回填前独立复核：HAP/APK 哈希与字节数实测一致；Harmony 清单 11/11、Android 清单 19/19（含 `summary.json` SHA-256 `fccca9a2…0496`）逐条重验全 OK（两清单 CRLF 行尾，核验需 `tr -d '\r'`）；secret 扫描通过。诚实边界：Harmony 仅为模拟器 + 未签名 HAP（无 AGC、无真实签名、无真机）；Android 仅为 USB 真机 loopback mock 回归口径——均不构成真实 provider / 生产 API / 生产 DB / 云语音检索 LLM / 长稳 / 生产就绪证明；`production_ready=false` 不变。证据 `docs/evidence/m14-50-current-main-mobile-smoke/README.md`。

- M14-49 审计锚点 WORM 离线第二副本真实执行记录（docs-only，零生产触碰、零工具重跑、零 G: 访问；分支 `docs/m14-49-audit-worm-offline-execution` 基于 `main@b9e8cc8`）：回填 supervisor 在真实离线根上完成的 `preflight -> copy -> verify` 闭环（执行窗口 2026-09-18T02:51:22Z–02:52:06Z，执行基点 `main@b9e8cc8`）。工具 `tools/ops/audit_worm_offline_copy.py` 已随 **PR #129** 合并 main（merge commit `b9e8cc8ec7a5e158f1e99468b60b24a27a648c19`、feature commit `2461306`）。三步均 pass、problems=[]：preflight existing absent；copy `offline_verified=true`、`created=true`；verify `offline_verified=true`、existing matching（`audit-anchor.jsonl`/`verify-report.json`/`manifest.json` 三文件全在位）。离线根 `G:\AI-LearningOS-Audit-Offline\worm-root-v1`，根 marker `AIOS-OFFLINE-COPY-ROOT.marker` SHA-256 `0fabda6da8344649d870c050a7bf4ef914e41a5b8b8c57c48767280c008215fa`（内容 + 单个尾随 `0A` 字节经 hexdump 证实）；布局 `audit-anchor/d2bfd877…73aa/` 下 `audit-anchor.jsonl`（SHA-256 `d2bfd877aa94632e6f68932a4d4bef8d963a6eb61aca12de6429c5fb7873aa4e`）、`verify-report.json`（`ff2494a8e922203f2f6ceb140e06922279ec966b47e4ffd9311c844d38fc7ddd`）、`manifest.json`（`fc8886237ea7fb0045aba37bf177cf51167f419937b57e3fdab9d8139cf105f7`）哈希与源逐字节一致。原始快照 gitignored `.verify/m14-49-audit-worm-offline-execution/raw/`，其 MANIFEST.txt 经独立核验 16 条目、0 哈希失配（自身 SHA-256 `dca39fa2e8fa09c7a93a3c135a085619d05bfacc2426dc707a4525102408be83`），secret 扫描通过。文档如实记录介质诚实边界：G: 为独立物理 Disk 1（NVMe UNIS SSD S3 1TB，Healthy）而 D:/E: 同属 Disk 0、F: 为 Ventoy 可移动介质（health warning，未用于本副本）——本副本是独立物理磁盘上的仓库外**在线**第二副本，不是真正断开/可移动轮换/离站介质，不满足严格 3-2-1 的「1 份离线/离站」；真正离线/离站副本、定期归档调度、provider smoke、发布审批、长稳剩余面与 AGC 签名链仍开放，`production_ready=false` 不变。证据 `docs/evidence/m14-49-audit-worm-offline-execution/README.md`。

- M14-44 审计锚点 WORM 真实执行记录（docs-only，零生产触碰；分支 `docs/m14-44-audit-worm-execution-record` 基于 `main@9c21311`）：回填 supervisor 在真实 MinIO Object Lock 桶上的 `preflight -> archive -> verify` 闭环。PR #121 feature head `456181e` CI run `35262666887` 与合并后 main CI run `35263086947` 均 5/5 SUCCESS；源锚 354 bytes / SHA-256 `d2bfd877aa94632e6f68932a4d4bef8d963a6eb61aca12de6429c5fb7873aa4e`；新 bucket `aios-audit-worm` 以 Object Lock 创建，原 `aios-objects` 未修改；对象 key `audit-anchor/<sha256>/audit-anchor.jsonl`、version `dc704b8d-6ebd-4acb-adb2-2135f89bb703`、`COMPLIANCE` 保留至 `2036-09-17T19:10:00Z`；archive 与 verify 均 pass、`worm_verified=true`、problems=[]；archive 报告 SHA-256 `66703e41a9287ea2ab1fdab15eaa778d1db2618664e3cc1cb4c2b3d9b9dc4b96`。文档同时记录 Windows 工作区 CRLF 哈希差异与 Git blob/原始锚文件一致性，避免误判对象漂移。边界：离线第二副本、定期归档调度、provider smoke、发布审批、长稳剩余面与 AGC 签名链仍开放，`production_ready=false` 不变。证据 `docs/evidence/m14-44-audit-worm-execution/README.md`。

- M14-43 审计锚点 WORM/对象锁归档工具（开发切片，零真实 WORM 执行；worktree `ops/m14-43-audit-worm-archive` 基于 `35c0875`，本 Claude 开发回合独占 worktree 单 local commit，remote 发布/CI/合并由 Codex 负责）：新增 fail-closed `tools/ops/audit_anchor_archive.py`（单文件纯标准库 + boto3 懒导入；S3Client/FS/Clock/env 全注入）与 `services/api/tests/test_audit_anchor_archive.py`——把 M14-42 落地的生产审计锚点 JSONL 归档进可验证的 WORM/对象锁桶并证明归档事实。三命令退出码统一 0/2：`preflight` 本地锚链完整校验（与 M14-42 生产端同契约）+ endpoint 策略（公网必须 HTTPS、loopback/RFC1918 可 HTTP、拒绝 userinfo）+ 凭据只认环境变量（缺失零 S3 访问）+ bucket 存在/versioning `Enabled`/Object Lock enabled，全程零写；`archive` 确认短语一字不差 + COMPLIANCE-only + tz-aware 严格未来 retain-until 三道参数门（fractional 秒合法——报告 canonical UTC 表示保留非零微秒，archive→verify 精确往返），内容寻址 key `audit-anchor/<sha256>/audit-anchor.jsonl`，新对象恰好一次条件创建 put（显式 `if_none_match="*"` 经注入协议传递、仅在真实适配器边界映射为 PutObject `IfNoneMatch="*"`——head 判不存在后被并发抢占时服务端拒绝、fail-closed 绝不覆盖竞态写入），已存在对象字节/retention 核验后绝不覆盖，put 后重读字节与元数据任何漂移 fail-closed；`verify` 归档报告 sidecar 哈希核验（空/非 UTF-8/畸形 exit 2 绝不抛异常）+ 报告绑定当前调用事实（跨 bucket/endpoint/失败报告一律拒绝）+ 按记录 version 定向 head/get 逐字节核验。报告名防碰撞：每份报告名带 `secrets.token_hex(16)` CSPRNG 随机后缀（32 位小写 hex = 128 bits，同 command 同秒并发撞名概率约 2**-128；探测与写入非原子，属概率性抗碰撞而非全局互斥），对候选名全部工件后缀做存在性探测（孤儿工件也算碰撞，兜底递增 `-2`/`-3`），绝不覆盖既有报告证据；报告原子写 gitignored `.verify/artifacts/m14-43-audit-worm-archive/`（JSON+MD+`.json.sha256` sidecar，字节模式写盘不受 Windows 换行翻译破坏）；endpoint 只记 host，凭据值/完整 endpoint/原始异常绝不入报告，`redact_secrets` 终防线。S3 API 白名单六类只读/put（源码契约测试锁定无 delete/copy/bucket-config）。supervisor Review Round 1（11 项）+ Round 2（3 项：fractional retain-until、报告名防碰撞、条件创建强化）全部落实。验证：聚焦套件 151 passed（canonical venv）、邻居回归 90 passed/3 skipped、ruff/py_compile/`git diff --check`/diff secret 扫描干净。诚实边界：**零真实 WORM 归档执行**——未连接任何真实 S3/MinIO、未触碰生产，真实 preflight/archive/verify 由 supervisor 在获准窗口进行；契约测试不能替代真实 Object Lock 服务端语义；`pass` 不等于 production ready，`production_ready=false` 不变。新增证据 `docs/evidence/m14-43-audit-worm-archive/README.md`，同步更新 `tools/ops/README.md`（新工具章节）、DEVELOPMENT.md（锚文件 WORM 归档 runbook 节）、ROADMAP（M14-43 完成条目）与 PROJECT_STATUS 顶部任务结构（M14-42 降级为前一任务）。

- M14-41 MinIO 生产卷属主采纳生产闭环回填（docs-only，零代码/零生产触碰；分支 `docs/m14-41-production-adoption-record`）：把 supervisor 获准窗口的真实生产采纳事实回填入库，收口 M14-41 开发切片遗留边界「真实 plan/execute/rollback 生产采纳等待 supervisor 执行」——工具已随 **PR #118 合并 main `5bc74c4`**（合并前跨平台测试修正，PR CI run `35172658746` 五 job 全部通过；本地 Windows 卷+镜像组合测试 233 passed）；合并后 main 真实 `plan` exit 0；真实 `execute` stamp `20260917-020446` 于 2026-09-17T02:05:03Z 判定 pass——root 普查迁移为 uid 1000，备份 `minio-data-backup-20260917-020446.tar`（57344 bytes，SHA-256 `c56298300087f1493f59c257f9f65206231aca10c82a4c7f35a6f3806f8a38b8`）与 tar/.sha256/.manifest/report 工件齐备，MinIO 以容器 `8e4f3d855ffb` 重建（本地 pin 镜像 `sha256:0f1c79afdb0b5fcdd49e385c46bca065f97cdd89917522593b84436a2e61bcd6`）healthy，API `b3e62b355703`/Web `5be2e19db2e7`/LiveKit `49935f127ca0`/Postgres `d17d5a93a079`/Redis `89f3ed0fd02a` 容器 ID 不变且 healthy；采纳后 M14-40 preflight stamp `20260917-020606` 全部检查通过（采纳边界解除）；采纳后 `production_recovery --dry-run` 于合并后 main exit OK（compose config OK、pin 9/9、六服务 healthy、健康栈跳过 up、FunASR/CosyVoice managed-running health 200 且未触碰）。诚实边界：rollback 未在真实生产演练（仅契约测试覆盖）；execute pass 与 preflight pass 不等于 production_ready，`production_ready=false` 不变。更新 `docs/evidence/m14-41-minio-volume-adoption/README.md`（生产采纳章节 + 边界收口）、PROJECT_STATUS（当前任务收口）、ROADMAP（M14-41 条目生产闭环 + MinIO 未决项收口为仅长期替代评估）与 `tools/ops/README.md`（M14-41 章节状态）。

- M14-41 MinIO 生产数据卷属主采纳工具（root → uid 1000，plan/execute/rollback；worktree `ops/m14-41-minio-volume-adoption` 单 local commit，remote 发布/CI/合并由 Codex 负责——开发时点状态；生产采纳已由上方回填条目收口）：新增 fail-closed `tools/ops/minio_volume_adoption.py`（纯标准库）与 `services/api/tests/test_minio_volume_adoption.py`（106 项契约测试）——chown 前强制 tar + SHA-256 + manifest 备份，rollback 先校验备份工件与镜像 ID（不符即拒绝）；仅 MinIO 容器被停止/重建，其余五容器只读基线采集；一次性 helper 容器 `--user 0:0` + 最小化挂载；停止容器前 compose/env 元数据门禁（--env-file + --profile local）；工件路径 fail-closed（含符号链接组件检查）；argv token 白名单（未知参数一律拒绝）。验证：卷采纳套件 106 + 镜像采纳套件 127 + Codex 合并 233 passed，ruff/py_compile/`git diff --check` 干净。开发全程零 Docker/零生产（mock 契约测试）。新增证据 `docs/evidence/m14-41-minio-volume-adoption/README.md`，同步更新 `tools/ops/README.md`（新工具章节）、ROADMAP（M14-41 完成条目）与 PROJECT_STATUS 顶部任务结构（M14-40 降级为前一任务）。

- M14-40 MinIO 本地镜像采纳预检工具 build/smoke/preflight 三模式（分支 `ops/m14-40-minio-local-adoption` 基于 `main@0e4f5c5`（PR #116 merge），本 Claude 开发回合独占 worktree 单 local commit，remote 发布/CI/合并由 Codex 负责——开发时点状态；零 Docker/生产操作）：新增 `tools/ops/minio_image_adoption.py`（纯标准库）与 `services/api/tests/test_minio_image_adoption.py`（120 项契约测试）——M14-39 遗留「minio 自建镜像仍未本机构建/采纳」的接续工具切片。三模式各默认 plan（零执行），真实执行需 `--execute` + 模式专属精确确认短语（`EXECUTE MINIO IMAGE BUILD`/`EXECUTE MINIO IMAGE SMOKE`/`EXECUTE MINIO PREFLIGHT`，一字不差）：build=恰好一次 docker build（只构建 compose 锚定 `aios/minio:RELEASE.2025-10-15T17-29-55Z`，pin commit 四处交叉锁定；可选 `AIOS_MINIO_BUILD_HTTPS_PROXY` 仅 socks5h/socks5/http/https + host[:port]、端口 1–65535 语义校验，只向构建传 Docker 预定义 `HTTPS_PROXY` build arg——零 GOPROXY/Dockerfile/pin 改动）；smoke=严格 `aios-m14-40-` 前缀生成式一次性容器/卷名、loopback 19000/19001、uid 1000 数据探针、finally 精确清理恰两名（清理失败即整体失败）、绝不读取 env secret（含 `infra/env.production-recovery`）；preflight=只读生产盘点（镜像元数据与运行时 uid/版本、compose/Dockerfile 锚点、六容器健康、生产卷 driver/size/递归 UID 普查——卷探针恒 `:ro` 挂 `--network none` 一次性 `--rm` helper、绝不写生产卷），采纳判定 fail-closed：镜像缺失/user/entrypoint/version 不符/卷属主非 uid 1000 或普查不确定/栈非全健康 → adoption=blocked。全局：`--project` 仅 `aios-m14-03-production-rehearsal`；生产面严格只读（零 compose mutation/pull/stop/restart/remove/exec/env-secret-read）；每个 docker argv 固定结构白名单，偏离执行前拒绝；报告 schema v1 JSON+MD 落 gitignored `.verify/artifacts/m14-40-minio-image-adoption/`；退出码统一 0 成功/2 一切失败（fail-closed）。真实构建尝试如实入档：2026-09-16T12:51:06Z 无代理直接构建 468.7s 于 Go module 拉取阶段失败（proxy.golang.org connection refused，docker build rc=1——gitignored build-20260916-125106.json/.md），代理重试路径已备；真实代理构建、一次性冒烟、真实只读 preflight、push/PR/CI 待 supervisor 执行，不宣称通过。验证：全量 services/api 3045 passed/33 skipped、聚焦 120 passed、邻居复验（selfbuild/recovery/compose/backup 四套件）91 passed/3 skipped、ruff/py_compile/`git diff --check`/secret 扫描/代理端口穷尽检查全过。诚实边界：adoption=pass ≠ 生产就绪，`production_ready=false` 不变；不把自建镜像采纳进生产、零数据迁移（minio-data root→uid 1000 迁移 + `up -d --no-build` 固化为后续受控任务）。新增证据 `docs/evidence/m14-40-minio-local-image/README.md`，同步更新 `tools/ops/README.md`（新工具章节）、ROADMAP（M14-40 完成条目）与 PROJECT_STATUS 顶部任务结构（M14-39 降级为前一任务）。

- M14-39 production_recovery 健康栈跳过 up + up 前本地镜像预检（恢复边界固化；分支 `fix/m14-39-recovery-minio-preflight` 基于 `main@7f1fe91`（PR #115 merge），本 Claude 开发回合独占 worktree 单 local commit，remote 发布/CI/合并由 Codex 负责——开发时点状态）：修复 `production_recovery --dry-run` 被本机缺失 `aios/minio:RELEASE.2025-10-15T17-29-55Z` 自建镜像（M14-13，registry 不可拉取）阻塞——生产栈六容器均 healthy 而旧语义在 pin 9/9 后无条件 `compose up -d --no-build --dry-run` 计划 Recreate api/livekit/minio 因缺镜像 rc=1（M14-23 起既有、M14-38 记录在案的诚实边界）；手工验证 no-recreate+pull never 可 rc=0 但隐藏计划重建，评估后不采纳。`tools/ops/production_recovery.py` 修法：① pin 通过后 up 前只读 stack health 快照（`compose ps --format json`）——六服务全部 healthy/running 时 dry-run 与 enforce **一致跳过 compose up**（明确输出「健康栈无需 up」，继续语音调和与最终判定；startup recovery 恢复健康、不做部署/config drift 收敛，拓扑变更由 M14-38 `tools/ops/livekit_lan_cutover.py` 显式执行）；② 六服务缺失或不健康时保留原唯一 up 语义 `up -d --no-build`（dry-run 附加原生 `--dry-run`）——不加 `--no-deps`、不加 `--no-recreate`、不隐藏漂移；③ up 前只读本地镜像预检（仅 up 路径触发）：新增 `LOCAL_BUILD_IMAGE_REFS` 常量（现仅 aios/minio:<RELEASE>，与 compose `image:` 锚点契约测试交叉锁定）逐个 `docker image inspect`（零 pull/build/stop/restart；探测失败同样按缺失）——缺失且栈非全健康 → 输出固定词汇 `minio-local-image-missing` 并在 up 之前 fail-closed（enforce 立即退出 1、dry-run 退出码镜像 enforce 拒绝，绝不 pull/build）；④ 健康栈跳过 up 即不触发预检（本机缺镜像 + 栈健康 → dry-run 绿灯）。不变量：PIN_KEYS 九键与 pin 语义零改动、不改生产 env、不输出 secret、单文件纯标准库 + Runner/RunLog 注入风格、新增 `stack_health_gaps` 单一健康缺口判定口径（`wait_stack_healthy` 复用）、M14-38 `compose_up_limited` 的 `up -d --no-build --no-deps api livekit` 语义与复用面零改动；源码契约禁词扩展（`--no-deps`/`--no-recreate`/pull/build 字面量绝不出现于恢复工具）。TDD：`services/api/tests/test_production_recovery.py` +10 项契约测试（全健康跳过 up 双模式、非全健康唯一 up 语义、MinIO 缺镜像+非全健康 fail-closed 双模式、健康栈+缺镜像仍 OK、健康快照只读、预检只读+固定词汇、常量与 compose 锚点交叉锁定、`stack_health_gaps` 纯函数、M14-38 九键/复用面不回归），既有 e2e 按新语义收窄。真实验证全程只读：主仓 venv 真实 dry-run **exit 0**（pin 9/9、六服务健康快照、零 up 构造、funasr/cosyvoice leave、最终 OK——旧语义同栈将在 pin 9/9 后 rc=1）；验证前后 `docker ps` 生产六容器 ID/时长/状态完全不变；只读实证本机确缺 aios/minio 镜像；聚焦 `test_production_recovery.py + test_livekit_lan_cutover.py` 92 passed（63+29）、全量 services/api 2929 passed/0 failed/33 skipped（3:42）、ruff/py_compile/`git diff --check`/增行 secret 扫描全过。诚实边界：minio 自建镜像仍未在本机构建/采纳（预检只把失败提前为可见拒绝——栈真实非全健康需重建 minio 时仍 fail-closed，人工构建镜像与 minio-data 卷属主迁移另办）；`minio-local-image-missing` 真实 Docker 路径与 enforce 真实执行未在本机触发（契约测试双模式覆盖）；不构成 `production_ready=true` 依据，全局 `production_ready=false` 不变。新增证据 `docs/evidence/m14-39-recovery-healthy-skip/README.md`，同步更新 `tools/ops/README.md`（流程 4/退出码）、ROADMAP（M14-39 完成条目 + M14-38 遗留 dry-run 阻塞收口标注 + MinIO 未决项更新）与 PROJECT_STATUS 顶部任务结构（M14-38 降级为前一任务并收口 PR #115 合并事实）；原始日志 gitignored `artifacts/recovery/recovery-20260916-192131.log` 不入库。

- M14-38 LiveKit LAN cutover 生产收口（执行事实回填 + 工具固化；分支 `ops/m14-38-livekit-lan-cutover` 基于 `main@902dca2`（PR #114 merge），本 Claude 开发回合独占 worktree 单 local commit，remote 发布/CI/合并由 Codex 负责——开发时点状态）：supervisor 已于 2026-09-16 在生产彩排栈真实执行 LiveKit LAN cutover——信令/媒体面切本机 LAN IP `192.168.8.3`（`infra/env.production-recovery`（gitignored）原子更新 `AIOS_LIVEKIT_BIND_IP`/`AIOS_PUBLIC_LIVEKIT_URL` 两键，`AIOS_BIND_IP` 未动仍 loopback——M14-37 媒体面独立绑定能力落地），切换前备份 `artifacts/ops/livekit-cutover/20260916-122542-env.backup`，最小范围重建仅 api/livekit 两容器（web/redis/postgres/minio 未触碰）六容器 healthy，API 实测 `ws_url=ws://192.168.8.3:7880`，**真实默认浏览器 3/3 通过**（default 模式绝不注入 loopback flag——M14-35 遗留 loopback 间歇性 ICE 失败随之收口），切换后只读监控 34 ok/0 warn/0 critical；本回合零生产操作，交付三面代码收口：① `infra/verify_web_livekit_client.py` LiveKit 信令探测去硬编码（契约派生优先——由 `POST /api/v1/voice/token` 响应 ws_url 派生同源健康 URL，loopback/LAN 两类拓扑零改动覆盖；`AIOS_PUBLIC_LIVEKIT_URL` 显式 override 严格校验，空串/非法 ENV-BLOCKED fail-closed），契约测试 72/72；② production recovery pin 六→九键（新增拓扑键 `AIOS_BIND_IP`/`AIOS_LIVEKIT_BIND_IP`/`AIOS_PUBLIC_LIVEKIT_URL`——防恢复路径把 LAN 拓扑静默重建回 loopback；在线事实取 api 容器 env 与 `docker port livekit 7880` 宿主绑定段，空串也是事实，输出恒仅键名），`infra/env.production-recovery.example` 模板同步九键，契约测试 53/53；③ 新增 `tools/ops/livekit_lan_cutover.py`（533 行）cutover/rollback 可重复 runbook 工具（plan 只读 delta 预览且恒零文件系统写——main 级不建 artifacts 目录、不写日志文件，stdout 照常；apply：gate→备份+sha256→原子更新仅拓扑键→compose config 校验失败即恢复零重建→up -d --no-build --no-deps 仅 api livekit（--no-deps 隔断 compose 依赖解析，绝不连带重建 depends_on 依赖）→九键复核必须全绿；rollback：伴生 sha256 校验先行（路径由备份名 -env.backup→-env.sha256 推导；缺失/格式非法/文件名不匹配/哈希不匹配任一即拒绝且零副作用——不读备份 pin 值、不建 safety 备份、不调 Docker、不写 env）→备份九键校验→回滚前快照→原子恢复→同样最小范围重建+复核；执行门 `--confirm-rebuild rebuild-api-livekit` 精确值；源码契约锁定绝不 stop/rm/kill/down/restart/reset/--build、绝不触碰 web/redis/postgres/minio、secret 永不落日志），契约测试 29/29。本地验证：聚焦三文件 154 passed（72+53+29）、全量 services/api 2919 passed/0 failed/33 skipped（3:35）、ruff All checks passed、`py_compile` 通过、`git diff --check` 干净、增行 secret 扫描 0 凭据。诚实边界：`production_recovery --dry-run` 仍被 MinIO 缺镜像阻塞（M14-23 既有，未被本次改变）；cutover 工具已完成两阶段真实 Docker 验收（supervisor 执行）——首轮真实 apply（彼时缺 --no-deps）暴露依赖隔离缺陷：compose 仍试图连带重建 minio 且因 aios/minio 镜像缺失失败，六容器原样保持 healthy（可见失败、零隐性副作用）；env 随后采纳第九键 AIOS_BIND_IP、plan 达 9/9；修复补 --no-deps 后，20260916-181457 真实 apply 成功（`up -d --no-build --no-deps api+livekit`——api `b3e62b355703` 与 web/redis/postgres/minio 容器 ID 全部不变，livekit 重建为 `49935f127ca0` 并 healthy，复核 pin 9/9）；修复后默认浏览器 LiveKit 验收通过 `.verify/m14-38-production-lan-default-r4-post-nodeps`（voice-token-contract `ws://192.168.8.3:7880`，token/connect/data/mic/cleanup 全过，console/pageerror 0）；不构成 `production_ready=true` 依据，全局 `production_ready=false` 不变；远程设备/跨 NAT 仍属 M10-05 TURN 后备域。新增证据 `docs/evidence/m14-38-livekit-lan-cutover/README.md`，同步更新 ROADMAP（M14-38 完成条目 + M14-37「运维显式执行切换」遗留项收口标注）与 PROJECT_STATUS 顶部任务结构（M14-37 降级为前一任务）；原始证据 gitignored `.verify/m14-38-production-lan-default-run1..3` 与 `.verify/m14-38-production-monitor-post-cutover` 不入库。

- M14-35 Web 真实 LiveKit 客户端连接验收第一切片（真实浏览器 + 当前部署栈；分支 `feat/m14-35-web-livekit-client` 基于 `main@a109c973`（PR #111 merge，本地 git 可验证），本 Claude 开发回合独占 worktree 单 local commit，remote 发布/CI/合并由 Codex 负责——开发时点状态）：apps/web 新增 voice 首页「LiveKit 连接检测」卡片与 `livekit-check.ts` 检测状态机（五步 token/connect/data/mic/cleanup、outcome 分级 passed/passed-with-skip/failed、麦克风错误分类降级、JWT 脱敏截断、withTimeout；R1 每次检测唯一随机房间 `web-check-<16 位随机字符>`——Web Crypto+拒绝采样，消除固定房间并发互听；22 项 vitest TDD RED→GREEN），`api.voiceToken` 对齐既有 `POST /api/v1/voice/token` 契约（零后端/API 改动），`next.config.ts` env 门控 `/api/*` 同源 rewrite（R1：`AIOS_ACCEPTANCE_API_PROXY` 经 `acceptance-proxy.ts` 结构化校验——仅 http/https、去尾斜杠、拒查询串/片段，非法值构建期 fail-closed 报错，+7 项 vitest；未设置时与默认构建完全一致——routes-manifest rewrites 为空实测——生产 CORS 精确 allowlist 不为此放行新源），依赖 `livekit-client ^2.22.3`；R1 返工另含：检测卡片 rounded-lg、CI Web job 增 `npm run test --workspace apps/web` 门禁（job 更名 Web (test / typecheck / lint / build)）、首页文案改为准确状态（练习仍浏览器语音；连接检测已接入 LiveKit；完整 ASR/TTS 会话尚未接入）、验收脚本 console 分窗硬断言；新增 `infra/verify_web_livekit_client.py` 可重复真实浏览器验收工具（复用生产 API/LiveKit/DB 零重启，本分支构建经同源 rewrite 在空闲端口自起自收，Playwright Chromium + fake 麦克风 + 授权，DOM 级断言 + JWT 扫描，fail-closed 退出码 0/1/2；R2：Chromium 显式加 `--allow-loopback-in-peer-connection` 受控验收条件——非生产用户默认，docstring 记录根因与受控条件）。真实浏览器验收（R2 修订判定）：R1 返工后重跑 13/13 为历史记录；R1 首跑 connect 失败并非「环境抖动」——根因为默认拓扑间歇性 ICE 失败（当前 LiveKit 以 --node-ip 127.0.0.1 通告媒体且 UDP 仅绑 loopback，Chromium/WebRTC 默认不收集 loopback ICE candidate；Codex 独立默认拓扑首跑 connect 失败 `could not establish pc connection`、同构建复跑 12/12——拓扑级不确定）。R2 受控验收：脚本 Chromium 显式加 `--allow-loopback-in-peer-connection`（受控条件，生产用户浏览器默认不具备），gitignored `.verify/m14-35-web-livekit-client-r2/` 连跑 run1/run2 通过、run3 connect 步失败（受控 flag 未完全消除间歇性）、run4/run5/run6 复跑连续三次通过——**末段连续 3/3 构成受控拓扑验收通过，非默认浏览器直连稳定性**；受控通过段五步 token/connect/data/mic/cleanup 全 passed（fake 麦克风音轨真实发布到生产 LiveKit，房间为运行时唯一随机名）、`ws_url=ws://127.0.0.1:7880`、DOM 不含 JWT 形态 token（token 只经组件局部变量喂 SDK）、检测窗口 `console_error_count=0` 硬断言（登录窗口预期 401 单独记录不计入）。默认拓扑稳定化（LAN/TURN/显式绑定设计）为独立生产阻塞项。本地验证：单测 29/29 passed（22+7）、`npm run typecheck` 0 error、`npm run lint` 0 errors（11 warnings 全为既有文件，无一来自本任务文件）、`npm run build` 成功（9 路由；默认 env 下 rewrites 为空）、`npm audit --omit=dev --registry=https://registry.npmjs.org` 0 vulnerabilities、API 合约未改 pytest 不适用。诚实边界：**连接诊断切片——只验证「浏览器到 LiveKit 的连接与麦克风发布」，不代表完整语音会话（ASR/TTS）已接入**；且仅在 loopback 受控条件下取得末段连续 3/3 通过——默认拓扑存在间歇性 ICE 失败（受控 flag 下 run3 仍失败），默认拓扑稳定化（LAN/TURN/显式绑定设计）为独立生产阻塞项；单次单浏览器（唯一随机房间）不覆盖远端订阅/多人房间/重连恢复/长稳/并发；不构成 `production_ready=true` 依据，全局 `production_ready=false` 不变。新增证据 `docs/evidence/m14-35-web-livekit-client/README.md`，同步更新 ROADMAP（M14-35 完成条目 + 下一生产阻塞点：浏览器/LiveKit 连接第一切片受控条件闭环、新增默认拓扑 LAN/TURN/显式绑定设计生产阻塞项，完整会话/移动端/长稳/并发仍开放）与 PROJECT_STATUS 顶部任务结构（M14-34 降级为前一任务并收口 PR #111 合并事实：merge commit `a109c973`）；原始证据 gitignored `.verify/m14-35-web-livekit-client/`（R1）与 `.verify/m14-35-web-livekit-client-r2/`（R2 受控连跑）不入库。

- M14-33 真实本地语音 ASR/TTS 端到端冒烟验收回填（docs-only，零代码/零生产触碰；分支 `docs/m14-34-voice-e2e-backfill` 基于 `origin/main@7eb7404`（PR #110 merge））：M14-33 于 2026-09-15 23:51:34–23:52:05 +08:00 在 main@`7eb7404`（任务前后同一 HEAD、porcelain=0、tracked 全程 clean）上**一次性执行**仓库既有 `tools/voice/smoke_local_voice.py`（主 API 同款 adapter 链路——`LocalFunAsrAsrProvider`/`LocalCosyVoiceTtsProvider`、真实 HTTP、既有样例未下载）并 **PASS（5/5，本任务验收口径；Codex 独立验收亦 PASS）**——rc=0、stderr 空、stdout 末行 `ALL LOCAL VOICE SMOKE CHECKS PASSED`；ASR provider=`local-funasr` latency 2900ms 非空真实中文转写 `'希望你以后能够做的比我还好哟'`（confidence=0.000 如实记录——本地 bridge 不返回置信度，非判据）；TTS provider=`local-cosyvoice` latency 27066ms（CPU 本轮观测值）241964 bytes RIFF/WAV yes；样例 `artifacts/voice/smoke/asr_sample_zh.wav`（334138 bytes，SHA256 `c7b31d6d…c8ff6`）前后一致未下载；FunASR PID 3445/CosyVoice PID 3851/sidecar PID 701 前后不变且 started_at 不变；direct 8010/8011 与 sidecar 实际 bind `172.25.7.64` 的 18010/18011 `/health`、18011 `/health/live` 前后均 200（5/5）；前置自然监控连胜 4 轮 ok（23:05/23:15/23:30/23:45 均 34/0/0——非 M14-33 触发、未执行 monitoring_pipeline/未修改监控工件）。诚实边界：单次、单样例、单文本真实 adapter 冒烟——不覆盖真实客户端/LiveKit 会话、移动端录音播放、长稳（soak）、并发负载、真实客户端负载形态；全局 `production_ready=false` 不变。新增证据 `docs/evidence/m14-33-real-voice-e2e-smoke/README.md`，同步更新 ROADMAP（M14-33 完成条目 + 下一生产阻塞点：真实 adapter 冒烟闭环，真实客户端/LiveKit、移动端、长稳/并发、真实负载仍开放）与 PROJECT_STATUS 顶部任务结构（M14-32 降级为前一任务并收口 PR #110 合并事实：feature head `bf597a5`、merge commit `7eb7404`、PR CI run `34989193259` 与合并后 main CI run `34989807482` 均 5/5 job SUCCESS——supervisor 验收事实）；原始证据 gitignored `.verify/m14-33-real-voice-e2e-smoke/` 不入库。

- M14-31 语音引擎受控恢复验收回填（docs-only，零代码/零生产触碰；分支 `docs/m14-32-voice-recovery-backfill` 基于 `origin/main@4d6e5c8`（PR #109 merge））：M14-31 于 2026-09-15 22:56–23:08 +08:00 在 main@`4d6e5c8`（全程 tracked clean）上完成 FunASR/CosyVoice 受控恢复并经 **Codex 独立验收 PASS（10/10，本任务验收口径）**——仅经允许的 `tools/voice/voice_service_control.py start` 受控启动：FunASR PID 3445/8010 `/health` 200（sensevoice，模型自本地 modelscope-cache 加载无重下载）78s 达健康、CosyVoice PID 3851/8011 `/health` 200（Fun-CosyVoice3-0.5B-2512）279s 达健康（中间 `managed-running` + health 503 为工具文档明示的启动期相位，终态 200）；sidecar PID 701 未重启/未停止，18010/18011 `/health` 200、18011 `/health/live` 200（alive+ready），state `running-degraded` → `running-healthy`；单次只读 pipeline 23:05:22–24 rc=0 三步 ok，34 ok/0 warn/0 critical、alerts=[]、partial=false、funasr-health 200（13.4ms）、cosyvoice-health 200（3.2ms）；工件哈希链 monitor→history→insights 互相引用一致（monitor `81d6c283…`/history `9c1f2ee4…`/insights `3412dfe9…`）；secret 扫描 9 类 0 命中（Codex 独立复核亦 0）。如实披露：restart_evaluation 基线引用的 23:00:01 monitor 轮疑为周期性监控、非本任务动作。诚实边界：单轮恢复 + 单轮监控全绿不证明长期稳定性、不构成全局 `production_ready=true` 依据；本轮 monitor 报告 `monitoring_ready=true` 为单轮逐轮字段值（≠ production ready）；全局 `production_ready=false` 不变。新增证据 `docs/evidence/m14-31-voice-engine-recovery/README.md`，同步更新 ROADMAP（M14-31 完成条目 + 下一生产阻塞点方向：恢复后持续稳定性观察与真实端到端语音链路（ASR/TTS）复验——锚定既有未决项）与 PROJECT_STATUS 顶部任务结构（M14-30 降级为前一任务）；原始证据 gitignored `.verify/m14-31-voice-engine-recovery/` 不入库。

- M14-28 语音健康 sidecar 生产切换验收回填（docs-only，零代码/零生产
  触碰；分支 `docs/m14-30-voice-cutover-backfill` 基于 `origin/main@1b6d862`
  （PR #108 merge））：M14-28 受控生产验收于 2026-09-15 在 merge commit
  `1b6d862` 上整体复跑 **9/9 PASS**（sidecar 切换/生命周期/监控集成范围）——
  受控 start argv 恒传精确 status 文件（M14-29 修复经 `/proc/<pid>/cmdline`
  live 验证，PID 703/复启 701）、manifest/status/bind 172.25.7.64/端口
  18010/18011 单属主一致、引擎停机期 502 如实透传（1–11ms，绝不伪造 200）、
  start 幂等不重复 spawn、受控 stop 仅回收 sidecar PID、伪造 manifest
  pid=867 fail-closed 拒绝（rc=3、零信号、伪造件字节不变）、真实只读监控
  管道以 `voice_health_source=sidecar` 从 canonical manifest 派生语音端点
  完成完整采集（monitor 30 ok/2 critical → exit 2 → history/insights 按序
  skipped、lock acquired/released）——M14-26→28 链（sidecar→manifest→
  monitor）端到端 live 验证。**诚实边界：不宣称语音链路全绿**（验收窗口内
  FunASR/CosyVoice 停机，两 voice 端点 502 如实入档，pipeline overall
  failed 为环境真实状态与 fail-closed 语义，非 M14-28/M14-29 失败）；
  `production_ready=false`/`monitoring_ready=false` 不变。新增证据
  `docs/evidence/m14-28-voice-health-production-cutover/README.md`，同步
  收口 m14-29 证据 README/ROADMAP/PROJECT_STATUS 与本文件 Fixed 段的
  过期 fixed-pending-review/halted 表述；原始证据 gitignored
  `.verify/m14-28-voice-health-production-cutover-rerun-1b6d862/` 不入库。

- M14-27 监控语音健康来源切换契约（代码/测试切换，不触生产）：production_monitor 新增 --voice-health-source，默认 loopback 保持 8010/8011 直采兼容；sidecar 仅读取 canonical M14-26 manifest 常量，严格校验 schema/service/PID/exact ports/RFC1918 bind，64KiB stat 预检 + 读后长度复核，语音 URL 仅派生 18010/18011 /health，Web/API 仍固定字面 loopback；清单缺失/非法在报告与 Runner/Transport 前失败且绝不回退。monitoring_pipeline monitor argv 固定追加 --voice-health-source sidecar，loopback/缺值形态拒绝。验证：M14-27 35 passed、聚焦 332 passed、监控家族六套件最终回归 635 passed；supervisor 复跑 ruff/py_compile/diff-check 全过。真实 sidecar 启动与生产监控切换观察留 M14-28，production_ready=false 不变。

- M14-26 WSL 语音健康 sidecar（实现 M14-25 §8.6 建议②健康路径旁路——
  监控健康探测不经 wslrelay 直达 WSL eth0；分支
  `feat/m14-26-voice-health-sidecar` 基于 `070646f`（M14-25 回填 R1，
  谱系 d54ad5b（PR #104 merge）→ 3e96d66 → 070646f，本地 git 可验证），
  独占 worktree 按任务书仅一个本地 commit，不 push/不建 PR（该约束为
  开发时点状态——remote 发布现已由 PR #106 合并收口，merge commit
  `ec60a093`；真实生产验收仍留 M14-28）；开发期零
  生产触碰（零生产变更/启停/重启）——不启动 sidecar、不访问任何真实
  网络或健康端点、不 inspect/stop/restart 任何生产进程；本切片实现
  与 105 项专属测试零真实 WSL，开发回合内唯一例外是既有邻近回归套件
  test_cli_status_stopped_subprocess 自身设计内的 wsl.exe bash 只读
  端口探测（一次环境性超时、复跑通过，非本切片引入））。新增
  `tools/voice/voice_health_sidecar.py`：WSL 内纯标准库双端口只读窄代理
  （18010=FunASR→恒 `http://127.0.0.1:8010/health`、18011=CosyVoice→恒
  `:8011/health` 与 `/health/live`；上游 URL 恒为模块常量绝不取自请求；
  绑定地址 fail-closed 链——/proc/net/route 默认路由接口 + UDP 零发包
  探测 + RFC1918 + 接口网段归属，任何一环失败即退出绝不退回 0.0.0.0；
  精确 GET allowlist：查询串 400/未知路径 404/非 GET 405；有界代理：
  上游超时 5s、响应体 64KiB、非 2xx 原状态码字节级透传（503 如实
  可见）、超时 504/连接失败 502 固定脱敏文案；零代理 opener；status
  文件原子写 + schema 版本化 + 仓库根 containment + 符号链接/穿越
  拒绝）与 `tools/voice/voice_health_sidecar_control.py`（Windows 侧
  start/status/stop：固定 allowlist wsl.exe argv 零 shell（AST 测试
  锁定）+ CREATE_NO_WINDOW；start 幂等（stale/reused/损坏只清理文件
  零信号）；stop TERM→10s 宽限→单次 KILL；生产保护硬边界
  PROTECTED_PIDS {867,26008} + PROTECTED_MARKERS 先于一切探测零信号；
  仅对身份核验全过的本次落档 PID 补发单次 SIGTERM；WSL 管理面失败
  统一 `wsl-management-unavailable` rc 3 单次尝试；ControlLock 串行
  化；status 恒只读）。105 项契约/生命周期测试（全 fake Runner/
  Transport/Health/Popen + importlib + 临时文件）105 passed；ruff
  （10 项行为等价窄修正后 All checks passed）/py_compile/
  `git diff --check` 全过；邻近套件 78 passed（1 例既有测试环境
  flake 新会话复跑通过，非本切片引入）。真实部署与监控端点切换需
  supervisor 合并后受控复验，`production_ready=false` 不变。详见
  PROJECT_STATUS M14-26 条目与
  `docs/evidence/m14-26-voice-health-sidecar/README.md`。

- M14-25 生产验收回填（docs-only，零代码/零生产触碰；分支
  `docs/m14-25-production-acceptance` 基于 `main@d54ad5b`（PR #104 merge），
  独占 worktree 按任务书做且仅做一个本地 commit，不 push/不建 PR）。把
  supervisor 2026-09-14 获准窗口的受控生产验收事实回填入库，收口 M14-25
  开发切片遗留边界「真实离线生产重启需 supervisor 合并后受控复验」：
  ①PR #104（M14-25 修复）已合并 main——merge commit
  `d54ad5b51ec7653c592786399f37a778f8c07e5d`（parents `1f58800` + feature
  head `98a2d773c8e098e4a2ebf4328f82ccdcc25023b6`，本地 git 可验证）；
  PR CI 5/5 job success；合并后 main CI run `34803270943` 首败为 Docker
  Hub redis 镜像拉取连接重置（外部基础设施侧）、rerun 后 5/5 job
  success（CI 两项为 supervisor 验收事实）；②受控重启时间线：重启前
  基线 CosyVoice PID 19132/8011 与 FunASR PID 867/8010 双健康、六容器
  healthy；第一次 stop 尝试因 WSL `/proc` 探测瞬时不可用 **fail-closed
  拒绝且未动任何进程**（rc=3、未启动新实例）；默认环境重试后 PID 19132
  优雅退出（TERM）、新 PID 26008 于 2026-09-14T11:52:45+08:00 启动；
  ③offline fast path 生产实证（重启偏移后 service.log 硬证据）：命中
  日志明示 pip check + CUDA closure 一致性 + import cosyvoice.cli.cosyvoice
  + torchaudio WAV 探针全过——跳过 pip upgrade/install 与 CUDA 闭包网络
  恢复（零网络安装命令）；模型载荷已就位跳过下载；wetext 离线缓存就绪
  + bridge 侧 local-only 绑定（zero ModelScope traffic）；禁用模式 grep
  `FORBIDDEN_INSTALL_DOWNLOAD_PATTERN_MATCHES=0`（无 pip install/upgrade、
  无 `download.pytorch.org`、无 `Cloning into`、无
  `FunAudioLLM/CosyVoice.git`、无模型下载）；④稳态健康：`/health` 200
  ready（model `Fun-CosyVoice3-0.5B-2512`）、`/health/live` 200
  alive/ready（loading 期 503 契约不变）；⑤主 API 同款 provider TTS
  成功：`provider=local-cosyvoice latency_ms=21896 bytes=220844`、RIFF/WAV、
  SHA-256
  `E78CC2FE0AB4D894160033F1B6975F9B802275CCD0ADE990EDAE34C688AA4ABD`
  （原始 WAV 仅 gitignored `.verify/` 不入库）；此前 smoke provider TTS
  亦成功（241964 bytes、`riff_wav=yes`），但 ASR health 因 WSL 转发层超时
  未通过（`asr=FAIL tts=PASS`）；⑥自然监控如实（R1 追加后完整口径）：
  11:45 基线轮 pipeline/monitor overall ok（五端点全 200，funasr
  3.281ms、cosyvoice 4.615ms）；**12:00–13:30 共 7 轮生产监控同构失败**
  ——每轮六容器 compose 状态 ok、Web root/login 与 API health 均 200
  （延迟约 1.3–11.9ms），仅 Windows 侧 funasr/cosyvoice 两 loopback 端点
  5s（`request_timeout_seconds=5.0`）TimeoutError；monitor
  `overall_status=incomplete`/`partial=true`、pipeline
  `overall_status=failed`、history/insights 因失败 skipped（13:45 轮工件
  仍同签名）；supervisor 现场取证：**不是引擎本体死亡**——WSL 内部直连
  FunASR `/health` 曾 200、CosyVoice PID 26008 持续存活、Windows 侧曾短暂
  恢复 200；Windows 侧 8010/8011 listener 由 **wslrelay.exe PID 17936**
  持有（listener 启动 2026-09-12 20:44:46），`wsl.exe` 管理面间歇
  `WSL/Service/0x8007274c`/`TimeoutExpired`。**边界（诚实
  口径，R1 追加后）：M14-25 验收只覆盖 offline fast path 重启幂等——不
  宣称 WSL localhost 转发长期稳定、不掩盖 12:00–13:30 七轮 pipeline
  failed、不得宣称全绿；Windows→WSL loopback/relay 稳定性是新生产阻塞
  （wslrelay.exe PID 17936 持有 listener、管理面间歇
  `0x8007274c`/`TimeoutExpired`；建议下一片 M14-26 聚焦 relay 稳定性、
  FunASR health facade/sidecar、避免监控 history/insights 因 relay 层失败
  长期 skipped，不能写成 M14-25 回归）；`production_ready=false` 不变**。
  证据 `docs/evidence/m14-25-cosyvoice-offline-restart/README.md` §8（回填
  回合对 git 谱系、29 项证据工件字节数/SHA-256、前后 manifest、偏移
  日志硬证据与监控工件独立只读复核；R1 追加 14 份轮次工件逐份解析复核）

- M14-25 CosyVoice bootstrap 离线重启幂等修复（offline fast path；分支
  `fix/m14-25-cosyvoice-offline-restart` 基于 `origin/main@1f58800`（PR #103
  merge），本 Claude 开发回合独占 worktree 仅一个本地 commit，零生产触碰）。
  动机：M14-24 受控生产重启实证 PID 18447 在模型/venv/wetext 缓存完整时仍
  因脚本无条件 pip upgrade/install 与 CUDA closure 恢复联网而中止（PyPI
  不可达）——最终 PID 19132 只是网络恢复后成功，不是幂等修复。修法：
  四道门禁（pip check / CUDA closure 运行期一致性 / import
  cosyvoice.cli.cosyvoice / torchaudio WAV 探针）函数化为单一事实源
  （`gate_pip_check`/`gate_consistency_probe`/`gate_import_probe`/
  `gate_wav_probe`，CUDA closure 契约表 18 项不动）；venv 就绪后先以四道
  门禁判定——当且仅当全部通过即跳过整个依赖安装段（pip upgrade / cu128
  初始安装 / 最小与完整清单 / 终局 CUDA 闭包恢复五类联网命令零执行）直达
  模型检查/启动，日志明示 `offline fast path 命中`；任一失败点名缺失项
  （venv 缺失/pip check/一致性/import/WAV 五类原因）进既有安装路径、安装
  后门禁照常 fail-closed；判定只依据本地解释器/本地 metadata/本地探针，
  绝不先联网探测可用性；判定与门禁调用同一组函数（无双事实源）；模型
  payload 判定、ModelScope 缓存回落、`COSYVOICE_SKIP_DOWNLOAD=1` 缺模型
  fail-closed、wetext payload/local-only、bridge 启动段原样不动。测试：
  TDD RED→GREEN 扩展 `test_voice_local_scripts.py` 5 项（文本契约 + fake
  venv 行为实证 hit/miss——hit 全程零 install/upgrade/index-url、miss 走
  安装路径 + 门禁 fail-closed exit 1；含 R1 返工教训：初版 fake 布局少拼
  `cosyvoice/` 层曾误触真实 clone，本轮对齐脚本拼接路径并加运行前防错位
  assert）。验证：`test_voice_local_scripts.py` 43 passed/1 skipped +
  `test_voice_service_control.py` 64 passed（voice_service_control.py 零
  改动）+ bash -n + py_compile + ruff + `git diff --check` 全过。
  **边界：开发验证是本地/契约验证（fake venv/payload/git），真实离线生产
  重启需 supervisor 合并后受控复验；`production_ready=false` 不变**。
  证据 `docs/evidence/m14-25-cosyvoice-offline-restart/README.md`。

- M14-24 生产验收回填（docs-only，零代码/零生产触碰；分支
  `docs/m14-24-production-acceptance` 基于 `main@165ca5c`（PR #102 merge），
  按任务书不做本地 commit/push——变更以未提交工作树交付 supervisor 审查）。
  把 Codex supervisor 2026-09-13 获准窗口的受控生产验收事实回填入库，收口
  M14-24 开发切片遗留边界「生效时机：本回合零重启、随获准窗口下一次重启
  生效」：①PR #102（M14-24 修复）已合并 main——merge commit
  `165ca5caff9b48e8514a741e77fe3420b12b5fee`（parents `c4bda69` +
  `91da769`，本地 git 可验证）；PR CI 5/5 job success、合并后 main CI run
  `34766519950` 5/5 job success（supervisor 验收事实）；②受控重启时间线：
  旧 CosyVoice PID 7481 优雅退出 → 第一次新启动 PID 18447 bootstrap 中止
  （PyPI 网络不可达、模型缓存完整仍强制 pip 联网——暴露 M14-25 离线重启
  不幂等阻塞点）→ 最终 PID 19132 于 2026-09-13T23:51:10+08:00 启动成功
  （端口 8011、manifest managed-running、运行合并后新 bridge）；③
  readiness/lifecycle 实测：端口先监听、loading 期 `/health` 503、加载完成
  `/health` 200 ready、`/health/live` 恒 200（alive/ready）——liveness 与
  readiness 不混同；④真实 TTS 冒烟 18467ms、405164 bytes、SHA-256
  `C54E871D6FD12022085713D2A52DD3ED0483FF4C3A30A643D23958EC42E33DE3`、
  RIFF/WAVE（原始 WAV 仅 gitignored `.verify/` 不入库）；⑤合成期间并发
  健康探针 28 次（`/health/live` ×14 + `/health` ×14）非 200 = 0，live
  max 409.981ms/mean≈38.35ms、health max 9.708ms/mean≈4.61ms，并发合成
  输出 585644 bytes、SHA-256
  `92E2A5FADD4DCEF4ACE0D700123A8B3F5EF7373D0E05C2F0B74797865E8DD798`；
  ⑥新进程后自然监控 00:00 与 00:15 两轮均正常（00:15 轮为 supervisor R1
  修正补充）：00:00 轮 `pipeline-20260913-160025` overall ok、
  `monitor-20260913-160023` 34 检查 ok=34/warn=0/critical=0、六容器
  healthy、restart 增量全 0、FunASR `/health` 200 3.346ms、CosyVoice
  `/health` 200 12.417ms；00:15 轮 `pipeline-20260913-161559` overall ok、
  `monitor-20260913-161557` 34 检查 ok=34/warn=0/critical=0、六容器
  healthy、restart 增量全 0、web-root 7.731ms/web-login 12.052ms/
  api-health 12.362ms、FunASR 13.161ms、CosyVoice 13.243ms（全 200）。
  **边界（诚实口径）：单机、单轮真实冒烟 + 00:00/00:15 两轮自然观察——
  两轮自然观察仍不能证明长期稳定性，非高精度 benchmark；funasr 上游事件循环阻塞未修（ASR
  负载期 warn/incomplete 属预期非回归）；cosyvoice bootstrap 离线重启
  不幂等为下一功能切片（M14-25）；`production_ready=false` 不变**。证据
  `docs/evidence/m14-24-production-acceptance/README.md`（回填回合对 git
  谱系、两 WAV 字节/SHA-256/RIFF 头、探针统计、monitor/pipeline 工件独立
  只读复核）
- M14-24 语音健康端点延迟/劣化修复（cosyvoice bridge：liveness/readiness
  分离 + 合成路径有界分块转换；funasr 侧根因确认为上游包事件循环阻塞、记为
  残余风险）。分支 `fix/m14-24-voice-health-latency` 基于 `main@c4bda69`
  （PR #101 merge），本地 commit 待 supervisor 审查发布。生产触发：
  2026-09-13 自然监控 14:00/14:45 两轮 voice 端点 warn（funasr-health
  3619/4813ms、cosyvoice-health 1001ms），14:15/14:30 两轮 funasr+cosyvoice
  双双 5s 超时（incomplete）；容器面全程 healthy、restart 增量 0。根因：
  ①funasr（上游 `funasr==1.4.15`）：转写/健康同跑单 uvicorn 事件循环且推理
  内联阻塞——第三方包，本仓不修改，残余风险与后续建议见证据 README；
  ②cosyvoice bridge（本仓）：`/health` 本身零锁正确，但合成在推理锁内做
  整张量单次 `tolist`（非抢占 C 调用）长时独占 GIL 饿死健康线程，且缺轻量
  liveness。修复（`tools/voice/cosyvoice_openai_bridge.py`）：新增
  `GET /health/live`（恒 200、不取推理锁、不碰模型，readiness 如实透出）；
  `/health` 既有 503/200 契约逐字节不变（向后兼容回归锁）；
  `_tensor_to_samples` + `SAMPLE_CHUNK_SIZE=50_000` 分块转换、推理锁收窄到
  模型前向、转换移出锁外、块间显式 yield 释放 GIL。新增
  `services/api/tests/test_voice_health_bridge.py` 14 项（liveness 三态/
  冷启动/向后兼容逐字节/持锁并发探测计时/8 路并发/分块边界与 yield 次数/
  参数守卫/文本锚点；TDD RED 11 项实证后 GREEN）。验证：新套件 14 passed +
  `test_voice_local_scripts.py` 40 passed/1 skipped（合计 54）+ ruff +
  `py_compile` + `git diff --check`。零生产触碰（不停/启/重启任何服务/
  容器/voice 进程、零 Docker 变更、零计划任务变更、零监控管道执行、监控
  阈值零改动不遮蔽告警）；合成/fake 测试；`production_ready=false` 不变。
  证据 `docs/evidence/m14-24-voice-health-latency/README.md`
- M14-23 restart 增量语义生产验收回填（docs-only，零代码/零测试/零
  workflow 改动、零生产触碰；分支 `docs/m14-23-restart-delta-production-
  acceptance` 基于 `main@6efcdfd`（PR #100 merge），本地 commit 待
  supervisor 审查发布）。把 Codex supervisor 2026-09-13 真实计划任务验收
  事实回填入库，收口 M14-23 遗留边界「真实计划任务调度下的新语义验证尚未
  运行」：①PR #100（M14-23，feature head `5926172` 含 R1 加固）合并
  main——merge `6efcdfd`（parents `73d0443` + `5926172`，本地 git 可
  验证）；PR CI run `34750025828` 与合并后 main push CI run
  `34750207530` 均 completed/success **5/5 job**（supervisor 验收事实）；
  ②计划任务 `AIOS-Monitoring-Pipeline` 合并后**自然调度两轮**（18:00 与
  18:15（+08:00），均 Last Result=0，**零手动生产触发**）：两轮管道
  `overall_status=ok`、monitor → history → insights 三步全 ok exit 0
  （monitor 4.068/4.947s、history 0.364/0.31s、insights 0.282/0.201s，
  lock acquired/released=true）；③**语义翻面核心证据**：17:45 旧代码轮
  `monitor-20260913-094502.json` overall warn（api 累计 restart_count=1、
  无 restart_evaluation）；18:00 新代码轮 `monitor-20260913-100002.json`
  overall **ok**/monitoring_ready **true**——api 累计 1 不变、同容器实例
  （started_at 三轮逐字相同）、state ok/reason stable/**delta 0**、基线
  取自 17:45 **旧 v1 工件**（向后兼容基线路径生产实证）；18:15 轮
  `monitor-20260913-101502.json` 同构保持（滚动基线
  monitor-20260913-100002）；④18:15 刷新后 history **40 样本
  ok=3/warn=37**（最新行 ok，api 累计 1 与 restart_evaluation
  state ok/reason stable/delta 0 同档并存）、insights 40 样本 ok=3、
  当前 ok 连胜 ×2、最长 non-ok 连败 **37 恰终止于旧语义最后一轮
  （09:45:02Z）**、恢复转移恰 1 次 @ 10:00:02Z、api 增量/事件/恢复计数
  全 0（累计 restart_total=39 与增量口径明确区分）。证据
  `docs/evidence/m14-23-restart-delta-production-acceptance/`（安全摘要：
  文件名 + SHA-256 + 字节数 + 时长/状态，无绝对路径/容器 ID/密钥；
  回填回合对 git 谱系与全部留档哈希独立只读复核）。**边界（诚实口径）：
  两轮自然调度验证恢复语义正确性与短期（两轮窗口）稳定性——不构成外部
  告警、指标时序存储、长期稳定性、跨机监控的验证，更不构成 production
  readiness 宣称；重建/重置/baseline-missing 路径的真实生产触发尚未发生
  （仅契约测试覆盖）；`production_ready=false` 不变**。
- M14-23 监控 restart 增量语义修复（契约扩展，含 supervisor R1 加固 amend；
  分支 `feat/m14-23-restart-delta-monitoring` 基于 `main@73d0443`，本 Claude
  开发回合独占 worktree 仅一个本地 commit（R1 修正 amend 并入），supervisor
  审查与 remote 发布（push/PR/合并）在其后进行）。动机（M14-22 验收的
  17 连 warn 生产事实）：容器 RestartCount 是 Docker 的累计事实，旧阈值
  语义按累计值判定 → api restart_count=1 的健康栈（6/6 服务 healthy、
  5/5 端点 200）永久停留 warn。修法（TDD RED 先行）：①`tools/ops/
  production_monitor.py`——`container-restarts` 阈值改评**当轮新增增量**
  （当前累计 − 基线累计）；基线 = 本轮工件目录内最新合法 prior **完整**
  monitor 工件（R1 合法身份 = schema/tool/milestone/mode 四件套 + `partial`
  恒布尔 `False`（缺失/字符串/整数一律不可作基线）+ `started_at_utc` 为
  canonical 形态（`%Y-%m-%dT%H:%M:%SZ` 且日历合法——畸形/缺失值绝不复制进
  baseline.collected_at）+ 六容器事实齐全；纯本地只读 fail-safe——零
  shell=True/零网络/零写盘/零额外生产读取 + **R1 symlink 防御**（symlinked
  工件目录/祖先 → missing/artifact-dir-unreadable 绝不跟随，固定词汇无路径
  回显；symlinked 候选文件计 invalid_skipped 而不跟随）；非法候选显式
  `invalid_skipped_count`，绝不静默当作零基线）；同实例（started_at 一致）
  增量 0 → ok（存量 warn 下一稳定调度恢复），增量含边界 ≥1/≥5 →
  warn/critical；`started_at` 变化 = 容器重建、累计下降 = 计数重置 → 各发
  一轮可见 warn（负增量绝不静默映射为零），下一稳定轮恢复 ok；无基线时
  count 0 → ok、达阈值 → 一次性 baseline-missing 可见告警（下一轮以本轮
  工件为基线即恢复）；累计 restart_count 采集事实照实入档不变；报告加法
  字段 `threshold_results.restart_evaluation`（baseline 元数据 + 逐服务
  state/reason/delta，reason 固定词汇）；check_id 仍 `container-restarts`；
  schema 向后兼容（v1 旧工件照常作基线）。②`tools/ops/monitoring_history.py`
  ——可选加法字段在场即严格校验（缺省 = v1 旧工件合法，记录形态零变化；
  违规 `restart-evaluation` fail-closed 输出零写入；**R1 baseline 元数据
  一致性联动**——status ok 恒 reason=None + 白名单 stem + canonical
  collected_at；missing 恰固定词汇 reason 集 + 空元数据；unusable 恒
  no-usable-prior-artifacts + 空元数据）；记录规范化 `restart_evaluation`
  （重建/重置事件留痕、不可比增量恒 None）；摘要新增
  `restart_delta_totals`/`restart_event_totals`/`restart_delta_sample_count`
  （诚实区分「无增量数据」与「测得为零」），累计 `restart_totals` 口径
  不重定义。③`tools/ops/monitoring_insights.py`——行级可选字段（旧
  history 行照常可读；同一 R1 一致性校验，词汇单一事实源 = history）；
  `service_summary` 区分累计 `restart_total` 与当轮
  `restart_delta_total`/`restart_delta_samples`/`restart_event_count`/
  `restart_recovery_count`（恢复 = 事件→非事件转移，legacy 行后不计）；
  Markdown 服务表分列 + 口径注记。**诚实边界：开发回合零生产执行（未
  运行真实 monitor/history/insights/管道、未触碰计划任务）；真实计划任务
  调度下的新语义验证尚未运行——合并发布后首轮调度的预期行为（api
  restart_count=1 不变 → 当轮增量 0 → overall_status 恢复 ok）是预期而
  非已验证事实**；`production_ready=false` 不变。
- M14-22 生产监控三步管道验收回填（docs-only，零代码/零测试/零 workflow
  改动、零生产触碰；分支 `docs/m14-22-monitoring-pipeline-production-
  acceptance` 基于 `origin/main@1b89d91`（PR #98 merge），本地 commit 待
  supervisor 审查发布，含 supervisor R1 修正 amend——验收面由「首轮成功」
  增强为「两轮连续成功」）。把 Codex supervisor 2026-09-13 真实生产验收
  事实回填入库：①PR #98 已合并 main（merge commit `1b89d91`，parents
  `9977ece`+`1f131aa`，本地 git 可验证），合并后 main CI run
  `34737912550` 最终 completed/success、5/5 job（Web/Android/Release
  tools/Docker/API）；②计划任务 `AIOS-Monitoring-Pipeline` canonical 工具
  status=**installed**，Action/参数/cwd/Hidden/触发器/间隔/时限逐项匹配，
  **两轮连续真实调度成功**——Last Run 12:30:01 与 12:45:01（+08:00）均
  Last Result=0、下一轮 13:00；③canonical 管道报告两轮
  （`pipeline-20260913-043007` 12:30 + `pipeline-20260913-044503` 12:45，
  gitignored 不入库，仅安全摘要）：两轮 overall_status=ok，monitor →
  history → insights **三步全 ok、exit 0**（第一轮 duration
  1.756/3.055/0.432s、第二轮 1.27/0.13/0.143s），lock acquired/released=
  true；**insights 产物首次由真实计划任务产出（12:30）并在第二轮（12:45）
  刷新**（首轮 insights.json `d45c0bcc…b17b`/6112B、insights-summary.md
  `89e438d1…75b9`/2740B；第二轮 monitor-20260913-044501.json
  `6006ce2d…1d1d`/14346B、insights.json `8c82612d…1cea`/6277B、
  insights-summary.md `ac661d11…179c6`/2780B——回填回合两轮独立重算
  逐项一致）；④monitor 工件两轮结论同构（12:30/12:45）：
  overall_status=warn、partial=false——6/6 服务 healthy/running、5/5 端点
  200 且延迟全部正常，**唯一 warn = api 容器 restart_count=1 达
  restart_warn=1**（两轮同一静态累计值；静态累计阈值语义，**非服务故障**；
  monitoring_ready=false）；⑤insights-summary（12:45 刷新后）：18 个
  历史样本 ok=1/warn=17/critical=0、当前 warn 连续 17 条（最新样本服务
  全 healthy、端点全 200，唯一阈值告警来自 api restart_count=1）。
  **M14-21 遗留边界「管道真实三步运行与下一轮观察」闭环为已验收——两轮
  成功证明重复调度执行，不构成长期稳定性证明；未决项保留：外部告警
  接入、指标时序存储/查询、阈值随时间标定、真实客户端验收、>60s/
  真实负载/跨机长稳、AGC 发布；下一步建议 M14-23「监控告警语义修复/
  阈值演进」（区分静态累计 restart_count 与新增 restart、引入恢复态——
  依据 17 连 warn 生产事实）。`production_ready=false` 不变**。证据
  `docs/evidence/m14-22-monitoring-pipeline-production-acceptance/`。

- M14-21 监控洞察接入持续管道（`tools/ops/monitoring_pipeline.py` 三步化 +
  `tools/ops/monitoring_insights.py` 默认输入对齐 history canonical 输出 +
  契约测试 52→63/91→93/pipeline_task 预算 pin 三步化；**合并收口（回填
  2026-09-13）：已随 PR #98 合并 main（merge commit
  `1b89d9182566ba0ff4afe8f02893acefae94fb43`，feature head `1f131aa`，
  合并后 main CI run `34737912550` 5/5 job SUCCESS）；遗留观察边界
  「管道真实三步运行与下一轮观察」已由 M14-22 真实调度验收闭环——下文
  开发时点表述为快照**）。持续管道序列由 monitor → history 升级为
  **monitor → history → insights**：insights 仅在 history status=ok 后运行
  （history.jsonl 完整落盘才可洞察），任一前置失败/跳过以固定词汇原因
  （`monitor-status-<status>` / `history-status-<status>`）入档且前置步骤
  退出码/类别如实保留绝不遮蔽——insights 失败不改变 monitor/history 事实；
  修复**双路径事实源**：insights 默认 source 由 M14-15 切片遗留的
  `.verify/artifacts/m14-13-monitor-history-retention/`（无写入者）改为
  **直接引用同仓 `monitoring_history.DEFAULT_OUTPUT_DIR` 常量**
  （`.verify/artifacts/m14-13-monitoring-history/`——契约测试锁定
  pipeline/history/insights 三方 resolve 全等，canonical 输入自此恒有
  写入者）；固定命令白名单新增**唯一** insights 精确形态（`--execute` +
  既有精确确认短语 `EXECUTE READ-ONLY MONITORING INSIGHTS`，与工具自身
  门禁逐字一致，回归测试锁定；与管道/monitor 门禁短语互不通用）且
  **恒不带 `--source`**——canonical 输入经已修正默认值生效，`--source`/
  `--event-limit` 注入一律拒绝且内层零调用；insights 有界超时 5–50s
  （默认 15s），三步硬顶之和 540+120+50=**710s < PT12M=720s** 执行时限
  （monitor/history 界与默认不变——兼容面保留；task 注释与预算交叉 pin
  测试同步三步口径）；报告 config/stages/Markdown 加 insights stage
  （产物两固定名 + SHA-256 + 字节数；目录缺失如实 `artifact-dir-unreadable`），
  schema_version 仍 1（加法演进），安全面不变（无绝对本机路径/无子进程
  原文/无 env/token，写前 redact_secrets 终防线）。验证：监控家族三套件
  **238 passed**（TDD RED 先行后 GREEN）+ 监控全家族五套件 **510 passed**
  + 全量 services/api 套件 2496 passed / 34 failed（34 失败经主仓同
  commit 基线对照确认与 main@9977ece 完全一致——本切片零触碰的环境
  敏感域既有失败，非本切片引入）+ ruff +
  `py_compile` + `git diff --check` 全过 + 合成端到端 **40/40 PASS**
  （fake-runner 四场景退出码/固定词汇 skip 原因/报告卫生面 + 真实只读
  insights 于 canonical 目录形态 EXIT 0 + `--source` 注入拒绝——全程
  临时目录）。**开发回合零生产执行、零 scheduler mutation、零 canonical
  `.verify` 触碰；`production_ready=false` 不变**。证据
  `docs/evidence/m14-21-monitoring-insights-pipeline/`。

- M13-15 Harmony 治理运行时验收（docs-only，`docs/m13-15-closeout`，PR #96）——M13-14 结构性修正（固定 header 于 Scroll 之外）的**设备端运行时重新测量**（模拟器 `127.0.0.1:5555`，app PID 3826，隔离 mock `tools/harmony_mock` 端口 8765，host 8000 生产栈未触碰）：固定 header 在 load/reload/tab-return/error/recovery/deep-scroll **全状态可见**；加载中刷新按钮**可见但禁用**（防重复刷新），加载/错误/恢复后重新启用（`node scan-refresh-enabled.cjs .` 可复现逐态验证）；只读边界端到端成立（零写操作/零载荷渲染/零账号-token-密码持久化）；hilog 8538 行（`node scan-hilog-crash-markers.cjs hilog-full.txt` 退出码 0）**0 FATAL/0 AppCrash/0 AppFreeze/0 JS_ERR**；HAP 515871 bytes / SHA256 `a5829186e8c7f309f88d993db2b20ba5dfa02ce9db76e622183d849adff46095`；证据 `docs/evidence/m13-15-harmony-governance-runtime-acceptance/`。

**mock-only 边界**：未接真实 provider/生产后端/生产 DB，零 `apps/harmony/**` 改动，`production_ready=false` 不变。

- M14-15 监控历史洞察/告警摘要第 1 切片（`tools/ops/monitoring_insights.py` +
  `services/api/tests/test_monitoring_insights.py` 90 项契约测试；
  **合并收口（回填 2026-09-13）：已随 PR #90 合并 main（merged_at
  2026-09-12T18:10:07Z，merge commit `ce10060`，feature head `acdbbb5`；
  PR CI run `34710154644` 与合并后 main CI run `34710372281` 均 5/5 job
  SUCCESS）——合并 = 代码入库 + CI 绿**；
  **开发回合零生产执行、零 canonical 仓库/`.verify` 触碰——全部验证用
  合成样本，不等于外部告警接入，`production_ready=false` 不变**）。本地
  只读工件 → 安全 JSON+MD 洞察摘要：输入三形态（`history.jsonl` 文件 /
  含它的目录（默认 gitignored
  `.verify/artifacts/m14-13-monitor-history-retention/`——本切片指定新
  输入位，仓库现有工具尚无写入者）/ M14-12 monitor 工件目录——校验/
  去重/排序**委托同仓 M14-13 `monitoring_history.py` 已测函数**，schema
  单一事实源，固定词汇拒绝原因透传）；洞察最小集（时间范围+样本数+
  时长、overall_status 计数、availability 计数+比率、degraded/critical
  事件列表（非 healthy 服务+非 200 端点明细，`--event-limit` 默认 50、
  1–500，超界截断计数显式保最新）、逐端点延迟 min/p50/p95/max
  （nearest-rank）+非 200 计数、逐服务 restart/日志 error/非 healthy
  样本汇总、连续失败/恢复（当前连胜+当前连续 non-ok、最长 non-ok 连败
  区间、失败/恢复转移计数+有界时间戳、逐端点当前连续失败）、最近样本
  状态）；**fail-closed**——行序非严格递增（乱序/重复/同时间戳逆序）、
  跨 project 混档、样本数超 5000、schema 不完整、partial/incomplete、
  非有限非负延迟一律拒绝且**输出零写入**；默认 **plan 完全惰性**（零
  读取/零写入/零 Store 构造），**execute** 需 `--execute` + 精确确认短语
  `EXECUTE READ-ONLY MONITORING INSIGHTS`（一字不差），缺一/近似即
  EXIT 2 零读取；输出 `insights.json` + `insights-summary.md` 同目录
  tmp+fsync+os.replace **原子写**（仅校验全过后才写、零 tmp 残留、
  symlink 全路径拒绝含 mkdir 穿越防御）；**零墙钟**（生成时间戳取自
  最新样本，两遍逐字节相同）；**报告卫生：stdout/输出绝无绝对本机路径
  （恒仓库相对或纯名）/原始日志行/密钥/secret/生产容器 ID，被拒值不
  回显**；零子进程/零网络/零容器面/零计划任务/零 env 读取（源码契约
  token 锁定 + socket/subprocess 双阻断端到端）。验证：聚焦 **90
  passed**；M14-13 回归 **164 passed** 零回归；监控全家族五套件合并
  **484 passed**；ruff/py_compile/`git diff --check` 全过；合成数据端到
  端演示（M14-13 → 默认源位 → 全默认 plan+execute，exit 0、确定性逐
  字节相同）。诚实边界：仅本地工件洞察，不接外部告警（无发送/通知/
  webhook），canonical 真实历史当前仍单样本（趋势列单点值如实呈现）；
  证据见 `docs/evidence/m14-15-monitoring-insights/`。
- M14-14 持续/定时监控采集 + 历史管道 readiness（`tools/ops/monitoring_pipeline.py`
  + `tools/ops/monitoring_pipeline_task.py` +
  `tools/ops/run_monitoring_pipeline_silent.vbs`；
  **合并收口（回填 2026-09-13）：已随 PR #89 合并 main（merged_at
  2026-09-12T17:28:55Z，merge commit `f6f0356`，feature head `23a0390`；
  PR CI run `34708110486` 与合并后 main CI run `34708350434` 均 5/5 job
  SUCCESS）——合并 = 代码入库 + CI 绿，持续运行仍为零**；
  **开发回合零真实管道
  执行（execute 模式从未运行）、零计划任务注册/改动、零 Docker/零生产
  HTTP/零 env 读取——交付的是 readiness，不证明持续运行**）。管道把既有
  M14-12 `production_monitor.py` 与 M14-13 `monitoring_history.py` 安全组合
  为单次执行：默认 **plan 完全惰性**（零 subprocess/零网络/零生产读取/零
  调度器改动，Runner 零构造）；**execute** 需 `--execute` + 精确确认短语
  `EXECUTE READ-ONLY MONITORING PIPELINE`（一字不差），缺一/近似即 EXIT 2
  且零 Runner 构造/调用（fail-closed）；**固定命令白名单门（结构性）**——
  仅两个精确固定形态（monitor `--execute --confirm "EXECUTE READ-ONLY
  PRODUCTION MONITORING"`（与 monitor 自身短语逐字一致，回归测试锁定）；
  history 全默认参数），任何其它 argv 在执行之前拒绝，无 shell=True、无
  用户可注入命令/URL/env 展开，子进程输出只取 returncode（stdout/stderr
  绝不持久化/回显）；**序列** monitor → history——history 仅在 monitor
  exit 0 后运行，失败如实保留绝不遮蔽；有界超时（monitor 60–540s 默认
  480s、history 10–120s 默认 45s；硬顶之和 660s < 计划任务执行时限
  PT12M=720s < 重复间隔 PT15M——调度器绝不先于内部超时杀整任务）；
  **fail-closed 重叠锁** `pipeline.lock`（O_CREAT|O_EXCL；本轮零
  stale-lock 清理）；schema v1 JSON+MD **原子报告**仅安全事实（状态/退出
  码/时长/固定命令身份（无绝对本机路径）/脱敏错误类别类名/产物名+
  SHA-256+字节数（差集发现、每步 ≤8 个 hash、超界记数）），写前
  redact_secrets 终防线。计划任务 readiness 管理器：固定身份
  `AIOS-Monitoring-Pipeline`/`urn:aios:m14-14:monitoring-pipeline`（与
  M14-06 恢复任务零身份冲突）+ PT15M 保守重复间隔（无 Duration=无限期）
  + IgnoreNew/Hidden/InteractiveToken/LeastPrivilege/电池不禁启不停；
  plan/generate/status/install/uninstall 五子命令，**install/uninstall 各
  自需精确短语 `EXECUTE MONITORING SCHEDULER CHANGE`**（缺一即零
  schtasks 调用）；结构性 schtasks 白名单门（读路径恒零 mutation，仅两
  查询形态；mutation 仅 `/Create /TN <固定名> /XML <单个 .xml>` 与
  `/Delete /TN <固定名> /F` 两精确形态——create 绝不 /F）；绝不覆盖同名
  任务（双重存在性确认）；uninstall 仅 exact-owned 才删除；归属判定适配
  M14-06 实证归一化 + /XML 字节形态四形态解码 + DOCTYPE/ENTITY 解析前
  拒绝（XXE 加固）+ XML 生成侧转义；**实际注册 supervisor-only（提升
  令牌）——本回合零安装/零卸载/零注册**。静默 VBS 入口：仓库根自脚本位置
  推导、隐藏窗口 Run(...,0,True)、退出码透传、恒调 repo 自带
  `.venv\Scripts\python.exe` 携带管道门禁旗标。**supervisor R2 阻断缺陷
  修正（同分支 amend）**：`cmd_generate` 旧以 UTF-8 写出声明 UTF-16 的
  任务 XML——外部解析器（System.Xml `XmlDocument.Load`）报「no Unicode
  byte order mark」拒载；修正为 **UTF-16 with BOM 字节**（与 XML 声明及
  install 临时文件字节完全一致）+ 落盘后回读原始字节经字节形态解码与
  归属校验复核，并新增逐字节契约测试（UTF-16 BOM 起始 + 声明一致 +
  解码/归属校验通过——旧 UTF-8 字节形态必失败，纯文本 round-trip 不足
  以锁定）。契约测试
  `test_monitoring_pipeline.py` **52 项** + `test_monitoring_pipeline_task.py`
  **79 项**（FakeRunner/FakeSchtasks/临时目录，含 monitor/history/
  startup-task 既有契约回归 pin、VBS 契约与上述 R2 字节级回归）；邻居回归
  `test_monitoring_history.py` **74** / `test_production_monitor.py` **189** /
  `test_windows_startup_task.py` **66** 全 passed（五套件合并 **460
  passed**）；ruff/py_compile/`git diff --check` 过。**诚实边界：
  readiness ≠ 持续运行证明；管道真实首跑与计划任务首次注册均待
  supervisor 获准窗口；TimeTrigger/Repetition/StartBoundary 注册后归一化
  未经真实安装实证（首注册若漂移按 malformed fail-closed）；stale-lock
  清理本轮零实现（外部强杀留锁 → 下次可见拒绝，操作者人工删）；
  `production_ready=false` 不变**；详见
  `docs/evidence/m14-14-monitoring-pipeline/README.md`。
- M14-13 监控历史索引 + 有界留存 + 趋势摘要 + 首次真实历史构建结果
  （`tools/ops/monitoring_history.py`，**工具交付并合并（PR #87）；
  开发回合未执行真实历史构建——结果回填回合已从 canonical main
  独立执行首次真实构建（见本条末尾结果）**；本 Claude 开发回合仅做本地
  commit，supervisor 审查与 remote 发布在其后进行）：对既有 M14-12 monitor JSON
  工件（默认 gitignored `.verify/artifacts/m14-12-production-monitoring/`，
  `--source-dir` 可覆盖）建立**只读**安全索引——仅发现 `monitor-*.json`
  （stem 严格白名单 `monitor-YYYYMMDD-HHMMSS` 含日历合法性，被拒名不
  回显）；严格 schema 校验（version/tool/milestone/mode/project 白名单/
  双 UTC 时间戳格式与顺序/overall_status∈{ok,warn,critical}/partial 恒
  false/阈值计数类型/六 compose 服务/六容器 RestartCount/五端点状态+
  延迟（有限数值）/六日志 error_total；incomplete/partial/malformed 一律
  fail-closed 输出零写入）；SHA-256 逐文件去重（同哈希保留 (collected_at,
  stem) 最小者，duplicate_count 显式；同 (project, collected_at) 不同
  哈希 = conflicting-duplicate 拒绝）；(collected_at, stem) 确定性排序；
  保留最新 N 条（默认 500、硬顶 5000）+ 显式 omitted_older_count 与
  oldest/newest 边界，**源工件永不改动/删除**；输出原子
  `history.jsonl`（紧凑记录：hash/stem/collected_at/project/
  overall_status/partial/threshold_counts/compose health/restart/端点
  状态+延迟/日志 error 总计——绝无原始日志行/密钥）+
  `history-summary.md`（状态计数/availability/degraded/critical、
  first/last、逐端点延迟 min/p50/p95/max（nearest-rank）、逐服务
  restart/error 总计、duplicate/omitted 计数），**生成时间戳取自最新
  源样本 collected_at——零墙钟、输出逐字节可复现**；symlink 全路径
  拒绝（源文件/源目录/输出/祖先）；tmp+fsync+os.replace 原子写（失败
  清 tmp 零残留）；零子进程/零网络/零容器面/零计划任务/零 env 读取
  （源码契约锁定）；一切 I/O 经 Store 注入。73 项契约测试 + 组合回归
  262 passed（M14-12 套件零回归）；开发回合零生产执行、零 canonical
  `.verify` 写入（全部验证用合成样本临时目录）。交付随 **PR #87**
  合并 main（merged_at 2026-09-12T08:13:50Z，merge commit
  `d2ffc49b2770891227b52aea0307fb969969c7e2`，feature head
  `b1201d6d041ae3ea492ee918d4572584a6c47b02`，远端 feature 分支已删除；
  PR CI run `34682507203` 与合并后 main push CI run `34682734884` 均全部
  5 job（Web/API/Docker/Android/Release tools）SUCCESS）。**首次真实
  历史构建（2026-09-12，结果回填回合从 canonical main `d2ffc49` 独立
  执行，`py -X utf8` 连跑两遍）**：源 canonical
  `monitor-20260911-173920.json`（SHA-256
  `740c031eb3cd452a98ef0e0b70be92f0a2a8bc33d417ff0c72436ee25ed4a458`，
  两次运行前后逐字节不变）→ gitignored
  `history.jsonl`（SHA-256
  `a71ff7e2816e55b1a2c964024cdeb8b00ba4fff6de482b3165ae86556dac5ae0`）
  与 `history-summary.md`（SHA-256
  `80535c3a41699137bd52fdb37ed06b2c5c57f3cd1bbdafdab7bb306c351a7be`，
  两文件两遍输出 `cmp` 逐字节相同，均与 supervisor 给定期望值一致）；
  恰 1 行合法 JSON：`overall_status=ok`、`partial=false`、行内
  `artifact_sha256` 与源哈希匹配、ok=34/warn=0/critical=0、六服务
  healthy+restart 0、五端点全 200（7.088–27.641ms）、日志 error 全 0。
  **仅闭环历史数据面工具证据 + 单样本首次真实构建——持续/定时采集与
  调度、外部告警接入、指标时序存储/查询、阈值随时间的标定、跨机监控
  仍属未决；`production_ready=false` 不变**；证据见
  docs/evidence/m14-13-monitoring-history/
- M14-12 生产监控/告警 readiness 开发切片 + 首次真实只读生产监控结果：
  只读采集 + 阈值判定 + 证据
  报告（`tools/ops/production_monitor.py`，**工具交付并合并（PR #85）；
  开发回合未执行生产采集——supervisor 已于合并后执行首次真实只读
  监控（见本条末尾结果）**；
  本回合不接外部告警系统；本 Claude 开发回合仅做本地 commit，supervisor
  审查与 remote 发布在其后进行）：默认 plan 零
  subprocess/零网络/零生产读取（plan 报告零状态宣称）；execute 需
  `--execute` 旗标 + 精确确认短语 `EXECUTE READ-ONLY PRODUCTION
  MONITORING` + 全部阈值在硬顶内（R1 起非有限浮点 nan/inf/-inf 拒绝；
  `--project` 严格白名单——ASCII 字母数字开头、仅字母数字/连字符/
  下划线、≤64，被拒值不回显；均在 plan 报告写入/采集之前），缺一即
  EXIT 2 零采集；只读采集面
  固定画像（compose project `aios-m14-03-production-rehearsal`：compose
  ps + 六受管容器 inspect 五事实（state/health/RestartCount/image/
  started）+ 五默认端点 GET（Web 3011 `/`+`/login`、API 8000 `/health`、
  FunASR 8010/CosyVoice 8011 `/health`）状态+延迟 + `docker logs
  --tail` 容器日志安全错误摘要——只记匹配计数/级别/安全类别，原文绝不
  持久化）；一切 docker 命令经只读白名单门（仅 compose ps / inspect
  --format / logs --tail 三形态，stop/rm/kill/restart/down/exec/up/
  logs -f 等在任何执行之前拒绝；Windows 恒 CREATE_NO_WINDOW）；
  loopback 字面 IP/GET-only/`http.client` 直连零代理面与 M14-11 同款；
  采集器部分失败 `partial=true` + 安全类别（仅类别+异常类名）→
  `overall_status=incomplete`，缺失绝不当作 healthy；阈值全部含边界且
  warn 恒可见（compose 6/6 healthy、五端点恒 200、容器 health、
  RestartCount、日志错误计数、端点延迟 warn/critical）；schema v1
  JSON+Markdown 原子写（同目录 tmp+fsync+os.replace，拒绝 symlink
  组件/越界 stem）默认落 gitignored
  `.verify/artifacts/m14-12-production-monitoring/`（`--artifact-dir`
  自定义路径为操作者显式自选覆盖，位置与 gitignore 状态由操作者负责）；
  `monitoring_ready`
  仅采集完整且零 warn/critical 时 true——**≠ production ready，本工具
  绝不宣称生产就绪**；189 项契约测试锁定上述边界（含 supervisor 评审
  R1 修正回归：非有限浮点双路径、项目名白名单与零回显、artifact-dir
  口径、状态文档措辞 sweep；邻居回归 soak 61 /
  recovery 45 / startup 66 全绿）。交付随 **PR #85** 合并 main
  （merged_at 2026-09-11T17:34:05Z，merge commit
  `52980c637f4e39fec196a6563dbab1875faa6a8f`，feature head
  `80e599d07fb448766d97a105c99d83275a50784a`，远端 feature 分支已删除；
  PR CI run `34627846208` 与合并后 main push CI run `34628419347` 均全部
  5 job（Web/API/Docker/Android/Release tools）SUCCESS——CI 真实运行
  全绿）。**supervisor 于 2026-09-11T17:39:20Z–17:39:21Z 在 canonical
  main 执行首次真实只读生产监控**（gitignored
  `monitor-20260911-173920.json`（14185B）/`.md`（3330B），不入库）：
  compose `aios-m14-03-production-rehearsal` 六服务全部 running healthy、
  restart_count 全 0，五端点 GET 全 200（延迟 ms web-root 7.088/
  web-login 12.909/api-health 12.388/funasr-health 24.444/
  cosyvoice-health 27.641），逐容器日志 error_total 全 0，
  `partial=false`，阈值计数 ok=34/warn=0/critical=0，
  `overall_status=ok`，`monitoring_ready=true`——**单次只读快照全绿
  ≠ production ready**。本条目结果部分为 supervisor 给定事实的 docs-only
  回填（本 Claude 回合未执行监控/未部署/未重启服务/未触碰计划任务/
  未改 env/未读密钥/未写生产数据）。**仅闭环单次只读监控证据——持续/
  定时采集与调度、外部告警接入、指标历史与留存、阈值随时间的标定、
  跨机监控仍属未决；`production_ready=false` 不变**；证据
  见 docs/evidence/m14-12-production-monitoring/
- M14-11 生产 soak/并发彩排 harness + 有界只读生产 soak 执行结果
  （`tools/ops/soak_rehearsal.py`，开发回合不执行生产负载）：默认 plan
  零网络；execute 五要素门禁（`--execute` + 精确确认短语 +
  duration≤120s + concurrency≤8 + 总请求≤2000，超顶 fail-closed 零请求）；
  固定目标画像（Web 3011 `/`+`/login`、API 8000 `/health`，
  `--include-voice` 才加 8010/8011 低频 GET `/health`）；
  GET-only/unauthenticated/仅字面 loopback IP（零 DNS）/`http.client`
  直连零代理面；schema 版本化 JSON+MD 报告落 gitignored
  `.verify/artifacts/m14-11-production-soak/`（含每目标计数/分位延迟/
  吞吐/安全归类错误/deadline 语义，绝无 header/body/query/凭据/env 值
  入档）；61 项契约测试锁定上述边界。交付随 **PR #83** 合并 main（merge
  `14d7e2f`、feature `bc3b5ce`）；supervisor 于 2026-09-11 获准窗口执行
  三轮有界只读生产 soak **全部零失败**（120/300/2000 请求，concurrency
  2/4/4，p99 12.929–13.362ms，吞吐 18.462–36.644 rps，零
  `completed_after_deadline`，每目标全 200）；执行前后基线逐项一致
  （compose 6/6 healthy、五端点 200、api/web 容器 ID 与 started 不变、
  voice PID 1183/2061 不变、零恢复任务触发），语音面零负载（不宣称语音
  soak 或真实用户负载）；PR/main CI（run `34612290177`/`34612382356`）
  为已知外部 0-step 形态失败。仅闭环有界本地彩排 soak 证据——>60s 长稳、
  真实客户端负载形态、跨机等仍属未决；production_ready=false 不变；
  证据见 docs/evidence/m14-11-production-soak/
- M9-01 多用户与认证基座：users 表（alembic 0022）+ bcrypt 密码哈希 + JWT（HS256）
  + register/login/me/status 端点 + 全业务路径 Bearer 门禁；
  AUTH_SECRET 未配置 = 认证关闭且 status 如实透出（存量客户端零破坏）
- M8-00 冒烟脚本与 Docker CI 门禁
- M10-01 LLM 接入：OpenAI 兼容 gateway + rubric LLM judge（fail-closed 进复核，
  默认关闭保持确定性判分；真实端点冒烟脚本 infra/smoke_llm.sh）

### Fixed
- M14-115 provider-smoke preflight search 预检超时误报修复 + 当前生产恢复证据固化（恢复证据固化/缺陷修复/文档切片，分支 `ops/m14-115-provider-smoke-current-recovery`（独立 worktree，基于 main `cf0a512`（PR #201 merge = M14-114 China Bing 直连引擎合入，精确基点），单 local commit，不 push）：**缺陷**——`provider-smoke-preflight`（M14-112）用单一 `PROBE_TIMEOUT_SECONDS = 10.0` 覆盖全部探测，而 search 预检（`/search?format=json`）是唯一触发真实上游聚合的探测：supervisor 生产恢复（searxng 单容器 recreate，其余容器 ID 未变；China Bing `https://cn.bing.com` 直连启用，PR #201 已合 main `cf0a512`，CI run 35905222519 5/5 success）后真实聚合延迟实测 10.3s（search-smoke pass 10342ms，results=5 query_len=21）/12.6s（手工「Python asyncio tutorial」40 条含 bing 10 条，12664ms）/18.5s（手工「清华大学」22 条，18502ms）——固定 10s 把慢聚合误报为 `endpoint_timeout`（voice ready、LLM ready/model resident、search 工具性误报 blocked）。**修复（最小改动，常量+测试，不新增配置面）**——新常量 `SEARCH_PROBE_TIMEOUT_SECONDS = 30.0`（保守覆盖观测到的最大聚合延迟仍有界）；`_probe_json` 增加 keyword-only `timeout_seconds` 参数（默认 `PROBE_TIMEOUT_SECONDS`，voice（/health）/LLM（/api/ps）调用点零改动、10s 语义不变）；`_check_search` 传 search 档并在报告 search 槽位新增 `probe_timeout_seconds` 字段透出实际探测界（归因可检视）；两档均固定常量不开放覆写（有界性是契约的一部分）；模块 docstring/CLI `--help`/DEVELOPMENT.md 超时描述同步分档。**证据固化**——新 `docs/evidence/m14-115-provider-smoke-current-recovery/README.md`：supervisor 恢复事实 + 真实三步冒烟（search/voice/llm 全 pass，`provider-smoke-aggregate` 三项 pass，2026-09-23T18:57Z）+ 如实保留的失败 attempt（search×3 = WSLENV 透传漏项 envmiss/querymiss/endpointmiss，非 provider 失败；llm×1 = 256 tokens thinking-only 空 content 脚本正确 fail，第 2 次 MAX_TOKENS=1024、timeout 仍 300s，正文 12 chars，rubric [True,True] conf=1.0；voice = ASR 2682ms/42 bytes + TTS 22490ms/241964 bytes RIFF WAV），8 个 gitignored JSON 以 SHA256+字节数锚定。**诚实边界：不声称 release_ready/production_ready——provider-smoke 当前证据闭合但 long-soak/审批链/发布材料缺位；本切片零生产触碰、零 secret 读取；preflight 修复后未对生产 searxng 重跑（30s 档正确性由契约测试+真实延迟样本论证）。**验证：`test_provider_smoke_preflight.py` 55 passed（基线 54+新增 `test_search_probe_timeout_30s_voice_llm_10s`）+ `test_searxng_local_provider.py` 17 passed + `test_provider_smoke_evidence.py` 128 passed + ruff（默认与 --select F,E9）+ py_compile + git diff --check 全净（canonical venv）。同步更新 ROADMAP（M14-115 状态更新）、DEVELOPMENT（预检超时分档）与 PROJECT_STATUS 顶部任务结构（M14-115 接替顶部、M14-112 移为次席）。
- M14-37 LiveKit 默认拓扑稳定性（默认/受控浏览器模式开关 + 媒体面独立绑定）——分支
  `fix/m14-37-livekit-default-topology` 基于 `main@54e8005`（PR #113 merge），本 Claude 开发
  回合独占 worktree 单 local commit 不 push。背景（M14-35 遗留生产阻塞）：当前栈 LiveKit
  以 `--node-ip 127.0.0.1` 通告媒体且 UDP 仅绑 loopback，Chromium/WebRTC 默认不收集
  loopback ICE candidate，默认浏览器直连存在间歇性 ICE 失败（拓扑级不确定）；M14-35 R2 的
  `--allow-loopback-in-peer-connection` 受控 flag 只是验收口径，生产用户浏览器默认不具备。
  修复双侧：① 验收口径诚实化（`infra/verify_web_livekit_client.py`）——新
  `AIOS_LIVEKIT_BROWSER_LOOPBACK` 严格开关：未设置/`0` = **default 模式绝不注入 loopback
  flag**（代表生产用户默认拓扑，失败即真实生产阻塞证据）；字面 `1` = controlled 受控模式
  （M14-35 R2 口径保留）；任何其他值（10 变体）**ENV-BLOCKED fail-closed** 退出码 2，绝不
  静默当默认；flag 字面量收敛为 `LOOPBACK_FLAG` 常量全源码唯一定义处（契约测试锁定恰好
  出现一次，杜绝旁路硬编码）；results.json 新增 browser 段（mode/flag present/argv 摘要，
  永不泄露 JWT/token）。② 媒体面独立绑定拓扑——`AIOS_LIVEKIT_BIND_IP` 单独把 livekit
  绑本机 LAN IP（端口回落链 LIVEKIT_BIND → BIND → 127.0.0.1，未设置存量行为零变化；
  node-ip 回落链 EXTERNAL → LIVEKIT_BIND → 127.0.0.1），浏览器拿到常规 LAN candidate 无需
  受控 flag，API/Web 仍走 `AIOS_BIND_IP` 不整体公开；`HOST_LIVEKIT_BIND_IP` 透传
  settings `host_livekit_bind_ip`；`validate_exposure` 新增 LiveKit-only 公开分支
  fail-closed：非 loopback 绑定要求强 `LIVEKIT_API_SECRET`（≥32 字节且非仓库公开默认
  占位值）+ 浏览器可达 `PUBLIC_LIVEKIT_URL`（不得缺失/容器内部/loopback），API/Web 面
  公开时 M9-06/M9-07 原四项校验语义零改动；rework（同 commit amend）：
  `livekit_bind_ip` 经 stdlib ipaddress 解析，wildcard（`0.0.0.0`/`::`）与非法
  字面量任何面状态下 fail-closed 拒绝（`--node-ip` 不能通告 wildcard，错误信息
  要求具体本机 LAN IP；空串保留 compose「未启用」哨兵；IPv4-mapped 先解包再
  分类），browser 段脱敏断言由占位恒真改为真实否定（token/JWT/secret 字样不得
  出现）；文档 `.env.example` + `docs/DEVELOPMENT.md`
  （一键命令、回落链、0.0.0.0 警告、TURN 后备衔接、验收口径）。测试新增 14 个函数（开关
  语义 4 含非法值参数化 10 变体、argv 纯净性、browser 段可审计与脱敏 3、源码文本契约 2、
  暴露校验纯函数 2、compose 渲染矩阵 1——`docker compose config` 渲染不启容器，锁定
  livekit 走 LAN 而 api/web 仍 loopback + node-ip 回落链；rework 另 +1 fail-closed
  用例）。本地验证：聚焦 77 passed（含 rework 用例）、
  ruff/py_compile/`git diff --check` 全绿、增行 secret 扫描 0 真实凭据命中；真实默认浏览器
  验收 **8/8 连跑 verdict=passed**（gitignored `.verify/m14-37-default-topology/run1..run8`：
  每轮 mode=default、loopback_flag_present=false、token/connect/data/mic/cleanup 五步全
  passed、ws_url=ws://127.0.0.1:7880、DOM 无 JWT、检测窗口 console 零错误、生产栈零重启
  零 env 变更）；受控回归 1/1 passed（mode=controlled、flag present——M14-35 R2 旧口径
  不破坏）；非法值探针 ENV-BLOCKED 退出码 2 无 results.json；8 连跑后本 worktree 孤儿
  进程扫描 FOUND 0（M14-36 不回归）。诚实边界：8/8 是间歇性失败未在本批复现的实证而非
  loopback 拓扑已稳定（生产栈绑定未动，间歇性 ICE 风险仍在）；拓扑修复以能力形态交付，
  实际切换（LAN 绑定 + 强 secret + 可达 URL 后 up -d）与切换后默认拓扑验收留运维显式
  执行；不覆盖远程设备/跨 NAT（M10-05 TURN 后备域）/多人/重连/长稳；不构成
  `production_ready=true` 依据。证据 `docs/evidence/m14-37-livekit-default-topology/README.md`。
- M14-36 Web 验收工具进程生命周期修复（Windows 孤儿进程树精确回收）——分支
  `fix/m14-36-acceptance-process-cleanup` 基于 `main@3a5c095`，本 Claude 开发
  回合独占 worktree 单 local commit 不 push。缺陷（监督者盘点实证）：
  `infra/verify_web_livekit_client.py` 旧版 start_web 以 npm 包装链
  （mise.exe → cmd.exe npm.cmd → node）为 Popen 对象、finally 只 terminate
  该包装器单 PID——Windows 进程终止不级联子进程，`next start` 的 node.exe
  与中间 shim 全部存活为孤儿，跨次验收累计 26 个 node.exe/mise.exe 孤儿
  进程锁死 worktree 文件句柄。修复只动验收工具、零生产服务触碰：
  ①`resolve_node_executable()` 以 `node -p process.execPath` 解析真实 node
  可执行文件，直接 Popen `[<真实node>, <next_bin()>, "start", "-p", <port>]`
  （Popen PID 即最终长命进程本身，无中间 shim）；`next_bin()` 惰性解析
  next CLI 真实入口（npm workspaces 提升 → 仓库根 node_modules 优先，
  兼容 apps/web 本地；全缺 ENV-BLOCKED fail-closed）；②`stop_process_tree()`
  有界精确树回收：Windows 恰 `taskkill /PID <Popen pid> /T /F`（只该 PID
  树，绝不按端口/进程名扫杀——无 /IM、pkill、killall、netstat、Get-Process、
  wmic）；POSIX `start_new_session=True` 自成进程组 → SIGTERM → 有界宽限
  → SIGKILL；已退出零动作；③main finally 换用 stop_process_tree。TDD
  新增 `test_verify_web_livekit_client.py` 20 项全 mock 契约测试（probe
  argv/平台分支/树杀语义/文本锚点与禁词，绝不真实执行 taskkill/killpg）。
  验证：聚焦 20 passed、全量 services/api **2826 passed / 0 failed /
  33 skipped**、ruff（services/api + infra 脚本）+ py_compile +
  `git diff --check` 全过；真实受控浏览器验收一次执行 **13/13 checks
  verdict=passed exit 0**（复用生产 API/LiveKit/DB 零重启；token/connect/
  data/mic/cleanup 五步全 passed、DOM 无 JWT、检测窗口 console 零错误；
  受控条件同 M14-35 R2 loopback flag 口径），验收前后孤儿扫描
  （Win32_Process：node/mise/cmd 命令行含本 worktree 路径）均 **FOUND 0**
  ——旧缺陷形态下退出后必然残留，修复后退出即零残留。边界：POSIX 组杀
  仅全 mock 契约验证（未在 POSIX 真机跑）；单次验收不穷尽外部强杀等
  异常路径（但该路径下孤儿面已最小化——无中间 shim 链）；默认拓扑 ICE
  间歇性失败未消除（独立生产阻塞项）；`production_ready=false` 不变。
  证据 `docs/evidence/m14-36-acceptance-process-cleanup/README.md`（原始
  证据 gitignored `.verify/m14-36-acceptance-process-cleanup/` 不入库）
- M14-29 sidecar status 路径契约修复（已随 **PR #108 合并 main**——feature
  head `527c454`、merge commit `1b6d862`，PR CI run `34933123493` 与合并后
  main CI run `34946366049` 均 5/5 job SUCCESS；分支
  `fix/m14-29-sidecar-status-path` 基于 `d19c296`，2 文件窄改）：M14-28
  受控生产验收步骤 4 暴露的确定性缺陷——控制器
  `status_file_relpath` 返回 artifacts **目录**而非 status 文件，
  `cmd_start` 将其作为 `--status-file` 传给 sidecar，sidecar fail-closed
  守卫正确拒绝目录目标（`unsafe-status-target`）于监听前退出，20s 落档
  等待超时、rc 1（原始证据：主仓库 gitignored
  `.verify/m14-28-voice-health-production-cutover/`，不入 git）。修复只改
  调用契约、绝不绕过守卫：拆分 `artifacts_dir_relpath`（目录，锚定
  manifest.log/日志提示）与 `status_file_relpath`（恒
  `<目录>/sidecar-status.json` 精确文件，仓库内 repo-relative/仓库外绝对
  posix）；start 的 spawn argv/落档等待/身份核验 probe 与 stop/status
  全部 probe 调用收文件路径；信号语义与保护边界零改动。TDD 回归：
  新增 8 项测试（修复前 8 failed/105 passed，修复后 **113 passed**，
  既有安全测试零削弱）；M14-27 套件 35 passed、ruff/py_compile/
  `git diff --check` 全过。M14-28 真实验收已在合并后整体重跑闭环
  （2026-09-15 于 merge commit `1b6d862` 复跑 **9/9 PASS**，sidecar
  切换/生命周期/监控集成范围；窗口内语音引擎停机、voice 端点 502 如实
  透传——不宣称语音链路全绿；pipeline overall failed 为环境真实状态而非
  任务失败，详见 `docs/evidence/m14-28-voice-health-production-cutover/README.md`），
  production_ready=false 不变。详见
  `docs/evidence/m14-29-sidecar-status-path/README.md`。

- M14-20 监控历史索引历史 incomplete 工件修复（本地 commit 待
  supervisor 审查发布）：M14-14 管道定时运行后默认源目录混有 2026-09-12
  栈修复期间 monitor 自产的历史 `partial=true + overall_status=incomplete`
  工件（时点 31/33），`tools/ops/monitoring_history.py` 旧「任何
  incomplete 一律整体拒绝」语义令其每轮 EXIT 2 零输出——监控历史永久
  零索引。修法 = 新增纯谓词 `is_recognized_incomplete`：识别窄类（完整
  monitor 身份 schema_version/tool/milestone==M14-12/mode==execute +
  incomplete/partial=true 共现对——monitor 契约中二者恒共现）→ 整件跳过
  不入档（`skipped_incomplete_count` 显式于 summary/摘要 MD/stdout；源
  文件绝不改动/删除；跳过件内容绝不进入输出——仅计数）；完整
  ok/warn/critical 样本照常严格校验入档；其余任何 incomplete/partial
  形态（身份不符/矛盾组合）仍 fail-closed；候选全为 incomplete → 新固定
  词汇 `no-complete-sources` 拒绝；`build_samples` 签名不变
  （monitoring_insights 委托面，跳过语义同样生效）；`history.jsonl` 记录
  schema 零改动。契约测试新增 9 + insights 委托回归 1（TDD RED 先行）；
  验证 = 聚焦 83 passed + 邻居四套件 411 passed + ruff/py_compile/
  `git diff --check` + 真实 canonical 源目录端到端实证（39 工件：exit 0、
  8 条完整记录入档、跳过 31 计数显式、源逐字节不变、两遍输出逐字节
  相同）。**不删除/不改写任何历史源工件（跳过而非清理是有意设计）**。
  详见 `docs/evidence/m14-20-monitoring-history-historical-incomplete/`。
- M14-19 CosyVoice bootstrap ModelScope 模型下载载荷过滤（**合并收口
  （回填 2026-09-13）：已随 PR #95 合并 main（merged_at
  2026-09-13T00:50:31Z，merge commit `4c9458f1f6d05857edb209f463887b48b7774b
  a4`，feature head `f63551b00be2458f2f52a223398ceb8f40583420`；PR CI run
  `34728812943` 与合并后 main push CI run `34729005137` 均全部 5 job
  SUCCESS）——下文「本地 commit 待 supervisor 审查发布」为开发时点快照**）：
  模型下载原为无过滤 `snapshot_download(model_id,
  local_dir=...)`——整仓下载 ≈9.85GB（2026-09-13 ModelScope API 实测
  `FunAudioLLM/Fun-CosyVoice3-0.5B-2512` 共 19 文件），其中 ≈4.44GB 与所选
  运行时无关（`llm.rl.pt` 2.02GB 固定 commit 全仓零引用 /
  `flow.decoder.estimator.fp32.onnx` 1.33GB 仅 `load_trt=True` 路径 /
  `speech_tokenizer_v3.batch.onnx` 0.97GB 仅训练单例路径 / 宣传图与仓库
  元数据）。修法 = 新增 `tools/voice/cosyvoice_model_payload.py` 载荷契约
  模块（仅标准库；`RUNTIME_PAYLOADS` 按 model_id 注册 12 精确路径白名单 +
  11 项 strict 必需集），bootstrap 下载段经它 fail-closed 解析后以
  `snapshot_download(..., allow_patterns=[...])` 下发（modelscope 1.20
  受支持参数；断点续传/缓存语义不变），下载后逐一存在性校验必需文件；
  未知 model_id / 空·畸形白名单 / 必需件未被白名单覆盖一律拒绝
  （modelscope 空列表语义 = 不过滤 = 整仓）。**CosyVoice-BlankEN/\* 经源码
  + 生产 venv 探针实证属真正必需载荷**（cosyvoice.py:200 override →
  `Qwen2Encoder(Qwen2ForCausalLM.from_pretrained)` + `AutoTokenizer`，缺
  `model.safetensors` 即 OSError）——保留下载；白名单而非 ignore 列表：
  上游新增文件默认排除（fail-closed）。bash 侧四文件载荷判定/缓存回落/
  wetext 预热零改动；净效果 = 新冷机 ≈5.4GB（**-45%**）。契约测试 6 项
  新增（必需件放行/无关资产排除/BlankEN 显式选择语义/fail-closed/
  fnmatch 语义镜像/bootstrap 调用形态）。
- M14-18 CosyVoice 最小运行时 openai-whisper triton 元数据冲突修复（生产
  bootstrap 实证；**合并收口（回填 2026-09-13）：已随 PR #93 合并 main
  （merged_at 2026-09-12T21:53:44Z，merge commit `cc782b0`，feature head
  `2185bdc`；PR CI run `34721050144` 与合并后 main CI run `34721233549`
  均 5/5 job SUCCESS）；其后 PR #73 合并产生 main `42653b7`，merge-main
  CI run `34726676218` 亦 5/5 SUCCESS。合并 = 代码入库 + CI 绿；生产实际
  升级与冷启动复验仍为 supervisor 受控执行中，非完成宣称**）：M14-17 终局 CUDA
  闭包恢复已成功（2026-09-13 生产 service.log：torch `2.11.0+cu128` /
  triton `3.6.0` 及全部闭包成员就位），但 `cosyvoice-runtime-requirements.txt`
  的 `openai-whisper==20231117` METADATA 声明 `triton<3,>=2.0.0`（无环境
  标记）——与闭包 `triton==3.6.0` 冲突，`pip check` 附加门禁被「openai-
  whisper 20231117 has requirement triton<3,>=2.0.0, but you have triton
  3.6.0」卡死 FAIL；且清单分支装 20231117 时该约束触发 pip 回溯把 torch
  一路降级（实证 2.14.0→…→2.3.1）再连带降级 CUDA 闭包。修法 = **升级 pin
  而非绕过门禁**：`openai-whisper==20250625`（METADATA `triton>=2`，
  x86_64/linux 环境标记、无上界）与 cu128 闭包共存，运行时依赖集合与
  20231117 完全一致（more-itertools/numba/numpy/tiktoken/torch/tqdm，torch
  无版本约束，不替换 torch/CUDA 包；supervisor 只读 dry-run 确认 + PyPI
  sdist PKG-INFO 直读复核）；CosyVoice 固定 commit `074ca6d` 用到的两个
  API（`whisper.log_mel_spectrogram(audio, n_mels=128)` 与
  `whisper.tokenizer.Tokenizer(encoding=…, num_languages=…, language=…,
  task=…)`）经 20231117（生产 venv 已装源码）vs 20250625（sdist）逐字 diff
  实证**源码级不变**（tokenizer.py 无差异、log_mel_spectrogram 仅
  docstring 更新且明确支持 n_mels=128；生产 venv 只读探针 import + 签名
  实跑通过）。禁止以 `--no-deps` 装清单、强制降级 triton、改写已装
  dist-info 或弱化 pip check 绕过（M14-17 门禁/闭包契约/一致性探针一字
  不动）；官方 requirements.txt 在固定 commit 仍 pin 20231117——本清单
  **有意偏离**官方 pin。注意 20250625 在 PyPI 仅 sdist（无 wheel），pip
  从源码构建（纯 Python 包）。契约测试新增 3 项：
  `test_openai_whisper_pin_bump_contract`（唯一精确 pin + 升级依据证据
  锚点）、`test_openai_whisper_triton_no_bypass_contract`（两文件全生效行
  禁 `--no-deps`/`--force-reinstall`/`--ignore-installed`/triton 降级 pin/
  dist-info 改写 + pip check 门禁保持 `if !` fail-closed 形态）、
  `test_whisper_api_compat_contract_when_installed`（whisper 可导入环境的
  两 API 签名回归；canonical venv 无 whisper 显式 skip）。验证：聚焦
  `test_voice_local_scripts.py` **34 passed + 1 skipped** + `test_voice_
  service_control.py` 回归 **64 passed** + ruff + `bash -n` +
  `git diff --check` 全过（canonical venv 解释器仅执行，零 canonical 检出
  改动）。**本切片只修复可复现清单/bootstrap 契约与文档：未重跑 bootstrap、
  未向任何 venv 装依赖、未启停任何进程/容器（生产 venv 仅只读探针），
  生产实际升级与冷启动复验由 supervisor 合并后受控执行；
  `production_ready=false` 不变**。证据见
  `docs/evidence/m14-18-cosyvoice-whisper-triton/`。
- M14-17 CosyVoice bootstrap CUDA 闭包终局修复（真实生产 venv 只读取证；
  **合并收口（回填 2026-09-13）：已随 PR #92 合并 main（merged_at
  2026-09-12T19:12:05Z，merge commit `5fbeb22`，feature head `74d3988`；
  PR CI run `34713163316` 与合并后 main CI run `34713465954` 均 5/5 job
  SUCCESS）。合并 = 代码入库 + CI 绿；生产 venv 实际修复与冷启动复验为
  supervisor 合并后受控执行，非完成宣称**）：M14-16 的终局 `--no-deps` 回写只恢复三个
  主轮——生产 venv 实证（2026-09-13 `pip check`）torch/torchaudio/torchcodec
  均已 cu128，但 nvidia-cudnn-cu12 8.9.2.26（torch metadata 需
  `==9.19.0.56`）、nvidia-nccl-cu12 2.20.5（需 `==2.28.9`）、triton 2.3.1
  （需 `==3.6.0`），多数 CUDA runtime 仍是 12.1 系列（清单分支装 torch
  2.3.1 时连带降级的闭包），`import torch` 失败缺 `libcudnn.so.9`。根因：
  `--no-deps` 不恢复 torch metadata 声明的 Linux CUDA 依赖闭包。
  `bootstrap_cosyvoice_wsl.sh` 修法：① 终局改为**完整依赖解析**（同一
  cu128 index，无 `--no-deps`）——三件套精确 pin + torch `2.11.0+cu128`
  真实 METADATA（Linux 段，自生产 venv `torch-2.11.0+cu128.dist-info/
  METADATA` 导出）声明的闭包成员：`cuda-toolkit[cublas,cudart,cufft,
  cufile,cupti,curand,cusolver,cusparse,nvjitlink,nvrtc,nvtx]==12.8.1`、
  `cuda-bindings>=12.9.4,<13`、`nvidia-cudnn-cu12==9.19.0.56`、
  `nvidia-nccl-cu12==2.28.9`、`nvidia-cusparselt-cu12==0.7.1`、
  `nvidia-nvshmem-cu12==3.4.5`、`triton==3.6.0`——精确 pin 使 PyPI 清单
  分支无从再降级，成员 pin 不满足即强制解析（三件套已满足也能修复被降级
  的闭包，自愈存量破损态），全部满足即 no-op；② 闭包恢复后新增
  `pip check` **附加门禁**（fail-closed，文案指向「CUDA closure 未恢复」；
  注释/测试明确它只是附加门禁——实证两盲区：混合 ABI 报「No broken
  requirements」、extras 门控的 12.8 系列 nvidia runtime 错配不报，
  **不能替代真实 import/运行探针**）；③ 一致性探针（M14-16 契约保留、
  顺序不变）扩展 **18 项 CUDA closure 契约表**（`==` pin 精确相等 /
  cuda-toolkit extras 通配前缀段边界匹配 / cuda-bindings 范围），任一不符
  即 FAIL 点名。契约测试：改写 `test_bootstrap_torch_reconciliation_order_
  contract`（无 `--no-deps` + 闭包成员 pin + pip check 门禁顺序锁定）、
  新增 `test_bootstrap_cuda_closure_contract`（18 项逐字锁定 + 生效代码无
  `--no-deps` + cu128 index 恰两处/清单分支恒 PyPI）、
  `test_bootstrap_torchcodec_pinned_on_cu128_install_line` 改以完整初始
  安装形态锁定、`test_runtime_requirements_contract` 扩展排除闭包成员前缀。
  验证（TDD RED 先行后 GREEN）：聚焦 + 回归合并 **96 passed**（32+64，
  exit 0）+ ruff + `bash -n` + `git diff --check` 全过（canonical venv 解释
  器仅执行，零 canonical 检出改动）；探针已在生产 venv **只读实跑**验证
  fail-closed 精确点名（`nvidia-cudnn-cu12 8.9.2.26 != 9.19.0.56`，先于
  torch import 触发），通配/范围辅助函数另以隔离单测验证。**本切片只修复
  可复现 bootstrap 契约：未重跑 bootstrap、未装任何依赖、未启停任何进程/
  容器/监控任务，不构成生产运行恢复宣称——生产 venv 实际修复与冷启动复验
  由 supervisor 合并后受控执行；`production_ready=false` 不变**。证据见
  `docs/evidence/m14-17-cosyvoice-cuda-closure/`。
- M14-16 CosyVoice bootstrap 依赖解析降级回归（真实生产冷启动实证；
  **合并收口（回填 2026-09-13）：已随 PR #91 合并 main（merged_at
  2026-09-12T18:28:09Z，merge commit `d6d0635`，feature head `f65251f`；
  PR CI run `34711072494` 与合并后 main CI run `34711281622` 均 5/5 job
  SUCCESS）**）：最小运行时清单的 PyPI 依赖解析
  （`lightning==2.2.4` 官方 pin 链）把 torch 降级到 2.3.1 而留下预装
  torchaudio 2.11.0+cu128——cu128 轮 METADATA 不声明 torch 约束，**`pip
  check` 对该混合 ABI 报「No broken requirements found」，不能作为一致性
  依据**，导入才在 torchaudio `_extension` 崩（`OSError: ... undefined
  symbol: aoti_torch_abi_version`）。`bootstrap_cosyvoice_wsl.sh` 修法：
  ① 清单分支（最小/官方完整回退）后从同一 cu128 index 以 `--no-deps`
  显式回写已验证三件套（`torch==2.11.0+cu128` / `torchaudio==2.11.0+cu128`
  / `torchcodec==0.11.1+cu128`——pin 已满足即 no-op，不做 force-reinstall
  全量重写环境）；② 回写后、CosyVoice import 探针前新增运行期一致性探针
  （torch/torchaudio 基础版本一致 + 双 `+cu128` 同源 + torchcodec 可导入，
  fail-closed 点名失败——**pip check 在此混合 ABI 状态下不可信**，不得回退
  为依赖它做门禁）；契约测试新增顺序锁定（初始 cu128 同命令安装 → 清单
  分支 → 终局回写 → 一致性探针 → import/WAV 探针，见
  `test_bootstrap_torch_reconciliation_order_contract`），既有「torch 安装
  命令唯一」契约经 `--no-deps` 前缀区分保持指初始安装行。验证：聚焦
  `test_voice_local_scripts.py` **31 passed** + `test_voice_service_control.py`
  回归 **64 passed** + ruff + `bash -n` + `git diff --check` 全过（canonical
  venv 解释器仅执行，零 canonical 检出改动）。**本切片只修复可复现
  bootstrap 契约：未重跑 bootstrap、未改生产 venv/进程/模型缓存，不构成
  生产运行恢复宣称——受控部署验证由 supervisor 合并后执行；
  `production_ready=false` 不变**。证据见
  `docs/evidence/m14-16-cosyvoice-runtime-consistency/`。
- M14-13 CI R2：MinIO 社区版自 2025-10 起停止分发官方 Docker 镜像
  （source-only 分发），`minio/minio:latest` 拉取失败使 CI docker job 在项目
  构建之前即挂——改为本地自建官方 pin 源码镜像：新增 `infra/minio/Dockerfile`
  （源码 = codeload 官方不可变 commit URL
  `…/tar.gz/9e49d5e7a648f00e26f2246f4dc28e6b07f8c84a`（= tag
  `RELEASE.2025-10-15T17-29-55Z`）、builder
  `golang:1.24.8-alpine3.22@sha256:3d78beb1…cc0ae5`、runtime
  `alpine:3.22@sha256:14358309…5dce` 全 digest pin；`CGO_ENABLED=0` +
  kqueue/trimpath + 显式 release/commit ldflags；依赖完整性只靠源码树内官方
  go.sum（`-mod=readonly`、GOSUMDB 默认开，零 bypass）；`GOTOOLCHAIN=local`；
  全文件零 `apk add`（BusyBox wget/tar 取源）；非 root（minio 1000:1000）+
  可写 /data；runtime 只含 minio 二进制）；compose minio 切到该本地构建
  （服务名/端口/env/卷/restart 不变，镜像锚点
  `aios/minio:RELEASE.2025-10-15T17-29-55Z`），healthcheck 由 `mc ready local`
  换 BusyBox wget 探 `/minio/health/cluster`（`mc ready` 消费的同一就绪信号
  源）；api depends_on minio healthy 与六服务集合不变。21 项静态契约测试
  （`services/api/tests/test_minio_selfbuild.py`）+ 邻居 compose 契约套件零回归
  （265 passed / 6 skipped）。本回合零镜像构建/零上游工件下载/零容器操作/
  零生产触碰（镜像首次真实构建在下一次 CI），production_ready=false 不变；
  供应链 rationale/pins/limitations/长期替代见
  docs/evidence/m14-13-minio-selfbuild/README.md

### Security
- M14-10 生产 Web 安全镜像上产（M14-05 + M14-09 的生产落地，与代码/配置合并
  分开记录）：代码/配置面已先行合并——M14-05（next 16.3.4）随 **PR #76**
  （head `539dbe1`、merge `ebbb700`）、M14-09（独立 `AIOS_WEB_IMAGE_TAG` 锚点）
  随 **PR #81**（feature `321fb50`、merge `433d018`）；2026-09-11 生产 env 补
  `AIOS_WEB_IMAGE_TAG=m14-05-security`（`AIOS_IMAGE_TAG=m14-03-prod-rehearsal`
  不变，supervisor 先仓库外备份 gitignored 真实 env，仅此一次非密钥键变更），
  canonical compose `up -d --no-build --no-deps web` 单独替换 web 容器
  （m14-03-prod-rehearsal → m14-05-security，运行时自报 Next.js 16.3.4），
  api/数据面/语音引擎零触碰（api 容器 ID 与启动时间不变；FunASR/CosyVoice
  owner PID 不变、两次恢复均 untouched，未重启）；升级后 Web `/`、`/login` 与
  API/FunASR/CosyVoice `/health` 全 200、compose 6/6 healthy；恢复任务 dry-run
  与真实 `Start-ScheduledTask` 双绿（六键 pin 6/6、`up` 幂等 no-op、语音
  untouched、LastTaskResult=0）。PR #81 CI run `34582538887` 为外部 0-step
  形态失败（非代码回归，CI 未运行不隐藏）。回滚锚点：`AIOS_WEB_IMAGE_TAG`
  改回 `m14-03-prod-rehearsal` 重跑同命令。单机生产栈口径，
  production_ready=false；证据见 docs/evidence/m14-10-production-web-upgrade/
- M14-09 Web 镜像 tag 独立发布/回滚锚点：compose web 镜像改读独立
  `AIOS_WEB_IMAGE_TAG`（默认 local，不再跟随 `AIOS_IMAGE_TAG`——只设
  AIOS_IMAGE_TAG 不改变 Web tag，消除 Web-only 升级时同 tag 混用两代镜像/
  破坏 recovery pin 的隐患）；production_recovery pin 扩为六键（新增
  AIOS_WEB_IMAGE_TAG，web 容器镜像独立在线事实，仍键名-only 不回显值）；
  build_release_candidate 同 tag 显式双变量（发布包语义不变）；env 模板与
  文档同步。**不改变当前生产容器**；合并后真实 recovery env 须补
  AIOS_WEB_IMAGE_TAG 键（否则 enforce 按缺必需键可见拒绝）。
- M14-05 Web 生产依赖安全修复：next 15.5.24 → 16.3.4（连带 eslint-config-next
  16.3.4），消除 next 内嵌 postcss@8.4.31 的 1 high（≤8.5.22 系列 GHSA：XSS/
  sourceMappingURL 任意文件读取/路径穿越）+ next 自身 1 moderate；
  `npm audit --omit=dev --registry=https://registry.npmjs.org` 归零，
  无 overrides/忽略脚本/手工篡改 lock；eslint.config.mjs 迁移 flat config、
  react-hooks v7 新诊断降 warn（业务组件零改动）；本地验证清单新增依赖安全
  门禁命令，证据见 docs/evidence/m14-05-web-security/；
  2026-09-11 rebase 至 main@cae7aa0 后全门禁复验通过（audit 0 漏洞 /
  install 无锁漂移 / lint / typecheck / build 全 exit 0，next 16.3.4 +
  嵌套 postcss 8.5.23 复核，standalone 产物与 Dockerfile 吻合）

## [0.1.0] - 2026-09-02

### Added — Foundation (M0)
- Production monorepo: FastAPI + Next.js + PostgreSQL + Redis + MinIO + LiveKit compose stack
- PostgreSQL repository + Alembic migrations (upgrade / downgrade roundtrip in CI)
- CI gates (GitHub Actions): web typecheck/lint/build + api ruff/pytest (real PG service container + migration roundtrip)
- Secrets & privacy config surface (.env.example, MinIO healthcheck, compose stack healthy + data survives restart)

### Added — Content (M1)
- Source Registry: seed 6-tier sources, CRUD + verify, duplicate 409, migration roundtrip
- License state machine: migration matrix, admission + storage guards (UNKNOWN/PROHIBITED fail-closed)
- Upload dedup by SHA-256 content hash, content-addressed object storage, license snapshot on upload
- Parser adapter framework + security fixes (license snapshot, chunked upload, dedup re-bind)
- Layout normalize pipeline (LaTeX symbols, tables, slides, formula blocks)
- Chunk & Evidence with page-level traceability, re-parse idempotent replacement
- Parse task queue (DB table + asyncio worker, retry/reset-restart recovery)
- Parse quality report (pages/blocks/formulas/tables/OCR/anomalous pages)

### Added — Exam + Grading (M2)
- QuestionSpec/PaperSpec discriminated-union schema + paper JSON import (all-or-nothing)
- ExamSession FSM (6 legal edges, 19 illegal rejections, dual-repo wiring)
- Server-authoritative timing (spoofed client time fields dropped)
- Append-only answer events (sequential + idempotent + concurrent-safe)
- Autosave & reconnect recovery (next_sequence authority)
- Idempotent submit & timeout settle (unique constraint convergence)
- Objective grader v2 (33 golden cases, rule_version provenance)
- Numeric/math grader (tolerance, same-dimension conversion, sympy whitelist, review tri-state)
- Subjective rubric pipeline (keyword-v1 judge, dual-review, evidence gate)
- Exam report aggregation (per-question four-branch scoring, concept scores, remediation)

### Added — Student Model (M3)
- LearningEvent projection from append-only events (attempt/time/concept/difficulty)
- Concept DAG versioned snapshots (publish/validation/version backtracking)
- StudentConceptState BKT-like explainable state (recompute idempotent)
- Misconception candidate → confirmed lifecycle (distinct-question evidence)
- FSRS-like review scheduler (difficulty modulated, early/late review factors)
- Daily planner (review/mistake_retry/new_learning with explainable reasons)
- Selection strategy (retry/weak/advanced, difficulty & history aware)

### Added — Voice (M4)
- LiveKit server/token boundary (exp required, student grants fixed, expiry testable)
- ASR/TTS adapter protocol + VOICE_MODE local/hybrid/cloud routing
- VoiceSession FSM (8-state matrix, barge-in never commits half answers)
- Deterministic intent parser (slots/commands/ambiguity, zero LLM)
- Answer normalizer (server re-parses transcript, event_id idempotency)
- Barge-in & playback control (pause/resume self-loops, semantic refusal matrix)
- Disconnect recovery (server state authority, committed answers preserved)
- Voice report (projects M2-11 judgment, layered playback)
- Latency tracing (7 stages, client/server source, honest absence)

### Added — Search & Governance (M5)
- Search provider abstraction (local-corpus + cloud-web, unavailable honestly disclosed)
- Query planner (slot recognition + multi-source plan/execute separation)
- SSRF/robots/rate-limit gate (private ranges, dangerous protocols, 30/min default)
- Result dedup/rank (official > oer > platform > community, reasons visible)
- Course importer (admission gate + concept extraction + human review queue)
- Paper extractor (section rules, page/score provenance, review queue)
- Course generation workflow (8-stage deterministic pipeline)
- Variant question generator (solution-preserving whitelist transforms)

### Added — Eval & Safety (M6)
- Golden grading set (28 cases, byte-identical reports, transparent mismatch)
- Voice eval set (30 cases, six categories, parser gap fixes)
- Citation eval (sampled evidence validity >= 90% gate)
- Prompt injection suite (license/time/score/voice invariants)
- Security suite (SSRF metadata/DNS-rebind, sandbox escape, injection fail-closed, secrets scan, privilege)
- Backup/restore drill (three-piece backup, manifest-verified restore, independent drill DB)
- Load & reliability (p95 <= 500ms budget, N+1 fix, crash-safe submit retry)

### Added — Release (M7)
- Production compose profile (--profile local one-command stack)
- Onboarding guide + executable walkthrough (<10min path, doc-implementation consistency guard)
- Privacy disclosure (docs/PRIVACY.md + config-item bidirectional guard)
- License report (deps/web/models/content sources/derived objects with honest UNKNOWN)
- Release checklist (nine acceptance gates, live checks fail honestly without a running API)
- Versioning & rollback (VERSION single source, /version endpoint, CHANGELOG, db-rollback CLI, AIOS_IMAGE_TAG anchor)

### Security
- sympy 字符白名单防 eval 注入；SSRF 私网/元数据端点全拒；上传内容寻址无路径成分；
  语音 event_id 跨会话隔离；判分 fail-closed 不清洗注入尾巴；.providers 视图无密钥形态


