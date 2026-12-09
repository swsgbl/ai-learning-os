# drift-watch 锚点刷新 —— 检测器自公网上线起连续 66 天常红（2026-12-02）

## 1. 现象

`tools/ops/production_drift_watch.py`（M14-127）由计划任务 `AIOS-Production-Drift-Watch`
每 15 分钟只读运行一次。本机报告目录 `.verify/artifacts/m14-127-production-drift-watch/`
的盘点（2026-12-02 23:20 CST）：

| 项 | 值 |
|---|---|
| 报告总数 | 6,236 |
| `drift=false` | 200 |
| `drift=true` | **6,036** |
| 最后一次 `drift=false` | `drift-watch-20260927-063002.json`（2026-09-27 14:30 CST） |
| 第一份 `drift=true` | `drift-watch-20260927-064502.json`（2026-09-27 14:45 CST） |

第一份 `drift=true` 出现的时刻，正是公网边缘上线（M14-160，`docs/PUBLIC_EDGE_DEPLOYMENT.md`
§3F）重建并切换 API/Web 镜像的窗口。此后 **66 天、6,036 份报告没有一次是绿的**，失败理由恒为
`image-tag-mismatch` / `image-digest-mismatch`（api、web 各两条），七服务健康检查全过。

## 2. 根因

锚点是烘烤在工具里的常量 `EXPECTED_ANCHORS`，指向 M14-124 批次
（`aios/api:m14-124-production` / `aios/web:m14-124-production`）。M14-160 为公网拓扑重建了
两个镜像（构建期注入 `NEXT_PUBLIC_*`，digest 必然变化），但没有任何流程要求在切换镜像时
同步锚点。于是：

- 检测器把「有意切换」当成漂移，从此常红；
- 常红意味着**它不能再区分有意切换与真实漂移**——镜像被悄悄替换也不会有人察觉；
- 告警分发（M14-135…141）在本机从未启用（无 `m14-135-…` 工件目录、无分发台账），
  所以这 6,036 次红也没有任何通知路径，只是静静落盘。

## 3. 本次刷新

锚点取自**此刻生产实际在跑的容器**（`docker inspect` 的 `.Image`，与 execute 报告里的
`running_digest` 同源）：

| 服务 | tag | image ID | 构建时间（CST） | 来源 |
|---|---|---|---|---|
| api | `aios/api:m21-production-v1` | `sha256:e7aae51537b1b3962f3ce82372dcca226e1ebc9b4085bc03c98866b7796ddb12` | 2026-12-02 18:35:12 | 合并 #519（ad2afe88，语音流式）后立即构建；镜像未带 git sha 标签，关联依据是构建时间 |
| web | `aios/web:m22-production-v1` | `sha256:7c1e9f4d984255ded16475baa36648569eceb4febb48efbb8906e541bfc8a26b` | 2026-12-02 23:15:25 | main `471a1a71`（合并 #523，减少动效）构建，公网验证见下 |

同一分钟内、同一生产状态下新旧工具对照（均只读）：

| 工具 | 报告 | 结果 | 退出码 |
|---|---|---|---|
| 旧锚点（主检出） | `drift-watch-20261202-152615` | drift=**true**，pass=24 fail=4（4 条 image-* mismatch） | 2 |
| 新锚点（本分支） | `drift-watch-20261202-152608` | drift=**false**，pass=28 fail=0 | 0 |

web 镜像 `m22-production-v1` 的公网验证：`https://ndtool.cn/aios` 200；公网 CSS 的 SHA-256
（`9807f577…a032`）与镜像内 CSS 一致；真实浏览器（Chrome 158，`Emulation.setEmulatedMedia`
两种媒体条件）落地页 + 登录页 30 项检查通过，登录 POST 在浏览器内拦截并本地应答、未触达
生产 API。

## 4. 防再犯

- **流程**：`docs/PUBLIC_EDGE_DEPLOYMENT.md` §8 新增「镜像切换后同步 drift-watch 锚点」
  三步（切换后立即跑一次 → 同一次变更里改 `EXPECTED_ANCHORS` + `ANCHOR_RELEASE_LABEL` →
  合并后再跑一次确认 `drift=false`）。
- **契约测试**（`services/api/tests/test_production_drift_watch.py`，+4）：
  `ANCHOR_RELEASE_LABEL` 必须点名两个锚点 tag；报告的锚点段落带批次标签；ops README 的锚点
  段落与常量逐字符一致；运维手册必须含同步步骤与确认短语，且 ops README 指向同一节。
- 报告里的锚点段落现在写明批次（`已批准的生产发布镜像，常量烘烤；<ANCHOR_RELEASE_LABEL>`），
  一眼能看出「绿」是对哪一批镜像而言。

## 5. 仍未解决（建议另立项）

- 锚点仍是**手工同步的常量**：靠流程 + 契约测试约束，没有机制保证「切了镜像就一定改锚点」。
  更强的做法是把锚点做成随部署一起提交的 pin 文件（由工具读取，经评审入库），或让部署脚本
  在切换后自动比对并阻断收尾。
- **告警从未接通**：`drift=true` 目前只落盘，没有任何通知路径。
- **镜像不带来源标签**：api 镜像里 `VERSION` 恒为 `0.1.0`，没有 git sha；锚点与源码提交之间
  只能靠构建时间对齐。建议构建时写入 `GIT_SHA` / 版本号，锚点证据才能直接指向提交。
  **2026-12-04 已处理（仅 api）**：Dockerfile 加了构建参数 `GIT_SHA`，`/api/v1/version` 与镜像标签
  `org.opencontainers.image.revision` 都直接报出提交；web 镜像与锚点校验尚未跟进。

## 6. 第二次同步（2026-12-03）：api 切到 `m23-production-v1`

合并 #527（许可证读取支持 PEP 639）与 #529（依赖批量升级）后重建 api 镜像并切换生产。web 没有重建，
锚点不变。

| 服务 | tag | image ID | 构建时间（CST） | 来源 |
|---|---|---|---|---|
| api | `aios/api:m23-production-v1` | `sha256:a24c24328cac6e398bcaad48b76827ef7b452c5ee6264b46ff3c4b944c3bcc40` | 2026-12-03 23:32:57 | main `074103d6`，逐文件比对见下 |
| web | `aios/web:m22-production-v1` | `sha256:7c1e9f4d984255ded16475baa36648569eceb4febb48efbb8906e541bfc8a26b` | 2026-12-02 23:15:25 | 不变，见 §3 |

