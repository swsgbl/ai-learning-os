# v0.6.2 发版：教材由服务端入库 + 定制课程随时可改 + 搜教材显示版本（2026-12-09）

针对用户反馈「我在手机端下载不了」「这些你都没有验证过吗」：教材改由服务器先入库，手机再从我们自己的
服务器取回、离线打开；同名的教材靠「版本-出版社」区分；定制课程随时可改。服务端部分已随
`m31-production-v1` 上线（证据见 `docs/evidence/textbook-mirror-course-manage-2026-12/README.md`）。

## 0. 为什么没有 0.6.1

0.6.1（versionCode 24）走完了发版流程的前半段：发布 PR #572 六项检查全绿后合并（main `23c1a614`），
附注标签 `v0.6.1`，签名工作流第一次因为 Maven Central 限流（HTTP 429）失败、重跑成功，
GitHub Release 474160011（pre-release）；本机复核 sha256 / 签名证书 / 包信息与 manifest 一致。

**但它没有发布到国内通道，也从未被现网「最新版本」指向**：上传之前做真机对生产验证，发现搜索结果行在
「存到本机」阶段约 55 秒没有进度（服务端 20 秒内入库，手机从公网取回 20 MB 要走一分钟）。
修掉它要改 App（#575）。为免同一晚两次切换现网指向、两次打断整批预取，改为发 0.6.2。
0.6.1 只留在 GitHub 上。

## 1. 构建与签名

| | |
|---|---|
| 发布 PR | #576 `release(android): v0.6.2（versionCode 25）`，六项检查全绿后合并，main `c49f0230` |
| 标签 | `v0.6.2`（附注标签）→ `c49f0230` |
| 版本 | versionCode 24 → 25 · versionName 0.6.1 → 0.6.2 |
| 工作流 | `.github/workflows/release-android.yml`，run 48141670103「Build + verify + publish APK」成功（第一次就过，03:29:58） |
| GitHub Release | id 474230027（按工作流惯例标为 pre-release） |
| 资产 | `ai-learning-os-0.6.2-release-signed.apk`（10,194,149 字节）、`manifest.json`（714 字节） |
| sha256 | `1b9fb0b74e10a3506fdb2644105a0bccc554c7a463922d4da68024971645c6ae`（本机重算 = manifest = GitHub 资产 digest） |
| 签名（apksigner，本机复算） | v2 true、v3 true、v1 false（与 0.5.4–0.6.1 一致） |
| 签名证书 SHA-256 | `b583ed9e75840ff4b3c019398c6ad7e3ee4e0d90f6b4d56ef4466c3d8e58e9bf`——与 v0.5.4 / 0.5.5 / v0.5.6 / v0.6.0 逐字相同（覆盖安装成立） |
| 包信息（aapt2） | `com.ailearningos.app`、versionCode 25、versionName 0.6.2、minSdk 26、targetSdk 36 |
| `verify_artifact.py`（本机重跑） | `verified`，failures 空 |

## 2. 分发与现网指向

- `publish_to_ndtool.py --tag v0.6.2`（03:32:25）：本地重算 sha256 与 manifest 比对 → scp → VPS 端复算，两端一致；
  `https://ndtool.cn/android/ai-learning-os-0.6.2-release-signed.apk` 匿名 200（10,194,149 字节，
  `application/vnd.android.package-archive`）。
- 公网 `download-manifest.json` 同步为 0.6.2 / 25、sha256 一致。
- 上传之前在模拟器上把这个正式包预检过（**不是真机门禁**）：原地覆盖 0.6.1 → 0.6.2（首次安装时间不变）、
  启动无 FATAL、对生产显示的就是新版结果行（「已在我的教材 · 存到本机」）。
- **现网「最新版本」（pin 五键）在真机门禁通过之后才切**（与 0.6.0「先切后门禁」有意不同的顺序）：
  10:10 由 0.6.0 / 23 切到 0.6.2 / 25，本机与公网 `/api/v1/meta/latest-app` 一致（细节见 §3）。
- 03:32–10:10 这段时间，Web 下载页给新用户的是 0.6.2，已安装 0.6.0 的用户没有收到更新提示。

## 3. 真机门禁与现网切换

**已执行，通过**（10:06）。03:32 上传完、准备跑门禁时，手机已经从 USB 上掉线（`adb devices` 里只剩模拟器）；
第一次调用在参数校验处就被拦下——`--output` 要带 `.verify/` 前缀——没有碰手机。之后挂了一个后台流程等手机，
直到 10:05:59 用户重新接上才跑。这一段时间现网「最新版本」一直是 0.6.0 / 23。

