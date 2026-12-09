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
7. 上线之后才发现的两个问题——对象存储读缺键抛的不是 `KeyError`（§6.2、§6.3）、搜索结果行在取回阶段没有进度（§6.7）——
   都不是对着一次性实例能抓到的：前者要真 MinIO，后者要公网取回速度。§1–§5 的验证范围因此要连着 §6 一起读。

## 5. 没有验证到的（如实）

- **真实模型的改稿质量没有验证**。桩只证明了链路（App → 服务端 → 网关 → 解析 → 落库 → 展示）与失败路径；
   生产网关上的真实模型输出是否讨喜、是否偶尔缺章，需要上线后实际用一次。
   已确认生产 API 容器配置了服务端 LLM 网关（只看了变量名与是否有值，未读取值），所以不需要用户自己配密钥。
- Web 端没有做课程管理界面（服务端端点共用，Web 的课程页会显示改完后的内容，但入口只在 App）。
- 开发模式下 `/library` 内容区挂起的**根因没有定位**（生产构建正常；不影响部署物）。
- 宿主机全量 pytest 受临时端口耗尽影响，可信的全量结果以 Linux 容器那次为准。

## 6. 部署与发版

### 6.1 时间线（2026-12-09，+08:00）——中间有一次回归与回滚，如实记录

| 时刻 | 事件 |
|---|---|
| 00:41:14–16 | api 切到 `m30-production-v1`（main `bee19b3d`，#570）。切换前：镜像内 12 个改动文件与合并提交逐个一致；一次性容器冒烟 11/11——**但那次性容器用的是内存对象存储** |
| 00:43:26–30 | 生产目录重同步：2087 条全部记下大小（合计 46.6 GB），提交 `5a80345` → `e2b3f62`。此前生产上 2087 条**都没有大小、共享缓存 0 个对象、从没跑过预取** |
| 00:44:48–49 | web 切到 `m25-production-v1`（main `bee19b3d`） |
| 00:45:39 | 启动整批预取 → **500** |
| 00:45–46 | 只读探针：`read_cache_meta` 读不存在的键抛 `botocore.errorfactory.NoSuchKey`（`ClientError`），而代码里接的是 `KeyError` |
| 00:46:58–00:47:00 | **回滚** api 到 `m29-production-v1`；m30 在线约 5 分 42 秒 |
| 02:04:02–04 | api 切到 `m31-production-v1`（main `bde264dd`，#571 修复之后） |
| 02:04:31 | 整批预取启动（2087 本 / 46.6 GB） |
| 02:10:05–06 | web 切到 `m26-production-v1`（main `bde264dd`，#573 搜教材显示版本-出版社） |

m30 在线的那 5 分 42 秒里的影响：共享缓存当时是空的（全部 2087 本都没缓存），所以 **m30 上任何人点「导入」都会 500**；
整批预取也启动不了。那段时间有没有用户撞上，无法查证——旧容器的日志随重建删除了。

### 6.2 为什么上线前没抓到（如实）

- 接口级测试的应用没配 S3，`make_object_store` 回落**内存替身**；
- `test_objectstore_bucket.py` 里的替身 S3 客户端只有 `head_bucket` / `create_bucket`，没有 `get_object`；
- 所有一次性实例（模拟器、真机、Web 验收用的）同样是内存对象存储——「缓存存在 MinIO 里」只是读代码得出的结论，
  **从没有对着真 MinIO 跑过**；
- §1–§5 里写着「已验证」的那些，验的是功能逻辑，不是生产的后端组合。这是这次交付最大的缺口。

### 6.3 修复（#571）

- **存储**：`MinioObjectStore.get` 把 `NoSuchKey` / `404` 翻译成 `KeyError`（原始异常留在 `__cause__`）；
  `NoSuchBucket`、`AccessDenied`、`SlowDown` 等存储侧故障原样上抛，绝不冒充未命中。`ObjectStore` 协议写明契约——
  老的取回 / 解析接口（410 分支）也一直按这个契约写，这次一并修好。
- **可测**：`create_app(object_store_factory=…)`；`tests/_fake_s3.py`（错误面照真实 MinIO 的 boto3 替身）。
- **测试**：教材镜像 8 条接口级测试改成「内存 / MinIO 两种后端各跑一遍」，新增 3 条；存储层加 5 条。
  撤掉修复时 **14 条失败**（存储 3 + 镜像 11，复现线上的未处理异常）。
  PostgreSQL 选跑（`AIOS_PG_TEST_URL`，CI 的 pytest 本来就连真库）：教材镜像按「真实 PG + MinIO 后端」走完整条路；
  课程管理整套可在真库上跑，并加「接口允许的最长输入落得了库」。