这次的来源证据不靠构建时间：把**运行中容器**里的 `app/` 全部文件与 `requirements.txt`（共 198 个，
去掉 CR 后逐个算 SHA-256）与提交 `074103d6` 对象库里的 blob 比对——**198 / 198 一致**，容器里没有多出的
文件，提交里也没有缺的文件。§5 第 3 条（镜像不带来源标签）仍然成立，只是这一次用比对补上了。

切换与验证（`docs/PUBLIC_EDGE_DEPLOYMENT.md` §8）：

- **切换**：先备份 `infra/env.production-recovery`，只改 `AIOS_IMAGE_TAG` 一行（m21 → m23）。
  `production_recovery.py` 要求这个 pin 与运行容器一致，所以两者必须同一次改。回滚 = 把这一行改回
  `m21-production-v1` 再 `up -d`（m21 镜像仍在本机）。
- **健康**：从 `up -d` 发出到容器 healthy 共 32 秒（当时计时）。日志佐证：容器启动 1.7 秒后
  `Application startup complete`，5.3 秒时第一次 `/health` 200。其余 6 个容器未受影响（切换后仍是
  10 小时连续运行、healthy）；本地 `/health`、`/api/v1/version`（0.1.0，与 `VERSION` 一致）、
  `/api/v1/auth/status` 均 200，启动日志无错误。
- **公网**（经 VPS）：`https://ndtool.cn/aios/health`、`/aios/api/v1/version`、`/aios/api/v1/auth/status`、
  `/aios/login` 均 200。
- **许可证**：容器内用仓库自己的工具算，声明依赖 20 个、UNKNOWN **0** 个（m21 镜像是 7 个，
  见 `docs/evidence/license-report-pep639-2026-12/README.md`）。
- **切换后立即跑一次 drift-watch（旧锚点）**：`drift-watch-20261203-153453`，drift=**true**，pass=26 fail=2，
  原因只有 `image-tag-mismatch:api`、`image-digest-mismatch:api`——有意切换的形状，七服务健康检查全过。
- **新锚点（本分支）对同一生产状态只读运行**：`drift-watch-20261203-154240`，drift=**false**，pass=28 fail=0，
  退出码 0。合并后从主检出再跑一次确认（§8 第三步）。

## 7. 第三次同步（2026-12-06）：api 切到 `m24-production-v1`，镜像第一次自己报出提交

合并 #488（fastapi 0.118 → 0.165）与 #532（镜像带源码提交）后重建并切换。web 未重建。

| 服务 | tag | image ID | 构建时间（UTC） | 来源 |
|---|---|---|---|---|
| api | `aios/api:m24-production-v1` | `sha256:f3b6e5101718ac1985913a318a0abd0f880e2c4fb04a7245f67046ec660e86af` | 2026-12-03 17:05:43 | main `f76d24be`（镜像标签、`/api/v1/version`、逐文件比对三处一致，见下） |
| web | `aios/web:m22-production-v1` | `sha256:7c1e9f4d984255ded16475baa36648569eceb4febb48efbb8906e541bfc8a26b` | 2026-12-02 23:15:25 | 不变，见 §3 |

**来源证据三处一致**（§5 第三条从这一版起对 api 成立）：

- 镜像标签 `org.opencontainers.image.revision` = `f76d24bedc8ac460a95e94583ce9fdd08e3a82dd`
- `GET /api/v1/version` → `"git_commit":"f76d24b"`（此前恒为 `not_available`）
- 运行中容器 198 个源文件与提交 `f76d24be` 逐一比对，198 / 198 一致

**框架大版本升级的接口对比**（切换前，在 `--network none` 的一次性容器里导出两版 OpenAPI 文档比对）：
fastapi 0.118.3 → **0.165.1**、Starlette 0.48.0 → 1.10.0。

- 操作数 178 → 178，没有增减，**操作定义零变化**
- 194 个 schema 只有三处不同，且都是纯增量：两个上传体多了文档标注 `contentMediaType`，框架自带的
  `ValidationError` 多了两个可选字段 `ctx`、`input`
- 结论：客户端用到的响应结构没有变化，可以直接切换

**切换与验证**：

- 只改 `AIOS_IMAGE_TAG` 一行（m23 → m24），`up -d --no-build --pull never api`；api 容器 8 秒 healthy，
  启动日志无错误；其余 6 个容器未受影响。回滚 = 改回 `m23-production-v1`（镜像仍在本机）。
- 本地 `/health`、`/api/v1/version`、`/api/v1/auth/status`、`/api/v1/meta/latest-app` 均 200；公网
  `/aios/health`、`/aios/api/v1/version`、`/aios/api/v1/auth/status`、`/aios/login` 均 200。
- 容器内许可证：声明 20 个、UNKNOWN 0 个；fastapi 0.165.1、pydantic 2.14.4、sqlalchemy 2.1.9、
  livekit 1.1.21。
- 切换后立即跑一次（旧锚点）：`drift-watch-20261206-035816`，drift=**true**，pass=26 fail=2，原因只有
  `image-tag-mismatch:api`、`image-digest-mismatch:api`。
- 新锚点（本分支）对同一生产状态：`drift-watch-20261206-035855`，drift=**false**，pass=28 fail=0，退出码 0。

**构建上的一个教训**：#532 把 `ARG GIT_SHA` 放在了 Dockerfile 开头，构建参数一变，其后所有层缓存失效——
这一版从 apt、pip 开始全量重建（约 5 分钟），pip 层还会重新解析没钉死的间接依赖。修正（移到末尾）另行提交。

## 8. 第四次同步（2026-12-06）：api 切到 `m25-production-v1`、web 切到 `m23-production-v1`，第一次整体重建

合并 #533–#537 后，api 与 web 两个镜像一起重建，并第一次用同一份 compose 把 7 个长驻容器全部重建——
日志轮转（#537）和 LiveKit 的 digest 固定只有重建后才生效。

