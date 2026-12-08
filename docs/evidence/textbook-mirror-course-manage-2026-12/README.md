# 教材由服务端入库 + 定制课程随时可改（2026-12-08 ～ 12-09）

用户三条反馈，逐条落地并验证：

1. 「很多菜单被隐藏了——要的是放进子菜单，不是藏起来」「我定制的课程也隐藏了」→ 入口收回子菜单
   （提交 `97aaac8a`：学习页「我的课程｜全部试卷」、工作台功能菜单、语音陪练选卷）。
2. 「K12 开源课程应该帮我下载进数据库，顾客搜索后从数据库缓存到手机；每次都先从网站下载，下载不了；
   我在手机端下载也下载不了，这些你都没有验证过吗？」→ **教材入库镜像**。
3. 「定制的课程要随时可以升级、优化、更改、更新」→ **课程管理**。

## 1. 根因

**手机下载不了**：点「导入」时，服务端在同一个请求里现去来源站点下载整本书（大书超时或失败）；
之后每次取回都要再依赖来源站点。来源站点不稳定时，用户端表现为「导入不了 / 下载不了」。

**课程生成后不能改**：课程在 materialize 那一刻固化成草稿 plan + 一份练习卷，没有任何修改入口，
想调整只能重新生成一门（阅读进度、历史都要重来）。

## 2. 改动

### 服务端：教材入库镜像

- 共享缓存 `catalog-cache/{resource_id}/{commit}.pdf`（同一本书所有用户共享一份）；
  `TextbookMirror` 后台任务逐片下载，`POST /library/imports` 在请求里最多等 20 秒（`IMPORT_WAIT_SECONDS`），
  没下完就带着进度返回，之后轮询。
- **字节级进度**：`PartFetcher` 流式下载（1 MiB 一块），逐块上报已下载字节与已知总量；
  中途失败回退到该片开头重下（不留半截文件）。`ImportJobOut.bytes_fetched/bytes_total`、目录条目带 `size_bytes`。
- 取回端点 `GET /library/imports/{job_id}/file`：Range / HEAD / ETag / 206 / 416；HEAD 单独登记
  （`head_import_file`）——合成一条多方法路由会让 OpenAPI 出现重复操作 ID。
- 目录同步把每本书的大小写进库，并在同一提交上回填旧行。
- 代码：`services/api/app/domain/textbook_mirror.py`、`services/api/app/parsing/textbook_mirror.py`、
  `services/api/app/api/routes/library.py`、`services/api/app/api/routes/catalog.py`、
  `services/api/app/domain/catalog.py`、`services/api/app/repositories/ingest_jobs.py`；
  测试 `services/api/tests/test_textbook_mirror.py`（44 例）、
  `services/api/tests/test_catalog_api.py::test_sync_records_sizes_and_backfills_older_rows`。

**访问边界（有意保留）**：镜像只由用户的导入动作（或管理员预取）触发——书的内容仍然只在用户做出
权利声明并导入之后才提供下载，目录本身只是元数据。

### App：下载到本机、离线打开

- 「下载到本机」从我们自己的服务器取（带进度的流式下载、sha256 校验、落在本应用私有目录），之后离线打开
  （`FileProvider` + 系统阅读器）。
- 导入请求还没返回时，书架上那一行就已经显示「服务器入库中 12.3 / 47.2 MB（1/2 片）」和进度条
  （`watchShelf`：请求发出 1.5 秒后开始每秒轮询）。
- 代码：`apps/android/app/src/main/java/com/ailearningos/app/data/TextbookDownloader.kt`、
  `apps/android/app/src/main/java/com/ailearningos/app/data/local/TextbookFileStore.kt`、
  `apps/android/app/src/main/java/com/ailearningos/app/data/local/TextbookFileProvider.kt`、
  `apps/android/app/src/main/java/com/ailearningos/app/ui/learning/TextbookPdfOpener.kt`、
  `apps/android/app/src/main/java/com/ailearningos/app/ui/learning/TextbookViewModel.kt`；
  测试 `apps/android/app/src/test/java/com/ailearningos/app/ui/learning/TextbookViewModelTest.kt`、
  `apps/android/app/src/test/java/com/ailearningos/app/data/TextbookDownloaderTest.kt`。