- **CI**：`infra/smoke_docker.sh` 第 6 节——api 容器内对**真 MinIO** 读一个不存在的键，必须抛 `KeyError`（只读探针）。
  生产面文件的哈希 pin 按既有规矩显式更新。
- CI 第一轮「迁移检查」失败（如实）：新加的 PG 用例让两个用户各导入同一本书，留下同哈希的两行 `resources`；
  旧 schema 里 `resources.content_hash` 全局唯一，`downgrade base` 时建不回唯一索引（pytest 本身 7107 通过）。
  改成只有管理员导入；换进程后把任务行退回等待态、轮询让它从缓存恢复。本地按 CI 同样顺序复现：
  **6704 通过 / 53 跳过 / 0 失败**，随后 `upgrade → downgrade base → upgrade` 通过。

### 6.4 修复后的验证（一次性环境：真实 PostgreSQL + 真实 MinIO + 真实网络）

| | 结果 |
|---|---|
| PG 选跑（`test_pg_integration` + `test_course_manage_api` + 门控） | 50 通过（共享库上跑两遍都过） |
| 全量 pytest（Linux 容器，不带 PG） | 6678 通过 / 79 跳过 / 2 xfailed / 0 失败 |
| 预取 5 本 | 25.5 秒，64.3 MB；重跑同一批瞬间跳过；预取 12 本 48.9 秒 |
| 首次导入 | 2.5 / 3.9 / 6.6 / 7.7 / 18.0 秒就绪（最后一本是两片 48.8 MB） |
| 第二个人导入同一本 | 0.1 秒 |
| 取回 | 字节 = 目录大小、sha256 一致、HEAD 200、Range 206、ETag 一致 |
| 换进程 | 缓存与预取记录都在（0.1 秒命中；预取 15 本只下缺的 3 本，8.2 秒） |
| 课程管理（桩 LLM，真实 PG） | 五个动作 + 模拟考 4 题 |
| **m31 镜像 + 生产入口 + 真实 MinIO / PG** | 那条在生产上失败的只读探针通过（缺键 → None）；目录同步 2087 条、预取 20 本 0 失败、导入字节与 sha256 一致；0 traceback |

### 6.5 上线后的生产核对

- 本机与公网 `/health` 200、`/api/v1/version` = `bde264d`；公网样式表 200 且含纸色令牌（`/aios/_next/...`）。
- 生产只读探针（m31，容器内）：`read_cache_meta(不存在的键)` → None、`exists(不存在的键)` → False。
- 生产端到端（公网入口，一次性验证账号 `verify_mirror_1209`）：
  - 没缓存的书（语文七年级下册）：导入请求 **7.0 秒**返回 ready；取回 6,850,073 字节，sha256 `a8f132a4…` 与服务端一致；
  - 已被预取进库的书（书法练习指导 三年级上册）：导入 **0.2 秒**；取回 5,712,583 字节，sha256 一致；
  - Web（m26，真实浏览器，登录后）：书架里是这两本，点「下载到本机」拿到 `义务教育教科书·语文七年级下册.pdf`，
    6,850,073 字节、sha256 与服务端一致；搜「数学」每条结果在书名下显示版本行（人教版-人民教育出版社…）。
- 经公网入口取回的速度约 0.35–0.5 MB/s（6.9 MB 用了 14.6 秒）——瓶颈在家机到 VPS 的隧道，不在入库；
  大书（50 MB）在手机上要一两分钟，App 有进度。
- **真机对生产**（Huawei MGA-AL00，QA 包，02:40–03:06）。手机 02:13 从 USB 断开过一次，
  真机对生产的这一项是用户重新接上之后才做完的：
  - 服务器地址切到 `https://ndtool.cn/aios/`、登录验证账号后，书架里直接是之前从公网 API / Web 导入的那两本书；
  - 「存到本机」有真实的字节进度（23% → 27% → 46% → 60% → 73% → 87%），5.4 MB 十来秒；
    「打开教材」→ 手机上的 WPS 打开《书法练习指导 三年级上册》，封面和内页正常；
  - 搜索（`pdf`，目录命中 30 条，每条带版本行）→「导入」人文地理上册（20.2 MB）：67 秒后「已存到本机」。
    **这一趟抓到一个界面问题，见 §6.7。**

### 6.6 搜教材显示版本-出版社（#573）

验证时发现：搜「生物学八年级上册」出来 7 行书名**完全一样**的结果（人教版、冀少版、北京版、北师大版、济南版、苏教版、苏科版），
学段 / 学科 / 年级也全都一样——App 和 Web 都不显示版本，顾客没法挑出自己学校用的那本。
来源路径的第三段就是「版本-出版社」，两端各加一个纯函数 `catalogEdition()`，在书名下面单独一行加重显示；
第三段不含「版」的不猜（中考真题集那几条的第三段不是出版社）。纯客户端改动。