| 服务 | tag | image ID | 构建时间（UTC） | 来源 |
|---|---|---|---|---|
| api | `aios/api:m25-production-v1` | `sha256:e72d3bee2953c84a7dedcd8b7a0b946f5caf37e0b8cfa1cc38e8b53e6a5a2132` | 2026-12-06 11:24:08 | main `e895db7e`（#537 合并提交；镜像标签 `org.opencontainers.image.revision` = `e895db7e5189…`、`/api/v1/version` → `e895db7`、运行中容器的 tag 与 digest 三处一致） |
| web | `aios/web:m23-production-v1` | `sha256:86be6da0bedc1498a690197d82d529e5254cf7031b09cece92111aeee04d7785` | 2026-12-06 11:25:04 | 同一提交 `e895db7e`；web 镜像没有任何标签（§5 第三条对 web 仍成立），关联依据是干净的独立检出与构建时间 |

- api 相对 `m24`（`f76d24be`）多出的合并：#533（drift-watch 锚点）、#534（api Dockerfile 的构建参数挪到末尾）、
  #535（语音评测显式指定识别模型）、#536（错题本）、#537（compose）。
- web 相对 `m22`（`471a1a71`）多出的改动：错题本与壳层修正（#536），以及依赖升级（typescript 7.0.2、
  eslint 10.16.0、livekit-client 2.25.0、`@radix-ui/react-slot` 1.5.0）——`apps/web` 下 9 个文件。
- 两个镜像都从一个干净的独立检出构建（主检出当时有另一会话的未提交改动，没有用它）。其后的 main 只多了
  #538（只改文档），镜像内容不受影响。

**镜像对比**（在 `--network none` 的一次性容器里导出，与切换时点无关，可随时重做）：

- api：OpenAPI 路径 156 → 158，多出的正是 `/api/v1/student/mistake-book` 与 `/export`；schema 194 → 199。
- web：`/aios/login` 200、`/` 404（basePath 构建）；登录页 HTML 含「错题本」入口。

**切换过程与一次生产中断**（如实记录。时间均为 CST，取自 Docker 的容器创建 / 启动时间戳与当时的计时）：

- 19:25:54 整体 `up -d --no-build --pull never`。livekit 启动失败，报错是无法绑定 `192.168.8.3:7889`。
  原因：生产 env 的 `AIOS_LIVEKIT_BIND_IP=192.168.8.3` 是这台机器此前所在网络的局域网地址；机器换了网络后
  这个地址已不在本机（当时是 192.168.42.240 与 192.168.5.3）。旧的 livekit 容器是地址还在时创建的，此后再没
  重建过，所以问题一直被掩盖——**局域网语音在这次切换之前就已经不可用**（浏览器用的
  `AIOS_PUBLIC_LIVEKIT_URL` 也指向那个旧地址）。
- compose 在 livekit 启动失败时中断了整批启动：7 个容器都已重建，但一个都没启动——API、Web、数据库全部
  不可用。postgres / redis / minio / searxng 的新容器创建于 19:25:54，web 于 19:25:58。
- 19:29:13 先把不依赖该地址的 6 个服务拉起：postgres / redis / minio / searxng 于 19:29:14 启动，web 于
  19:29:30，api 随后 healthy（19:29:37）。**API / Web 中断约 3 分 43 秒。**
- 19:34 把 `AIOS_LIVEKIT_BIND_IP` 与 `AIOS_PUBLIC_LIVEKIT_URL` 改回文档默认的回环地址（改前备份），再整体
  `up` 一次成功。`AIOS_PUBLIC_LIVEKIT_URL` 也注入 api 容器，所以 api 与 livekit 一起被重建：19:34:46 /
  19:34:47 启动，其余 5 个容器保持运行。**LiveKit 不可用约 9 分钟。**
- 为什么改 env，而不是只在这次启动时临时覆盖：`AIOS_PUBLIC_LIVEKIT_URL` 写在生产 pin 文件里，而恢复编排
  （`production_recovery.py`）同样走 compose 的整体 `up -d`——只要 pin 文件里还是那个旧地址，任何一次整体
  `up`（包括重启后的恢复）都会在同一处失败并再次中断其余服务。回环地址是唯一不随网络变化的值。
- **代价**：局域网语音（同一 Wi-Fi 下的手机或浏览器直连 `ws://<局域网地址>:7880`）要等维护者定下用哪个网络，
  再把这两个键改回实际地址。本机浏览器与本机 App 不受影响。

**切换后的验证**：

- 7 个容器 healthy；`LogConfig` 全部为 `json-file` + `max-file:5 max-size:20m`；livekit 按 digest `e37d68f1…` 运行。
- 容器内 API 访问 `http://livekit:7880/` 返回 OK。
- 本机（生产 compose 只发布在回环地址）：API `127.0.0.1:8000` 的 `/health`、`/api/v1/version`、
  `/api/v1/auth/status` 均 200，错题本两个接口未登录 401；web `127.0.0.1:3011` 的 `/aios/login`、
  `/aios/mistakes` 均 200，`/` 404（basePath 构建）。
- 公网：`https://ndtool.cn/aios`、`/aios/health`、`/aios/login`、`/aios/mistakes`、`/aios/api/v1/version`
  均 200；`/aios/api/v1/version` → `"git_commit":"e895db7"`；错题本两个接口未登录 401。
- 真实浏览器（Chrome，匿名访问公网地址）：1280 宽顶栏 9 项单行、无横向溢出，「错题本」入口指向
  `/aios/mistakes`；`/aios/mistakes` 显示「请先登录」；390 宽底栏 sticky、9 项、高 113px，
  `scroll-padding` 上 57px / 下 113px；控制台只有 4 条预期内的 401（`/api/v1/auth/me`），脚本异常 0 个。

**drift-watch**：

- 切换后立即跑一次（旧锚点）：`drift-watch-20261206-113541`，pass=24 fail=4，原因只有 api 与 web 的
  `image-tag-mismatch` / `image-digest-mismatch`。
- 新锚点（本分支）对同一生产状态：`drift-watch-20261206-113757`，drift=**false**，pass=28 fail=0，退出码 0。
- 合并（#539）后从主检出再跑一次（`docs/PUBLIC_EDGE_DEPLOYMENT.md` §8 第三步）：
  `drift-watch-20261206-120701`，drift=**false**，pass=28 fail=0，退出码 0。
