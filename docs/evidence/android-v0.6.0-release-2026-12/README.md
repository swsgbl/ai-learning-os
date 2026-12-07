# v0.6.0 发版：学习优先改版 + AI 讲师（2026-12-07）

用户要求的全面改版（纸色、课程进首页、搜索入口、非空工作台、考试并入工作台、语音不单独占 tab）
加 AI 讲师（整门课程朗读、后台续播）。服务端部分已随 `m29-production-v1` 上线（#564、锚点 §12）。

## 1. 构建与签名

| | |
|---|---|
| 发布 PR | #567 `release(android): v0.6.0（versionCode 23）`，六项检查全绿后合并，main `63fd6007` |
| 标签 | `v0.6.0`（附注标签）→ `63fd6007` |
| 版本 | versionCode 22 → 23 · versionName 0.5.6 → 0.6.0 |
| 工作流 | `.github/workflows/release-android.yml`，run 47843395076「Build + verify + publish APK」成功 |
| GitHub Release | id 472426944（按工作流惯例标为 pre-release） |
| 资产 | `ai-learning-os-0.6.0-release-signed.apk`（10,111,725 字节）、`manifest.json`（714 字节） |
| sha256 | `0c9cdd1d284a58137f6873d851f75be170d1c1df18432731ecf53d9a54ba4882`（与 manifest.json 一致） |
| 签名（apksigner） | v2 true、v3 true、v1 false（与 0.5.4–0.5.6 一致） |
| 签名证书 SHA-256 | `b583ed9e75840ff4b3c019398c6ad7e3ee4e0d90f6b4d56ef4466c3d8e58e9bf`——**与 v0.5.4 / 0.5.5 / v0.5.6 逐字相同**（覆盖安装成立） |
| 包信息（aapt） | `com.ailearningos.app`、versionCode 23、versionName 0.6.0、minSdk 26、targetSdk 36 |

## 2. 分发与现网指向

- `publish_to_ndtool.py --tag v0.6.0`：本地重算 sha256 与 manifest 比对 → scp → VPS 端复算，两端一致；
  `https://ndtool.cn/android/ai-learning-os-0.6.0-release-signed.apk` 匿名 200（10,111,725 字节）。
- pin 五键（`AIOS_LATEST_ANDROID_VERSION/_VERSION_CODE/_DOWNLOAD_URL/_DOWNLOAD_URL_FALLBACK/_SHA256`）
  已更新（改前备份 `artifacts/ops/android-v0.6.0-latest-app/20261207-223842/`，gitignored）；
  `up -d … api` 一次（22:39:03–22:39:04 +08:00，约 1 秒，镜像仍是 `aios/api:m29-production-v1`，
  `/api/v1/version` 仍是 `85c3a26`）后，本机与公网 `/api/v1/meta/latest-app` 都是 0.6.0 / 23；
  公网 `download-manifest.json` 同步为 0.6.0 / 23、sha256 一致；`/health` 200。
- 回退地址仍指 GitHub Release（AtomGit 镜像等令牌补传后再换回）。
- drift-watch：锚点同步到 m29（PR #566，证据 §12）后 **pass=28 fail=0（drift=false）**。

## 3. 真机门禁（这次没有缺）

`tools/android_release/public_device_smoke.py`，报告 `.verify/android-public-smoke-v060/report.json`：

- 设备：Huawei MGA-AL00（物理机，Android 10 / API 29），manifest 取自 `https://ndtool.cn/aios/download-manifest.json`；
- 安装：0.5.6 → **0.6.0 / 23**（覆盖安装，签名身份可用）；安装包 v2+v3 双签、sha256 与资产一致、
  aapt 与 manifest 一致（debug 证书 false）；
- 启动稳定（3/3 采样进程与窗口都在）；logcat：本包 **0 crash、0 ANR、0 FATAL**；
- 公网 API：`/health` ok、auth enabled；**status=passed，0 failures**（`public_ready=false` 是对
  预生产标识的有意保留，不是失败）。

门禁后在真机上对正式包的补充确认：首页即新版「我的学习」（纸底实测 `#f0e5cd`、卡片 `#faf4e5`，
与令牌 `#f3e9d2` / `#fbf5e6` 同一色系）；「应用更新 → 检查更新」如实回答「已是最新版本（0.6.0）。」

## 4. 这个版本里有什么

- **学习优先改版**：纸墨主题（浅色宣纸 + values-night 墨夜）、首页=我的学习（我的课程置顶、
  搜索框、新建课程入口、语音陪练续听卡）、课程页章节翻页 + 本机进度、工作台（今日任务/薄弱概念/
  可练试卷/新学推荐）、考试并入工作台、语音不再单独占 tab。
- **AI 讲师**：整门课程逐章朗读；前台服务（mediaPlayback + wake lock + MediaSession）后台续播、
  通知栏三键、系统媒体键、耳机拔出即停；朗读入口覆盖试卷/题目/章节；讲稿来源如实说明。
- **顺手修复**：冷启动首个请求不带 token 的 401 竞态、未登录露出服务端内部报错、离开页面麦克风不归还、
  生成课程后不回首页、语音陪练页「开始读题」在小屏折叠线以下等（完整清单与验证见
  `docs/evidence/app-redesign-2026-12/README.md`）。
- **正式包默认服务器地址** `https://ndtool.cn/aios/`（单常量，可回退）——全新安装开箱即用。

## 5. 没有做的

- 扬声器里声音的最终以人耳为准（用户确认）。
- AtomGit 国内镜像（等令牌；回退地址暂指 GitHub）。
- 讲稿的 LLM 路径没有在现网实测（验证账号在生产没有课程试卷，不在生产库造数据）；依据是路由级测试、
  真机对一次性实例的全流程验证，以及现网讲稿路由的注册确认（无凭据 401）。
