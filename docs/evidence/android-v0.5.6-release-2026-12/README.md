# v0.5.6 发版：签名、分发、现网指向与虚拟机验证（2026-12-07）

v0.5.5 发布后用户在手机上实测「语音的输入输出还不能用」。查明不是发版回归，是三个叠加的问题
（#560，记录在 `voice-written-answer-2026-12`）：练习卷全是论述题而语音不支持书面作答、麦克风授权标志丢失、
学习页重复草稿 500。服务端部分已随 `m28-production-v1` 上线，这次是把 App 部分发出去。

## 1. 构建与签名

| | |
|---|---|
| 发布 PR | #562 `release(android): v0.5.6（versionCode 22）`，六项必需检查全绿后合并，main `166bf80f` |
| 标签 | `v0.5.6`（附注标签）→ `166bf80f` |
| 版本 | versionCode 21 → 22 · versionName 0.5.5 → 0.5.6 |
| 工作流 | `.github/workflows/release-android.yml`，run 47799116233，「Build + verify + publish APK」成功（18:20–18:23 CST） |
| GitHub Release | id 472121303（按工作流惯例标为 pre-release） |
| 资产 | `ai-learning-os-0.5.6-release-signed.apk`（8,409,137 字节）、`manifest.json`（713 字节，`aios-download-manifest/1`） |
| sha256 | `b3e84766810808cd7de15907796ae95755b9bc0c214bfa578e36081a4adfd569` |
| 签名（apksigner） | v2 true、v3 true、v1 false（与 0.5.5 一致） |
| 签名证书 SHA-256 | `b583ed9e75840ff4b3c019398c6ad7e3ee4e0d90f6b4d56ef4466c3d8e58e9bf`——**与 v0.5.4 / v0.5.5 逐字相同**（覆盖安装成立） |
| 包信息（aapt） | `com.ailearningos.app`、versionCode 22、versionName 0.5.6、minSdk 26、targetSdk 36 |

## 2. 分发与现网指向

- `publish_to_ndtool.py --tag v0.5.6`：gh 下载资产 → 本地重算 sha256 与 manifest 比对 → scp 到 VPS → VPS 端复算 sha256，
  两端一致。`https://ndtool.cn/android/ai-learning-os-0.5.6-release-signed.apk` 匿名可下载
  （200，`Content-Length: 8409137`）。
- 公网清单 `https://ndtool.cn/aios/download-manifest.json` → 0.5.6 / 22，sha256 与资产一致。
- 现网 pin 文件的 `AIOS_LATEST_ANDROID_VERSION` / `_VERSION_CODE` / `_DOWNLOAD_URL` / `_DOWNLOAD_URL_FALLBACK` /
  `_SHA256` 五个键已更新（改前备份在 `artifacts/ops/android-v0.5.6-latest-app/20261207-183327/`，gitignored），
  `up -d … api` 一次（18:33:42 CST，中断约 4 秒，镜像仍是 `aios/api:m28-production-v1`，`/api/v1/version` 仍是 `5740d1b`）后，
  本机与公网的 `/api/v1/meta/latest-app` 都是 0.5.6 / 22。
- 之后跑一次 drift-watch：pass=28 fail=0，drift=false。
- **回退地址这次改指 GitHub**：0.5.5 的 `_DOWNLOAD_URL_FALLBACK` 按既定布局指向 AtomGit，但 AtomGit 上的资产一直没传上去，
  那个地址是 404。0.5.6 的回退地址指向 GitHub Release 的同一份资产（匿名 302 → 200，8,409,137 字节），
  至少是一个真能下载的地址。AtomGit 的国内镜像补上之后，再把回退地址换回去。

## 3. 虚拟机验证（不是真机门禁）

`tools/android_release/public_device_smoke.py` 按设计拒绝模拟器——它是「一个产物在一台真机上」的门禁，没有绕过。
手机没有连接（`adb devices` 只有 `emulator-5554`），所以另用在电脑的虚拟机上按同样的步骤手工验证，如实标注为模拟器：

`Medium_Phone`（x86_64，Android 16 / API 36，1080×2400，Google Play 镜像），上面装着正式包 0.5.5。

| 步骤 | 结果 |
|---|---|
| 0.5.5 → 设置 → 应用更新 → 检查更新 | 「发现新版本 0.5.6。」 |
| → 后台下载并安装 | 「新版本已下载校验完成，点击后系统将确认安装」（应用内按 sha256 校验） |
| → 重启更新 → 系统安装器「Update this app?」→ Update | 「App updated」；versionCode 22 / versionName 0.5.6 |
| 装上去的包 | `pm path` 拉回来重算 sha256 = `b3e84766…fd569`，与 Release 资产逐字节相同 |
| 更新后 | 服务器地址保留（应用更新检查与 API 状态都能连到现网）；启动后 crash 缓冲区 0 条 `FATAL EXCEPTION`、0 次 ANR、0 条序列化异常 |
| 0.5.6 上再点检查更新 | 「已是最新版本（0.5.6）。」 |
| 设置 → API 状态 | 「服务（/health）正常」 |

Play Protect 弹窗选的是「Install without scanning」（不上传；它是正文里的一个链接，不在按钮里）。

## 4. 这次版本里修了什么、验证到哪一步

- **书面作答**（#560 的 App 部分）：没有选项的题可以「录音作答」（转写先作为草稿，确认后提交）或直接输入文字；
  麦克风授权标志记在 ViewModel 上，不再因为会话还在加载而丢失；识别为空时如实提示「没有听清」。
- 这些行为的依据是 Android JVM 单测（438 个全过，`VoiceViewModelTest` 49 个）与一次性 API 上的模拟器流程
  （`voice-written-answer-2026-12`）。**没有做的**：真机上的麦克风、扬声器出来的声音、在登录状态下用正式包对现网再走一遍
  （那要在生产库里给测试账号生成课程）。

## 5. 顺带看到的两件事（没有在这次改）

- 正式包 0.5.5 / 0.5.6 的「API 状态」页在未登录时，健康一行旁边露出了服务端的原始报错 `Missing bearer token`。
  不影响功能（健康检查本身是「正常」），是不该给用户看的内部信息；改版的「我的」页一并处理。
- 全新安装的正式包仍然不带服务器地址（0.5.5 记录里提过）。改版分支给正式包加了默认地址 `https://ndtool.cn/aios/`
  （单个常量，可回退），随 0.6.0 发布。

## 6. 后补：真机门禁已通过（2026-12-07）

手机连上 USB 调试后补跑了公开发布门禁（`.verify/android-public-smoke-v056`）：

- 设备：Huawei MGA-AL00（物理机，Android 10 / API 29），manifest 取自 `https://ndtool.cn/aios/download-manifest.json`；
- 安装包：v2+v3 双签名，`versionCode 22`（0.5.6）；
- 启动稳定、`/health` 正常、报告 **0 failures**（`public_ready=false` 是门禁工具对预生产标识的有意保留，不是失败）。