- 计划任务（每 15 分钟）自己的报告印证了同一条时间线（报告编号为 UTC）：`drift-watch-20261206-113002`
  （19:30:02 CST）记到 `compose-service-missing:livekit` 与 `container-not-healthy:livekit`——livekit 尚未
  恢复，api 与 web 的健康检查没有出现在失败理由里；旧锚点期间（`113541` / `114502` / `120002`）理由只剩
  api 与 web 的 tag / digest；锚点合并后计划任务自己跑的 `121502` / `123002` / `124502` 均为 drift=**false**。

**回滚**：`m24-production-v1`（api）与 `m22-production-v1`（web）仍在本机；改回 `infra/env.production-recovery`
的两个 tag 后 `up -d --no-build --pull never api web`。pin 文件的两次改动前各有一份备份
（`artifacts/ops/m25-production-cutover/20261206-1930/`，gitignored）。

**教训与后续**：

- 整体重建之前，应当先核对每个服务要绑定的宿主地址现在是否还在本机。这次没有做，是中断的直接原因。
- 恢复编排与预检工具原先都不检查这件事，现已补上：`production_recovery.py` 在 `up` 之前、
  `production_restore_preflight.py` 在分类时，渲染各服务发布端口的宿主绑定地址并逐个做 0 端口试绑；
  地址已不在本机 → `bind-address-unavailable`，在动任何容器之前拒绝（CHANGELOG「恢复 —— 发布端口的
  宿主绑定地址失效时，在动任何容器之前拒绝」）。用合成 env 指向事故地址 `192.168.8.3` 实测，预检
  报出 `livekit`；指向当前局域网地址则不报。
- 生产 host 是会换网络的机器。把会变的局域网地址写进生产 pin 文件，本身就是一个漂移源。
## 9. 第五次同步（2026-12-07）：api 切到 `m26-production-v1`，只重建 api

#542 修的是流式朗读出来是噪音（`docs/evidence/tts-stream-noise-2026-12/README.md`）。`m25` 含这个缺陷，
现网 App 与网页的朗读通道读出来都是沙沙声，所以合并后当天就切，不等下一次整体重建。

| 服务 | tag | image ID | 构建时间（UTC） | 来源 |
|---|---|---|---|---|
| api | `aios/api:m26-production-v1` | `sha256:68ab2d533293285c6bffb84d51cd04a6cf2e62e00a24624bc28a15a40b3a6ca6` | 2026-12-06 19:16:14 | main `a4444642`（#542 合并提交；镜像标签 `org.opencontainers.image.revision` = `a4444642410…`、`/api/v1/version` → `a444464`、运行中容器的 tag 与 digest 三处一致） |

- api 相对 `m25`（`e895db7e`）多出的合并：#538、#541（文档）、#539（上一批锚点）、#540（绑定地址预检）、
  #502（前端类型依赖）、#493（Android 依赖）、#542。其中改到 api 运行时代码的只有 #542：
  `app/voice/providers.py` 与新增的 `app/voice/audio_checks.py`；compose 没有变。web 锚点不变。
- 镜像从一个干净的独立检出（`a4444642`）构建。切换前的核对：镜像里 `services/api/app` 的 203 个文件与该提交
  逐个比对一致；用这个镜像起一次性容器跑 `tools/voice/smoke_local_voice.py`（真实引擎）全过——流式 28 块、
  5.28 s、样本乱跳占比 0.00%，听写与输入逐字一致。恢复预检 `verdict: healthy`。

**切换**（CST）：pin 文件先备份到 `artifacts/ops/m26-production-cutover/<时间戳>/`（gitignored），只改
`AIOS_IMAGE_TAG` 一个键，再 `up -d --no-build --pull never api`。03:19:56 开始，03:19:58 容器启动，随即
healthy——**api 中断约 2–5 秒**；其余 6 个容器保持 8 小时前的启动时间，没有重启。
回滚：把该键改回 `m25-production-v1`，再跑同一条命令。

**切换后的验证**：

- 运行中容器的镜像 tag 与 image ID 都等于 `m26` 镜像；`docker image inspect` 的 revision 标签 = `a4444642410…`。
- 本机 `127.0.0.1:8000` 与公网 `https://ndtool.cn/aios`：`/health` 200，`/api/v1/version` → `"git_commit":"a444464"`。
- **朗读内容**（这次是量出来的，不是看状态码。脚本对两个入口各跑一次整段与流式，字节存档后先用
  `app/voice/audio_checks.py` 的判据检查，再交给本地 ASR 听写。）
  合成「二分查找在一个已排序数组的平均时间复杂度是对数。」：

| 入口 | 出口 | 时长 | 谱平坦度 | 过零率 | 样本乱跳占比 | ASR 听写 |
|---|---|---|---|---|---|---|
| 本机 | 整段 | 5.16 s | 0.0024 | 1564 Hz | 0.09% | 与输入逐字一致 |
| 本机 | 流式 | 6.28 s | 0.0025 | 1561 Hz | 0.01% | 与输入逐字一致 |
| 公网 | 整段 | 6.08 s | 0.0039 | 1553 Hz | 0.03% | 与输入逐字一致 |
| 公网 | 流式 | 6.92 s | 0.0021 | 1449 Hz | 0.06% | 与输入逐字一致 |

  流式两例分别是 48 / 84 块、全部偶数长度、以结束标记结尾；公网首个字节在请求后 2.06 s 到达
  （服务端观测首块 1.97 s）。对照 `m25`：同一句话的流式输出是 3.84 s、谱平坦度 0.5557、听写为空。
- drift-watch：旧锚点 pass=26 fail=2（只有 api 的 tag / digest 不符）；本 PR 的锚点 pass=28 fail=0。

**没有做的**：手机扬声器出来的声音要靠人耳确认——设备上没有可用的命令行录音工具。
## 10. 第六次同步（2026-12-07）：api 切到 `m27-production-v1`（口述作答修复），只重建 api

#557 修的是口述作答记错（`docs/evidence/voice-answer-option-keys-2026-12/README.md`）：四选项的题说「选 E」
真的记成 E、判断题说「第一个」记成 A、网页端把「不对」判成「对」。合并后当天切换。