- Web：typecheck 通过；lint 0 错误 / 13 警告（数量不变）；vitest 434 通过（+2）。
  真实浏览器（生产构建 + 一次性实例，登录后搜 `pdf`）：「统编版-人民教育出版社」「西南师大版」「青岛版」「湘科版」…
- App：单测 57 个测试类 / 578 例 / 0 失败（+1）；lint 0 错误 / 34 警告（数量不变）。
  **真机**（Huawei MGA-AL00，QA 包，对着一次性实例）：两本同名的「数学六年级上册」分别标着「西南师大版」「青岛版」，
  语文那本标着「统编版-人民教育出版社」；0 崩溃。截图留在本机：`phone-e01-catalog-editions.png`、`web-50-catalog-editions.png`。

**手机宽度下读不到版本——生产上复查时才发现（#578 修掉）。** 发 0.6.2 之后按现行 Web 指南
（`single-line-overflow`：被截断的文字要给用户一条读到全文的路）复查这一块，用真实浏览器在 **390 px 宽度**打开
生产的学习库、搜「生物学八年级」：每一行的书名 / 版本 / 学段都被挤成「义务教…」「人教版-人…」「初中 · 生…」——
文字区只剩 64 px，同一行右边的「许可未逐册核验」标签、「导入」按钮、「来源」链接不换行。
顾客在手机浏览器里**读不到版本名**，同名教材还是分不出来。上面那次验证只在 1440 px 宽度下做过，没看到。

- 修法：结果行可换行，右边那组放不下时整组换到下一行，书名 / 版本 / 学段占满整行；版本那一行不再截断。
  先在真实的生产页面上用注入样式预验（390 px：文字区 64 → 296 px，三行都不再截断；1440 px：布局不变），再改代码。
- typecheck 通过；lint 0 错误 / 13 警告（数量不变）；vitest 434 通过。
- web 切到 `m27-production-v1`（04:51:41，只重建 web；api 没动，整批预取没被打断）后，对生产构建在两个宽度下复验：
  390 px 文字区 296 px、三行都不截断、操作区在下一行；1440 px 文字区 691 px、布局不变。
  截图留在本机：`web-60-mobile-edition-truncation.png`（修前）、`web-64-m27-mobile-390-scrolled.png`（修后）、
  `web-65-m27-desktop-1440.png`。
- drift-watch 锚点同步：旧锚点 pass=26 fail=2（web tag/digest），新锚点 pass=28 fail=0。

### 6.7 真机对生产抓到的第二个问题：结果行在「存到本机」阶段没有进度（#575）

真机上点「导入」人文地理上册之后：前 10 秒那一行显示「服务器入库中 0.0 / 20.2 MB」，接着**约 55 秒只显示一句
「服务器入库中」**，没有任何进度，最后一行才变成「已在我的教材」。

原因：服务端在导入请求里（最多 20 秒）就把书入库了，剩下的时间是手机从公网取回这 20 MB（约 0.4 MB/s）。
取回的进度只显示在「我的教材」那张卡片上——它排在 30 条搜索结果后面，在屏幕外；用户点的那一行读到的是书架上
一次刷新时的旧状态（「入库中」），进度行又已经在请求返回时收掉了。对一次性实例测的时候是本机取回、瞬间完成，
所以 §3 里没有暴露：**这是只有对着生产才会出现的问题**。

修复（纯客户端）：

- ViewModel 拿到任务的最新状态就并进书架（发起导入的请求返回后、每次轮询后、从书架取回前），不等动作结束时那次刷新；
- 搜索结果行：已入库、正在取回 → 「正在存到本机 x%」+ 进度条；已在本机 → 「已存到本机」；
  在别的设备上导入过、这台手机上还没有 → 这一行就能「存到本机」，不用翻到书架。
- 单测 +5；撤掉 ViewModel 的修复，其中 2 条失败。Android 全量 57 个测试类 / 583 例 / 0 失败；lint 0 错误 / 34 警告。

真机复验（QA 包**覆盖安装**——同一个包名原地升级，不多装一个应用；对生产）：

| | 那一行上看到的 |
|---|---|
| 导入 21.5 MB（人文地理下册） | 导入中… → 服务器入库中 0.0 → 7.7 / 21.5 MB → 正在存到本机 10% → 46% → 73% → 95% → 已存到本机（全程约 60 秒）|
| 别的设备（公网 API）导入过的 10.4 MB（体育与健康七年级全一册） | 已在我的教材 · 存到本机 → 正在存到本机 7% → 29% → 58% → 85% → 99% → 已存到本机（约 33 秒）|
| logcat | 0 FATAL / 0 ANR |