顺序（没有换）：

1. **先删测试包**（用户的要求）：`com.ailearningos.app.debug`（0.5.5）卸载成功。
2. **真机门禁**（`tools/android_release/public_device_smoke.py`，10:05:59–10:06:22，exit 0，`status=passed`，failures 空）：
   - 产物：从公网 `download-manifest.json` 指向的地址下载，10,194,149 字节，sha256 `1b9fb0b7…1645c6ae` 与 manifest 一致；
     apksigner `pass`，v2+v3，非调试证书；aapt2 包信息 `com.ailearningos.app` / 25 / 0.6.2。
   - 设备：HUAWEI MGA-AL00，Android 10，物理机。
   - 安装：**原地覆盖** 0.6.0 → 0.6.2——`firstInstallTime` 仍是 2026-10-22 20:49:06，`lastUpdateTime` 2026-12-09 10:06:07。
   - 启动：3 次采样进程与窗口都在。logcat（3790 行）：FATAL EXCEPTION 0、本应用崩溃 0、ANR 0
     （报告里的 `androidruntime_crash_count=5` 是带 `AndroidRuntime` 字样的行数，这 5 行全是门禁自己跑
     uiautomator 的启动 / 关闭日志，不是崩溃）。
   - 公网接口：`/health` ok、登录状态接口 200。
   - 报告自带边界 `public_ready=false`，写明「单次冒烟不等于生产就绪」——现网指向是下面单独切的。
   - 证据目录 `.verify/android-public-smoke-v062/`（report.json / report.md、APK、logcat、截图、窗口布局；本机，不入库）。
3. **切现网「最新版本」**：门禁通过后，pin 五键 0.6.0 / 23 → 0.6.2 / 25；正好 api 要上 `m32-production-v1`，
   合并成一次 `up -d --no-build api`（10:10:25–10:10:41）。改前备份到
   `artifacts/ops/m32-production-cutover/20261209-100947/`（gitignored）；env 文件里恰好 6 行变了（镜像标签 1 行 + 版本 5 行）。
   这次重启没有打断任何东西：整批预取 08:19 已做完，导入任务没有进行中的。
4. **核对**：本机与公网 `/health` 200、`/api/v1/meta/latest-app` = 0.6.2 / 25（sha256、两个下载地址都对）；
   真机上正式包「我的 → 应用更新 → 检查更新」→「已是最新版本（0.6.2）」（手机走 Wi-Fi，经公网入口）。
5. **删 `.qa` 测试包**：卸载成功。手机上现在只有 `com.ailearningos.app` 一个包。

为什么不先切现网指向：正式包一旦装上就不能原地降级（versionCode 25 → 23 要卸载重装、数据会丢），
所以正式包在这台手机上启动过之前不把它推给用户；这是与 0.6.0「先切后门禁」有意不同的顺序。

## 4. 这个版本里有什么

- **教材由服务端入库**：点「导入」后服务器把书下载进共享缓存（整站一本书只下一次；管理员可整批预取），
  手机再「存到本机」（流式下载 + sha256 校验 + 断点续传），之后离线也能打开。
- **搜教材显示版本-出版社**：同名的教材有七八个版本（人教版、北师大版、苏教版…），书名下面单独一行加重显示。
- **搜索结果行从头到尾都有进度**（#575）：服务器入库中 x / y MB → 正在存到本机 x% → 已存到本机；
  在别的设备上导入过的书，结果行里直接「存到本机」。
- **定制课程随时可改**：课程页右上角「管理课程」——改名 / 手改一章 / 加深 / 续写 / 按要求优化，
  整单生效，失败时课程原样不动并如实说明原因。
- **入口收回子菜单**：工作台的功能菜单里才有「教材工作台」等入口，不占首页。

## 5. 没有做的 / 没有验证到的

- 服务端上线时（`m31`）真实模型的改稿质量没有验证（用的是本地桩，走的同一条网关路径）。之后对着生产的真实模型
  验了加深 / 续写 / 优化，发现并修掉两个问题（标题带章号、加深过头；#581，api `m32-production-v1`）；
  课程首次生成也对过（16 次都跑通），顺手修掉解析里三处会回 500 的边界（#583，api `m33-production-v1`）。
- 手机从公网取回只有约 0.4–0.5 MB/s（api 在家里的机器上，字节经 VPS ↔ 家机隧道）；
  50 MB 的书在手机上要两分钟，进度条让等待看得见，但不会让它变短。把入库后的教材缓存在 VPS 上是后续事项。
- AtomGit 国内镜像（等令牌；回退地址暂指 GitHub）。
- 扬声器里声音的最终以人耳为准。