| 服务 | tag | image ID | 构建时间（UTC） | 来源 |
|---|---|---|---|---|
| api | `aios/api:m27-production-v1` | `sha256:817d3f60e2573a1f0a0d784cfd4472e9d380ca737ab3d41a07e5510c84dad740` | 2026-12-07 04:27:20 | main `81ea2645`（#557 合并提交；镜像标签 `org.opencontainers.image.revision` = `81ea264543c…`、`/api/v1/version` → `81ea264`、运行中容器的 tag 与 digest 三处一致） |

- api 相对 `m26`（`a4444642`）多出的合并：#543（上一批锚点）、#554（App 修复，只动 Android）、#556（发版，只动
  Android 与 CHANGELOG）、#555（冒烟听写容错：`app/voice/audio_checks.py`）、#557（口述作答：
  `api/routes/voice.py`、`domain/answer_normalizer.py`、`domain/intent_parser.py`）。compose 没有变。web 锚点不变。
- 切换前的核对：镜像从一个干净的独立检出（`81ea2645`）构建；镜像里 `services/api/app` 的 200 个文件按 git blob id
  与该提交逐个比对一致；用这个镜像起一次性容器跑 `tools/voice/smoke_local_voice.py`（真实引擎，默认句子）两轮全过，
  听写与输入逐字一致；恢复预检 `verdict: healthy`。

**切换**（CST）：pin 文件先备份到 `artifacts/ops/m27-production-cutover/<时间戳>/`（gitignored），只改
`AIOS_IMAGE_TAG`，再 `up -d --no-build --pull never api`。12:30:05 开始，12:30:07 容器启动，随即 healthy——
**api 中断约 2–5 秒**；其余 6 个容器没有重启。回滚：把该键改回 `m26-production-v1`，再跑同一条命令。

**同一天早些时候的一次 api 重建（镜像不变）**：12:25 发布 v0.5.5 后，更新 pin 文件里的 `AIOS_LATEST_ANDROID_VERSION` /
`_VERSION_CODE` / `_DOWNLOAD_URL` / `_DOWNLOAD_URL_FALLBACK` / `_SHA256` 五个键（改前备份在
`artifacts/ops/android-v0.5.5-latest-app/<时间戳>/`），`up -d … api` 一次（12:25:09–12:25:11）让新值生效；
本机与公网的 `/api/v1/meta/latest-app` 都是 0.5.5 / 21，sha256 与 Release 的 manifest 一致。
**回退通道此时是空的**：`_DOWNLOAD_URL_FALLBACK` 按既定布局指向 AtomGit 的 v0.5.5 Release，而 AtomGit 上的这份资产
要靠 AtomGit 接口上传（12-04 用的是用户当时提供的令牌），这次还没有传——该地址在补上之前是 404。主通道
`https://ndtool.cn/android/ai-learning-os-0.5.5-release-signed.apk` 可下载（206，两端 sha256 一致）。

**切换后的验证**：

- 运行中容器的镜像 tag 与 image ID 都等于 `m27` 镜像；revision 标签 = `81ea264543c…`。
- 本机与公网：`/health` 200，`/api/v1/version` → `"git_commit":"81ea264"`，`/api/v1/meta/latest-app` 仍是 0.5.5 / 21。
- 朗读内容（公网入口）：整段 5.76 s、谱平坦度 0.0024；流式 5.92 s、0.0029、样本乱跳占比 0.06%、75 块全部偶数长度、
  以结束标记结尾，ASR 听写与输入逐字一致。
- drift-watch：旧锚点 pass=26 fail=2（只有 api 的 tag / digest 不符）；本 PR 的锚点 pass=28 fail=0。

**没有做的**：

- 口述作答的修复**没有在现网上实测**：仓库的验证账号在生产上没有可用试卷（生产不像测试库有 seed 卷，试卷是用户
  自己生成的），要试就得在生产库里生成一场考试。这项修复的依据是路由级测试（内存库，15 个）、全量测试，
  以及「镜像里的文件与合并提交逐个一致」。

## 11. 第七次同步（2026-12-07）：api 切到 `m28-production-v1`（书面作答 + 学习页 500 修复），只重建 api

#560 修的是三件事（`docs/evidence/voice-written-answer-2026-12/README.md`）：论述/简答题可以语音作答、
同一份试卷对应多个课程草稿时学习页不再 500；以及 App 端「麦克风授权后第二次进页面录不了音」。合并后当天切换。

| 服务 | tag | image ID | 构建时间（UTC） | 来源 |
|---|---|---|---|---|
| api | `aios/api:m28-production-v1` | `sha256:f2edb7514a8f5b1b1fd7e00a99832bc8dff55d0daa8d851e5fc965fca54ab47f` | 2026-12-07 09:58:02 | main `5740d1b7`（#560 合并提交；镜像标签 `org.opencontainers.image.revision` = `5740d1b74a31…`、`/api/v1/version` → `5740d1b`（本机与公网入口一致）、运行中容器的 tag 与 digest 三处一致） |

- api 相对 `m27`（`81ea2645`）多出的合并：#558（上一批锚点）、#559（v0.5.5 发版证据，只动文档）、
  #560（`domain/answer_normalizer.py`、`api/routes/study.py`、Android 与测试）。compose 没有变。web 锚点不变。
- 切换前的核对：镜像从一个干净的独立检出（`5740d1b7`）构建；镜像里 `services/api/app` 的 200 个文件按 git blob id
  与该提交逐个比对一致；用这个镜像起一次性容器跑 `tools/voice/smoke_local_voice.py`（真实引擎）一轮全过
  （`asr=PASS tts=PASS tts_stream=PASS`，整段与流式的听写都与输入逐字一致）；恢复预检 `verdict: healthy`。
- 切换：pin 先备份到 `artifacts/ops/m28-production-cutover/`；`AIOS_IMAGE_TAG` m27 → m28；只重建 api，
  18:00:12–18:00:14（+08:00）完成，`/health` 本机与公网都是 200。