- 另装一个 QA 包做验证：Gradle 属性 `-PaiosDebugIdSuffix=.qa`（`com.ailearningos.app.qa`），
  与手机上的正式包、开发包并排安装，互不影响。

### Web：就地进度

- 点「导入」后，**目录里那一行**就地显示「服务器入库中 x / y MB（a/b 片）」和进度条（用户点的就是这一行）；
  回执跟着那本书在书架上的最新状态走：入库中 → 已入库 / 失败原因。
- 开发模式不再注册 Service Worker（`sw-register.tsx`）——旧 SW 缓存过期的开发包，改了代码页面却不变。
- 代码：`apps/web/src/components/library/textbook-workspace.tsx`、`apps/web/src/components/library/catalog-section.tsx`、
  `apps/web/src/components/library/bookshelf.tsx`、`apps/web/src/lib/textbook-import.ts`；
  测试 `apps/web/src/lib/textbook-import.test.ts`、`apps/web/src/lib/sw-contract.test.ts`。

### 服务端 + App：定制课程随时可改

- `POST /api/v1/papers/{paper_id}/manage`，一个端点五个动作：

  | 劥作 | 做什么 | 需要 LLM |
  |---|---|---|
  | `rename` | 改课程名（学习目标） | 否 |
  | `edit` | 手改一章的标题 / 学习目标 / 练习 | 否 |
  | `deepen` | 整门课加深一级：逐章改学习目标、练习、评分要点，难度各上调一级 | 是 |
  | `extend` | 在末尾续写 1–4 章（每章带练习与评分要点） | 是 |
  | `optimize` | 按学习者写的要求逐章优化 | 是 |

- 整单生效：改稿必须覆盖每一章（缺一章整单作废）；LLM 不可用 / 输出不可解析 / 上游故障 → 503 + 原因，
  **课程原样不动**。有考试还没交卷 → 409。仅课程主人可改；改动写审计链。
- 逐章练习题原地更新（题号不变，错题本与历史报告还认得）；续写的新章补新题；首页卡片的标题、难度档、时长跟着变；
  改过的课程讲稿缓存作废（`LectureCache.drop`）。
- **输出预算按章数给**：网关默认只给 1024 token（生产走 Ollama 原生接口即 `num_predict`），
  8 章的改稿会被截断成半截 JSON——改为 `max(1024, 400 + 450 × 章数)`，上限 8192。
- 解析容忍模型常见的小走样（围栏、顶层数组、字段别名、目标写成数组、字符串章号、多写了章），
  但缺章仍然整单作废。
- 代码：`services/api/app/api/routes/course_manage.py`、`services/api/app/domain/course_management.py`、
  `services/api/app/domain/llm_course_editor.py`、`services/api/app/domain/lecture_generator.py`、
  `services/api/app/api/routes/course_workflow.py`；
  测试 `services/api/tests/test_course_manage_api.py`（22 例）、`services/api/tests/test_course_management.py`（23 例）。
- App：课程页右上角「管理课程」→ 五个动作；选中后章节卡片的位置换成编辑栏（页内实现，不是弹窗——
  键盘弹出时输入框和按钮都还在可见位置；返回键 = 不改了）。改不了的原因就地写出来。
  课程改了之后正在讲的旧讲稿停播，并提示重新点「AI 讲师讲这门课」。
  代码：`apps/android/app/src/main/java/com/ailearningos/app/ui/study/CourseEditor.kt`、
  `apps/android/app/src/main/java/com/ailearningos/app/ui/study/CourseScreen.kt`、
  `apps/android/app/src/main/java/com/ailearningos/app/ui/study/CourseViewModel.kt`；
  测试 `apps/android/app/src/test/java/com/ailearningos/app/ui/study/CourseEditorTest.kt`、
  `apps/android/app/src/test/java/com/ailearningos/app/ui/study/CourseViewModelTest.kt`。

## 3. 验证

全部对着一次性实例（临时 SQLite 库、合成账号 `mirror_e2e` / `phone_textbook_qa`），
没有往生产库写任何测试数据。

### 自动化

