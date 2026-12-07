# v0.5.5 发版：签名、分发、现网指向与虚拟机验证（2026-12-07）

v0.5.4 发版后在真机（Huawei MGA-AL00 / Android 10）上测试语音陪练，发现并修了 App 侧的三个问题
（`android-voice-exam-closed-2026-12`），又查出并修了服务端的流式朗读噪音
（`tts-stream-noise-2026-12`）。这是随后的发版记录。

## 1. 构建与签名

| | |
|---|---|
| 标签 | `v0.5.5`（附注标签）→ main `a4dc1ba5`（#556 合并提交） |
| 版本 | versionCode 20 → 21 · versionName 0.5.4 → 0.5.5 |
| 工作流 | `.github/workflows/release-android.yml`，run 47748170877，「Build + verify + publish APK」成功（12:16–12:21 CST） |
| GitHub Release | id 471807541（按工作流惯例标为 pre-release） |
| 资产 | `ai-learning-os-0.5.5-release-signed.apk`（8,409,137 字节）、`manifest.json`（713 字节，`aios-download-manifest/1`） |
| sha256 | `3c5fc9c5a13600d1099ab5a0e9fa9b8fff048886ae1826a085116eed2af9ea94` |
| 签名（apksigner） | v2 true、v3 true、v1 false（与发布门禁一致） |
| 签名证书 SHA-256 | `b583ed9e75840ff4b3c019398c6ad7e3ee4e0d90f6b4d56ef4466c3d8e58e9bf`——**与 v0.5.4 的安装包逐字相同**（覆盖安装成立） |
| 包信息（aapt） | `com.ailearningos.app`、versionCode 21、versionName 0.5.5、minSdk 26、targetSdk 36 |

## 2. 分发与现网指向

- `publish_to_ndtool.py --tag v0.5.5`：gh 下载资产 → 本地重算 sha256 与 manifest 比对 → scp 到 VPS → VPS 端复算 sha256，
  两端一致。`https://ndtool.cn/android/ai-learning-os-0.5.5-release-signed.apk` 匿名可下载（206）。
- 公网清单 `https://ndtool.cn/aios/download-manifest.json` → 0.5.5 / 21。
- 现网 pin 文件的 `AIOS_LATEST_ANDROID_VERSION` / `_VERSION_CODE` / `_DOWNLOAD_URL` / `_DOWNLOAD_URL_FALLBACK` /
  `_SHA256` 五个键已更新（改前备份在 `artifacts/ops/android-v0.5.5-latest-app/<时间戳>/`，gitignored），
  `up -d … api` 一次（12:25:09–12:25:11）后，本机与公网的 `/api/v1/meta/latest-app` 都是 0.5.5 / 21，sha256 与清单一致。
- **回退通道还空着**：`_DOWNLOAD_URL_FALLBACK` 按既定布局指向 AtomGit 的 v0.5.5 Release，而 AtomGit 上的这份资产
  要靠 AtomGit 接口上传（12-04 用的是用户当时提供的令牌），这次还没有传——该地址在补上之前是 404。
  main 与标签 `v0.5.5` 已推到 AtomGit 镜像。

## 3. 虚拟机验证（不是真机门禁）

`tools/android_release/public_device_smoke.py` 按设计拒绝模拟器（`serial_emulator_rejected`）——它是「一个产物在一台真机上」
的门禁，没有绕过。手机当时已断开，所以另用在电脑的虚拟机上按同样的步骤手工验证，如实标注为模拟器：

`Medium_Phone`（x86_64，Android 16 / API 36.1，1080×2400，Google Play 镜像）。

| 步骤 | 结果 |
|---|---|
| 全新安装 0.5.4 | Success；versionCode 20；启动正常 |
| `adb install -r` 0.5.5（原地升级） | Success；versionCode 21 / 0.5.5；启动正常 |
| **应用内更新**：0.5.4 → 设置 → 应用更新 → 检查更新 | 「发现新版本 0.5.5。」 |
| → 后台下载并安装 | 约 8 秒后「新版本已下载校验完成」（应用内按 sha256 校验） |
| → 系统授权「安装未知应用」→ Update → 安装完成 | 「App updated」；versionCode 21 / 0.5.5 |
| 更新后 | 设置里的服务器地址保留；重新启动 0 次崩溃、0 次 ANR、0 条序列化异常 |
| 0.5.5 上再点检查更新 | 「已是最新版本（0.5.5）。」 |

两次启动后的 logcat：crash 缓冲区没有 `FATAL EXCEPTION`，没有本应用的 ANR，没有 `SerializationException` / `JsonDecodingException`。

顺带看到的两件事：

- **全新安装的正式包不带服务器地址**：设置页写着「尚未配置，将使用默认调试地址」，而发布构建只接受 https 地址——
  新用户得自己填（下载页有没有讲清楚，这次没有核对）。要不要给正式包一个默认的公网地址，是产品决定。
- 虚拟机里原先装着一个 9 月的 0.1.0，用的是另一把签名钥匙，系统拒绝覆盖安装
  （`INSTALL_FAILED_UPDATE_INCOMPATIBLE`）。先把它的安装包拉出来备份，再卸掉。与 0.5.4 → 0.5.5 无关（两者证书相同，见第 1 节）。
- 这台虚拟机是 Google Play 镜像，装旁路应用时弹「Play Protect 建议扫描」，选的是「Install without scanning」（不上传）。
  用户的华为手机没有 Google Play，不会遇到。

## 4. 没有做的

- **真机门禁**：`public_device_smoke.py` 要等手机重新连上再跑一次（0.5.4 的那次记录在 `.verify/android-public-smoke-v054/`）。
- **扬声器出来的声音**要靠人耳确认。
- 语音陪练的整套流程是在真机上用调试包 + 修复后的一次性 API 走通的（`android-voice-exam-closed-2026-12`）；
  没有在登录状态下用正式包对现网再走一遍——那要在生产库里给测试账号生成课程。