- 朗读内容（公网入口，在 m28 上实测）：流式 5.12 s、谱平坦度 0.0038、样本乱跳占比 0.017%、ASR 听写与输入一致。
- **没有做的**：修复的行为本身没有在现网实测（验证账号在生产上没有试卷，不在生产库里造数据）；依据是路由级测试、
  全量测试、镜像文件比对，以及一次性实例上的模拟器流程（见该切片证据文档）。
- drift-watch 锚点同步：旧锚点 pass=26 fail=2（`image-tag-mismatch:api`、`image-digest-mismatch:api`），
  新锚点 **pass=28 fail=0（drift=false）**。

## 12. 第八次同步（2026-12-07）：api 切到 `m29-production-v1`（App 学习优先改版的服务端部分），只重建 api

#564（App 改版 + AI 讲师）合并（main `85c3a26d`）后切换。服务端新增 `GET /papers/{id}/lecture` 讲稿接口、
`PaperOut.is_course` 课程标记，修复 materialize 从未回写 `materialized_paper_id` 与模板讲稿念 JSON。

| 服务 | tag | image ID | 构建时间（UTC） | 来源 |
|---|---|---|---|---|
| api | `aios/api:m29-production-v1` | `sha256:32c2dafdb5a353d6a4ad9604a86f5fc9628b1dd0f765463546fcbfb92178ede8` | 2026-12-07 14:13:10 | main `85c3a26d`（#564 合并提交；镜像标签 `org.opencontainers.image.revision` = `85c3a26d…`、`/api/v1/version` → `85c3a26`（本机与公网入口一致）） |

- 切换前核对：镜像从 main 检出构建（`--build-arg GIT_SHA` 打入 `AIOS_GIT_COMMIT`）；相对 m28 改动的 6 个
  `services/api/app` 文件与合并提交逐个一致；一次性容器（临时 SQLite + 合成 secret）`/health` 200、
  `/api/v1/version` = `85c3a26`、`GET /papers/{id}/lecture` 无凭据 401（路由注册在案）。Docker CI（同提交）
  compose build + healthy + smoke 通过。
- 切换：pin 备份到 `artifacts/ops/m29-production-cutover/`；`AIOS_IMAGE_TAG` m28 → m29；只重建 api，
  22:16:39–22:16:41（+08:00）完成，`/health` 本机与公网都是 200；`/api/v1/meta/latest-app` 仍是 0.5.6 / 22
  （等 App 0.6.0 发版后再指向）。
- **没有做的**：讲稿接口没有在现网实测（验证账号在生产没有课程试卷，不在生产库造数据）；依据是路由级测试
  （`test_paper_lecture.py` 等）、全量 pytest 6965 过、镜像文件比对与一次性容器冒烟，以及真机对一次性实例的
  全流程验证（`docs/evidence/app-redesign-2026-12/README.md`）。
- drift-watch 锚点同步：旧锚点 pass=26 fail=2（`image-tag-mismatch:api`、`image-digest-mismatch:api`），
  新锚点 **pass=28 fail=0（drift=false）**。

## 13. 第九次同步（2026-12-07）：web 切到 `m24-production-v1`（纸墨配色对齐 App），只重建 web

#565（Web 纸墨令牌）合并后切换。

| 服务 | tag | image ID | 构建时间（UTC） | 来源 |
|---|---|---|---|---|
| web | `aios/web:m24-production-v1` | `sha256:6bd32f08a88f48b6a53b725368ddae31c6ee54a2c36bf251bd6b06ac8642ce7d` | 2026-12-07 15:02 前后（两次构建，见下） | main `d4b36bed`（#568 合并后；内容即 #565 的 globals.css 等改动） |

- **事故与修复（如实记录）**：第一次 m24 构建漏传 `--build-arg NEXT_PUBLIC_BASE_PATH=/aios`
  （公共构建的必需参数），HTML 引用 `/_next/...`，而边缘 nginx 只代理 `/aios/...` —— 切换后约 15 分钟内
  公共 Web 无样式（HTML 正常、CSS 404）。部署后例行真浏览器复验抓到（body 计算色 `rgb(0,0,0)`、
  样式表 0 规则），立即用正确参数重建（另发现 Git Bash 会把 `/aios` 改写成 Windows 路径导致
  fail-closed 校验拒绝，`MSYS_NO_PATHCONV=1` 解决）并重建容器。修复后真浏览器实测：
  body `rgb(243,233,210)`（= 令牌 `#f3e9d2`）、样式表 200 且含纸色令牌。api 未受影响。
- 切换前核对：容器内 CSS 含 `f3e9d2`、不含 `f6f5f1`；HTML `href="/aios/_next/..."`。
- pin 备份 `artifacts/ops/m24-web-cutover/`；`AIOS_WEB_IMAGE_TAG` m23 → m24；只重建 web。
- drift-watch 锚点同步：旧锚点 pass=26 fail=2（web tag/digest），新锚点 pass=28 fail=0。

## 14. 第十次同步（2026-12-09）：api 切到 `m31-production-v1`（教材入库镜像 + 课程管理 + 对象存储读缺键修复），web 切到 `m26-production-v1`（搜教材显示版本-出版社）

#570 / #571 / #573 合并后切换。**中间有一次回归与回滚，如实记录**：00:41 api 先切到
`m30-production-v1`（#570），4 分钟后启动整批预取返回 500——MinIO 实现读不存在的键抛
`ClientError(NoSuchKey)`，而调用方只接 `KeyError`：凡是共享缓存里还没有的书，点导入都会 500。
00:47:00 回滚到 `m29-production-v1`（m30 在线约 5 分 42 秒）。修复（#571：存储层翻译、两种后端同一契约的
测试、Docker 冒烟加真 MinIO 探针）之后以 m31 重新上线。细节见
`docs/evidence/textbook-mirror-course-manage-2026-12/README.md` §6。

| 服务 | tag | image ID | 构建时间（UTC） | 来源 |
|---|---|---|---|---|
| api | `aios/api:m31-production-v1` | `sha256:d0a94c61d45b5728f32298d0f1f1a351c5cbe70d066606257144e01b089e27dc` | 2026-12-08 17:59:43 | main `bde264dd`（#573 合并提交；api 内容 = #570 + #571；镜像标签 `org.opencontainers.image.revision` = `bde264dd…`、`/api/v1/version` → `bde264d`，本机与公网入口一致） |
| web | `aios/web:m26-production-v1` | `sha256:af9f60cf870453dea0a0c87742a6fe97fa98ed8069f7e30718c5563dfe5ec4e0` | 2026-12-08 17:59:55 | main `bde264dd`（同上；web 内容 = #570 + #573） |