### 6.8 App 0.6.2（versionCode 25）

0.6.1（versionCode 24）已经打出了签名包，但**没有发布到国内通道**：真机对生产验证时发现了 §6.7 的问题，
而修掉它要改 App。为免同一个晚上两次切换现网「最新版本」、两次打断整批预取，改为发 0.6.2。
0.6.1 只留在 GitHub 上（pre-release，从未被现网指向）。

- 发布 PR #576（六项检查全绿）→ main `c49f0230`；附注标签 `v0.6.2`；签名工作流 run 48141670103 一次成功
  （GitHub Release 474230027，pre-release）。
- `ai-learning-os-0.6.2-release-signed.apk`：10,194,149 字节，sha256 `1b9fb0b7…c6ae`（本机重算 = manifest = GitHub 资产 digest）；
  v2+v3 签名，证书与 0.5.4–0.6.1 逐字相同；`com.ailearningos.app` / versionCode 25 / versionName 0.6.2；
  修复确实在包里（dex 里有 `resultStatusText`，0.6.1 里没有）。
- 03:32:25 发布到国内通道（`publish_to_ndtool`，两端 sha256 一致）；公网 `download-manifest.json` = 0.6.2 / 25。
- Android 全量 57 个测试类 / 583 例 / 0 失败；lint 0 错误 / 34 警告。
- 真机门禁与现网「最新版本」切换见下表 latest-app 一行；完整记录在
  `docs/evidence/android-v0.6.2-release-2026-12/README.md`。

### 6.9 现在的生产状态

| | |
|---|---|
| api | `aios/api:m31-production-v1`（`sha256:d0a94c61d45b5728f32298d0f1f1a351c5cbe70d066606257144e01b089e27dc`，main `bde264dd`） |
| web | `aios/web:m27-production-v1`（`sha256:7bb674b1d4c80cdc6e1895cd5b150b96bb98fa34f288d5de73286b3148b0d846`，main `509bbca7`，04:51:41 上线；此前是 m26，见 §6.6） |
| 目录 | 2087 本，全部带大小（合计 46.6 GB），提交 `e2b3f62` |
| 整批预取 | **已完成**：02:04:31–08:18 跑完 2087 本，失败 1 本（开头时的瞬时网络）；08:19 重跑 30 秒补齐——2087 本全部在缓存里，46.6 GB，失败 0。之后重启 api 不会再打断它 |
| drift-watch | 锚点同步到 m31 / m26（#574）：旧锚点 pass=24 fail=4，新锚点 pass=28 fail=0；再同步到 m31 / m27（web）：旧锚点 pass=26 fail=2，新锚点 pass=28 fail=0 |
| 下载通道 | `https://ndtool.cn/android/ai-learning-os-0.6.2-release-signed.apk` 匿名 200；公网 `download-manifest.json` = 0.6.2 / 25（03:32） |
| latest-app | **仍是 0.6.0 / 23**。0.6.2 已上下载通道（03:32），但真机门禁因为手机从 USB 掉线没有执行，现网指向没有切；接回手机后先门禁、通过再切（见 `docs/evidence/android-v0.6.2-release-2026-12/README.md` §3） |

### 6.10 这次留下的后续事项

- **缓存键带的是上游提交号**（`catalog-cache/{条目}/{commit}.pdf`）：上游仓库一旦有新提交，已缓存的 46.6 GB 全部对不上，
  要整批重下，旧对象也没有清理。按分片的 git blob 哈希做键可以在上游改版时复用——值得单独做一次。
- **手机从公网取回只有约 0.4–0.5 MB/s**：api 在家里的机器上，字节要经 VPS ↔ 家机的隧道。服务器把书入库解决了
  「来源站点下载不了」，但大书（50 MB）在手机上仍要两分钟。把入库后的教材文件缓存在 VPS 上（或对象存储放到云上）
  可以快一个数量级——§6.7 的进度显示是让这段等待看得见，不是让它变短。
- 生产验证账号 `verify_mirror_1209` 留在生产库里（5 条导入任务、5 行 resources，全是 ready 状态），是一次性验证数据。
- 整批预取的 46.6 GB 落在 Docker 卷 `aios-m14-03-production-rehearsal_minio-data` 里（Docker 本地卷合计 48 GB）；跑完后宿主 C: 盘剩 160 GB。上游一旦有新提交，这批缓存会全部对不上（见上一条），旧对象也没有清理。
