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