- **切换前核对（m31，补上 m30 缺的那一步）**：镜像内相对 m30 基线改动的 2 个文件与合并提交逐个一致；
  一次性容器（生产入口 `app.voice_entrypoint:app`，内存对象存储）冒烟 11/11；再用同一镜像、生产入口，
  对**真实 MinIO + 真实 PostgreSQL** 的一次性环境：那条在生产上失败的只读探针通过（缺键 → None）、
  目录同步 2087 条、预取 20 本 0 失败、导入字节与 sha256 一致。
- 切换：api 的 pin 备份到 `artifacts/ops/m31-production-cutover/`，`AIOS_IMAGE_TAG` m29 → m31，只重建 api，
  02:04:02–02:04:04（+08:00）；web 的 pin 备份到 `artifacts/ops/m26-web-cutover/`，`AIOS_WEB_IMAGE_TAG` m25 → m26，
  只重建 web，02:10:05–02:10:06（api 容器未受影响——当时整批预取正在里面跑）。
  本机与公网 `/health` 200、`/api/v1/version` = `bde264d`；公网样式表 200 且含纸色令牌。
- 生产只读探针（m31，容器内）：`read_cache_meta(不存在的键)` → None、`exists(不存在的键)` → False。
- 生产端到端（公网入口，一次性验证账号 `verify_mirror_1209`）：没缓存的书导入 7.0 秒就绪、已预取的书 0.2 秒；
  取回 6,850,073 / 5,712,583 字节，sha256 与服务端一致；Web 真实浏览器点「下载到本机」拿到同一份文件。
- 整批预取 02:04:31 启动（2087 本 / 46.6 GB），在 api 容器里无人值守运行。
- 中间经过、不再使用的镜像：api `m30-production-v1` = `sha256:8c2b8c1e3b88e6ecc96fbd311e0968bc65b50e9cd224e429803a68c66853e68b`
  （main `bee19b3d`，00:41:16–00:46:58 在线）；web `m25-production-v1` = `sha256:27c536e88db97a8ccef94b9c1b8d92153bbcdf32f4f144139534ad111ada417a`
  （main `bee19b3d`，00:44:49–02:10:05 在线）。
- drift-watch 锚点同步：旧锚点 pass=24 fail=4（api tag/digest、web tag/digest），新锚点 pass=28 fail=0（drift=false）。

## 15. 第十一次同步（2026-12-09）：web 切到 `m27-production-v1`（搜教材结果行在手机宽度下可读），只重建 web

#578 合并后切换。问题是在生产上用真实浏览器、**手机宽度（390 px）**复查时发现的：搜教材每一行的书名 / 版本 / 学段
被挤成「义务教…」「人教版-人…」「初中 · 生…」——文字区只剩 64 px，同一行右边的「许可未逐册核验」标签、
「导入」按钮、「来源」链接不换行。顾客在手机浏览器里读不到版本名，同名的教材还是分不出来。
之前（§14 的 web m26）只在 1440 px 宽度下验过，没看到。细节见
`docs/evidence/textbook-mirror-course-manage-2026-12/README.md` §6.6。

| 服务 | tag | image ID | 构建时间（UTC） | 来源 |
|---|---|---|---|---|
| api | `aios/api:m31-production-v1` | `sha256:d0a94c61d45b5728f32298d0f1f1a351c5cbe70d066606257144e01b089e27dc` | （不变，见 §14） | main `bde264dd` |
| web | `aios/web:m27-production-v1` | `sha256:7bb674b1d4c80cdc6e1895cd5b150b96bb98fa34f288d5de73286b3148b0d846` | 2026-12-08 20:49:42 | main `509bbca7`（#578 合并提交；相对 m26 只多这一个 Web 改动） |

- **切换前核对**：镜像内编译产物——样式表含 `.flex-wrap` / `.basis-56` / `.gap-y-2` / `.break-words` 四条规则，
  JS 分块里有新的结果行类名、没有旧的；一次性容器冒烟 `/aios` 200、根路径 404（`/aios` 基础路径生效）、
  提供出来的样式表含新规则与主题令牌。
- 修法先在真实的生产页面上用注入样式预验（390 px 文字区 64 → 296 px；1440 px 布局不变），再改代码、构建。
- 切换：pin 备份到 `artifacts/ops/m27-web-cutover/20261209-045111/`（gitignored），`AIOS_WEB_IMAGE_TAG`
  m26 → m27，只重建 web，04:51:40–04:51:41（+08:00）；api 容器未受影响（仍是 02:04:04 启动的那个，
  整批预取在里面继续跑）。
- 切换后：本机与公网 `/aios` 200（`/aios/` → 301 → `/aios`），样式表 `39-3kyuj7w3ol.css`（38,071 字节，
  immutable）含新规则；真实浏览器对生产在 390 px 与 1440 px 两个宽度下复验——手机宽度下书名 / 版本 / 学段
  三行都不再截断（文字区 296 px，行高 124，操作区在下一行），桌面宽度布局不变（文字区 691 px，行高 72）。
- 不再使用的镜像：web `m26-production-v1` = `sha256:af9f60cf870453dea0a0c87742a6fe97fa98ed8069f7e30718c5563dfe5ec4e0`
  （main `bde264dd`，02:10:06–04:51:41 在线）。
- drift-watch 锚点同步：旧锚点 pass=26 fail=2（web tag/digest），新锚点 pass=28 fail=0（drift=false）。

## 16. 第十二次同步（2026-12-09）：api 切到 `m32-production-v1`（定制课程改稿：标题不带章号、「加深」只深一级），只重建 api

#581 合并后切换。问题是对着**生产的真实模型**跑定制课程的改稿时看到的（之前只用桩验过链路）：续写的标题
自带章号（应用显示的是「第N章 · 标题」，就成了「第5章 · 第5章「…」」，AI 讲师朗读也会重复）；「加深」
一步跨到了集合论、通解公式，不是初一学生能懂的内容。细节见
`docs/evidence/textbook-mirror-course-manage-2026-12/README.md` §3。

