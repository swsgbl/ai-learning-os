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