| | 结果 |
|---|---|
| API 全量（Linux 容器） | 6656 通过 / 78 跳过 / 2 xfailed / 0 失败（排除 8 个需要 git、bash、compose env 的文件） |
| API 那 8 个文件（宿主机） | 352 通过 / 5 跳过；失败 4 = `test_web_gate.py` 3 例（本机代理把 `example.edu` 解析成假 IP → 403，环境问题）+ 1 例偶发（见下） |
| `ruff check services/api` | 干净 |
| Android 单测 | 57 个测试类 / 577 例 / 0 失败（改动前 56 / 564） |
| Android lint | 0 错误 / 34 警告（数量与改动前相同） |
| Web | typecheck 通过；lint 0 错误 / 13 警告；vitest 432 通过（改动前 431） |

偶发说明：宿主机上反复跑全量会耗尽临时端口（`WinError 10055`），表现成随机某个建立套接字的测试失败；
`test_textbook_mirror.py` 连跑 6 次：5 次 44 全过、1 次死在 `WinError 10055`；`test_release_check_isolated.py`
单独重跑 32 全过。容器里（Linux）无此问题。

### 教材：真机（Huawei MGA-AL00，Android 10）

QA 包 + `adb reverse` 指向一次性实例。

- 已缓存的书：导入约 3 秒，「「义务教育教科书·语文七年级下册.pdf」已存到本机（6.5 MB），可离线打开」。
- 真实网络下载的大书：行内进度「服务器入库中 0.0 → 3.0 → 7.0 → … → 47.0 / 52.5 MB（0/2 片 → 1/2 片）」。
- 手机上的文件与服务端 sha256 逐一相同：
  语文七年级下册 6,850,073 B（`a8f132a4…`）、体育与健康八年级全一册 51,600,870 B（`23912e59…`）、
  信息技术选择性必修2 网络基础 52,986,775 B（`70df6226…`）、生物学七年级上册 55,030,147 B（`5cae0f7e…`）。
- 「打开教材」→ 系统选择器 → WPS 显示的就是这本教材。
- 0 FATAL、0 权限拒绝。
- Web（真实浏览器）：下载 49,449,750 B 与 2,044,172 B 两份，sha256 与服务端一致，PDF 分别 63 / 26 页。
- 真实网络的服务端字节进度：请求在第 20 秒返回时 33.0 / 49.2 MB → 41 → 46 → 第 27 秒就绪；
  下载得到的文件大小 = 上报的总量。目录重同步在一份真实库上回填了 11 条旧行的大小。

### 教材：Web 就地进度（生产构建，真实浏览器）

开发服务器上 `/library` 的内容区一直挂起、无报错（清掉 `.next` 重启也一样）；**生产构建下页面完整渲染**，
所以就地进度是对着生产构建验证的（`next build --webpack` + `next start`，验收代理指向一次性实例）。

- 数学（A版）选择性必修 第一册（38.2 MB）：点「导入」→ **t+3.0 秒这一行就显示「服务器入库中 0.0 / 38.2 MB（0/1 片）」**
  （导入请求本身要到 t+20.8 秒才返回）→ 1 → 7 → 15 → 25 → 35 → 37.0 MB → t+22.3 秒「已在我的教材」，
  书架「38.2 MB · 已入库 · 待解析」。
- 美术选择性必修5 工艺（38.2 MB）：t+3.0 秒行内进度开始；回执在 t+21.2 秒是「正在服务器入库」，
  t+25.8 秒那一行变成「已在我的教材」时回执同步变成「已入库——在下方「我的教材」里「下载到本机」」。

### 课程管理：真机（同一台手机，QA 包）

LLM 这一段用的是**本地桩**（`127.0.0.1:8099`，与生产同一条网关路径：Ollama 原生 `/api/chat`、`think:false`），
按提示词里认得出的课程内容生成改稿，并能按暗号制造「少一章 / 不是 JSON / 上游 500 / 少续写 / 多写一章」。