| 服务 | tag | image ID | 构建时间（UTC） | 来源 |
|---|---|---|---|---|
| api | `aios/api:m32-production-v1` | `sha256:c87680a481789df01a6bc25264a1ce0be1f605da3ecd2773f2042f4606014c82` | 2026-12-09 02:04:35 | main `31c97ba1`（#581 合并提交；相对 m31 只多 `services/api/app/domain/llm_course_editor.py` 一个源码文件；`/api/v1/version` → `31c97ba`，本机与公网入口一致） |
| web | `aios/web:m27-production-v1` | `sha256:7bb674b1d4c80cdc6e1895cd5b150b96bb98fa34f288d5de73286b3148b0d846` | （不变，见 §15） | main `509bbca7` |

- **切换前核对**：镜像内相对 m31 基线改动的 1 个源码文件与合并提交逐字节一致（按 LF 归一比对）；
  一次性容器（临时 SQLite、合成 secret）冒烟 11/11；用真实模型复验新提示词——续写标题「复杂实际问题建模」
  「方程解法的逆向应用」，加深后仍是初一能懂的内容。
- 重启不会打断什么：整批预取 08:19 已全部做完（2087/2087）；导入任务没有排队或下载中的
  （就绪 8、失败 2、进行中 0）。
- 切换：pin 备份到 `artifacts/ops/m32-production-cutover/20261209-100947/`（gitignored）。**一次重启同时切两处**——
  `AIOS_IMAGE_TAG` m31 → m32；App 0.6.2 的真机门禁通过后，「最新版本」五个键
  （`AIOS_LATEST_ANDROID_VERSION` / `_VERSION_CODE` / `_DOWNLOAD_URL` / `_DOWNLOAD_URL_FALLBACK` / `_SHA256`）
  0.6.0 / 23 → 0.6.2 / 25。env 文件 42 行里恰好这 6 行变了，其余逐行未动。只重建 api，10:10:25–10:10:41（+08:00）。
- 切换后：本机与公网 `/health` 200、`/api/v1/version` = `31c97ba`、`/api/v1/meta/latest-app` = 0.6.2 / 25
  （sha256 `1b9fb0b7…1645c6ae`）；真机上正式包 0.6.2「我的 → 应用更新 → 检查更新」显示「已是最新版本（0.6.2）」。
- 不再使用的镜像：api `m31-production-v1` = `sha256:d0a94c61d45b5728f32298d0f1f1a351c5cbe70d066606257144e01b089e27dc`
  （main `bde264dd`，02:04:04–10:10:25 在线）。
- drift-watch 锚点同步：旧锚点 pass=26 fail=2（api tag/digest），新锚点 pass=28 fail=0（drift=false）。

## 17. 第十三次同步（2026-12-09）：api 切到 `m33-production-v1`（课程首次生成的解析容错 + 目录同步记录收尾），只重建 api

#583 / #584 合并后切换。两个修复都是上线之后才看到的：前者是读「课程首次生成」的解析代码时发现的几处边界
（真实模型一走样，接口回 500 而不是「可以重试」），后者是只读查看生产时发现一条目录同步记录从 10-23 起一直显示
running。细节见 `docs/evidence/textbook-mirror-course-manage-2026-12/README.md` §3 与 CHANGELOG。

| 服务 | tag | image ID | 构建时间（UTC） | 来源 |
|---|---|---|---|---|
| api | `aios/api:m33-production-v1` | `sha256:38930c3976e6abda20b291236b1a35610b6773766fbc8dae9452006eed783aed` | 2026-12-09 02:52:35 | main `80b47b49`（#584 合并提交；相对 m32 改动 `services/api/app` 下 3 个文件；`/api/v1/version` → `80b47b4`，本机与公网入口一致） |
| web | `aios/web:m27-production-v1` | `sha256:7bb674b1d4c80cdc6e1895cd5b150b96bb98fa34f288d5de73286b3148b0d846` | （不变，见 §15） | main `509bbca7` |

- **切换前核对**：在只读的检出里构建（不带着工作区里没提交的文档改动）；镜像内相对 m32 基线改动的 3 个文件与合并提交
  逐字节一致；镜像里直接调用——最外层是数组 → 当作可重试的失败、生成预算 2048、改稿与生成共用同一份解析、
  目录路由带上了收尾与标记的函数；一次性容器（临时 SQLite、合成 secret）冒烟 11/11。
- 真实模型（挂载改动后的模块，一次性容器、内存库）：生成 8/8、改稿的加深 / 优化 / 续写都成功。
- 重启不会打断什么：导入任务进行中 0。
- 中间隔着一次不是我们发起的重启（10:28 Docker Desktop 自动装更新，全部容器重启；见教材证据 §6.11）——
  m32 的锚点在 §16 同步之后 18 分钟就遇到了它，镜像锚点不受这种重启影响（容器起来还是同一个镜像）。
- 切换：pin 备份到 `artifacts/ops/m33-production-cutover/20261209-105318/`（gitignored），`AIOS_IMAGE_TAG` m32 → m33，
  只重建 api，10:53:36–10:53:43（+08:00）。
- 切换后：本机与公网 `/health` 200、`/api/v1/version` = `80b47b4`、`/api/v1/meta/latest-app` = 0.6.2 / 25、公网 `/aios` 200。
- **#584 在生产上的实证**：切换后跑了一次目录同步（上游提交没变，2087 条全部 unchanged，缓存不受影响）——
  那条 10-23 的遗留记录被收尾成 failed（原因「同步没有走到头（进程中断），记录在此收尾」），
  同步记录按状态计数 failed 1 / succeeded 4 / running 0。
- 不再使用的镜像：api `m32-production-v1` = `sha256:c87680a481789df01a6bc25264a1ce0be1f605da3ecd2773f2042f4606014c82`
  （main `31c97ba1`，10:10:25–10:53:36 在线，其中 10:28:34–10:29:25 因 Docker 重启不在线）。
- drift-watch 锚点同步：旧锚点 pass=26 fail=2（api tag/digest），新锚点 pass=28 fail=0（drift=false）。