| 操作 | 真机上看到的 |
|---|---|
| 改课程名 | 页头与回执变成新名字；首页卡片同步；多次改名后仍归在「我的课程」里 |
| 手改第 1 章 | 「第 1 章已更新」，其它字段原样保留 |
| 加深（未配置 LLM 的实例） | 「课程没有改动：未配置 LLM（个人密钥或服务端网关）——加深、续章、优化需要 AI 改稿」 |
| 加深（接上桩） | 「已加深全部 4 章（难度各上调一级）」；难度 1/5 → 2/5，目标与练习换成进阶版；网关收到的 `num_predict` = 2200（4 章预算） |
| 续写 3 章 | 「已续写 3 章，现在共 7 章」；翻到第 7 章是新章节；读到第 1 章的位置没被打断 |
| 按要求优化 | 「已按你的要求优化全部 7 章」，目标里带着写的要求 |
| 改稿缺一章 | 「课程没有改动：LLM 改稿与课程章节对不上（缺第 2 章）——可以重试」 |
| 回的不是 JSON | 「课程没有改动：LLM 输出不是可解析的改稿 JSON——可以重试」 |
| 上游 HTTP 500 | 「课程没有改动：LLM 调用失败：LLM 端点 HTTP 500（native）」 |
| 续写只给 1 章（要 2 章） | 「课程没有改动：LLM 只续写了 1 章（要求 2 章）——可以重试」 |
| 多写一章 | 成功，仍是 7 章（多出来的丢掉） |
| 考试进行中改名 | 「这门课有一场考试还没交卷——先交卷（或等它结束）再改课程」；交卷后同名修改成功 |
| 模拟考 | 题目 4 → 7 道、时长 35 分钟，第 1 题是优化后的新练习 |
| 讲课时改名 | 旧讲稿停播，回执补一句「之前的讲稿已停播——点「AI 讲师讲这门课」听新版。」 |

服务端日志：17 次修改请求 = 10 成功 + 1 个 409 + 6 个 503（全部是上面故意制造的），无异常堆栈；
QA 包 0 FATAL。

截图留在本机（不入库）：`C:\Users\hongfu\AppData\Local\Temp\aios-audit-20261202\course-manage\phone-c01…c24*.png`、
`web-30…34*.png`，教材镜像的在 `…\textbook-mirror\` 与 `…\android-v055\shots-phone\`。

## 4. 验证过程中抓到并修掉的问题

1. **事务里构造审计把写入全回滚了**：`build_audit_payload` 会另开会话查用户名；放在事务中途，在单连接的
   内存 SQLite 上那个会话关闭时的 ROLLBACK 把本事务的写入一起回滚——端点返回 200 但什么都没存下。
   改成与审核流相同的顺序：先构造审计，再开事务。测试 `test_rename_updates_the_course_everywhere` 抓到。
2. **LLM 输出预算只有 1024 token**：长课程的改稿会被截断（见上）。读网关代码时发现，桩测试暴露不出来。
3. **「按要求优化」的输入框被预填成课程名**：真机上发现；把「打开时放什么、什么时候能提交」抽成纯函数
   （`initialEditorInput` / `editorRequest`）并补测试，重新打包复验。
4. **OpenAPI 重复操作 ID**（`download_import_file`）：多方法路由改成 GET + HEAD 分别登记。
5. **Web 回执停在「正在入库」**：改成跟着书架上的最新状态走。
6. 真机操作时手机被同时使用、页面跳走：给自动化加了「每一步先确认屏幕上是预期页面、只往输入框里打字」的保险。

## 5. 没有验证到的（如实）

- **真实模型的改稿质量没有验证**。桩只证明了链路（App → 服务端 → 网关 → 解析 → 落库 → 展示）与失败路径；
   生产网关上的真实模型输出是否讨喜、是否偶尔缺章，需要上线后实际用一次。
   已确认生产 API 容器配置了服务端 LLM 网关（只看了变量名与是否有值，未读取值），所以不需要用户自己配密钥。
- Web 端没有做课程管理界面（服务端端点共用，Web 的课程页会显示改完后的内容，但入口只在 App）。
- 开发模式下 `/library` 内容区挂起的**根因没有定位**（生产构建正常；不影响部署物）。
- 宿主机全量 pytest 受临时端口耗尽影响，可信的全量结果以 Linux 容器那次为准。

## 6. 部署与发版

（随部署进度补记。）
