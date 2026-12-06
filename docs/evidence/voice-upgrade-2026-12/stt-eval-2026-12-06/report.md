| 条件 / 引擎 | 计分句数 | 整段 CER | 句均 CER | 全对 | p50 | p90 | max | RTF 中位 |
|---|---|---|---|---|---|---|---|---|
| synthetic-clean/sensevoice-cpu | 25/25 | 0.0267 | 0.0204 | 18 | 136 | 171 | 198 | 0.037 |
| synthetic-clean/funasr-nano-gpu | 25/25 | 0.0240 | 0.0186 | 19 | 366 | 713 | 858 | 0.124 |
| synthetic-degraded/sensevoice-cpu | 25/25 | 0.0480 | 0.043 | 17 | 131 | 154 | 176 | 0.034 |
| synthetic-degraded/funasr-nano-gpu | 25/25 | 0.0400 | 0.0366 | 18 | 415 | 629 | 739 | 0.13 |
| real/sensevoice-cpu | 1/3 | 0.0000 | 0.0 | 1 | 121 | 147 | 147 | 0.045 |
| real/funasr-nano-gpu | 1/3 | 0.0000 | 0.0 | 1 | 303 | 362 | 362 | 0.11 |

## 各引擎结果不同（或有误）的样本

- **synthetic-clean 02**（short，2.36s）参考：先复习，再看错因报告。
  - sensevoice-cpu（sensevoice）: '先复习再看错音报告'（98.5 ms，CER 0.1111）
  - funasr-nano-gpu（fun-asr-nano）: '先复习再看错音报告。'（307.9 ms，CER 0.1111）
- **synthetic-degraded 02**（short，2.36s）参考：先复习，再看错因报告。
  - sensevoice-cpu（sensevoice）: '全复习再看扩音报告'（99.0 ms，CER 0.3333）
  - funasr-nano-gpu（fun-asr-nano）: '全复习再看扩音报告。'（266.9 ms，CER 0.3333）
- **synthetic-clean 06**（sentence，5.68s）参考：说出学习目标即可定制专属课程，练完看错因报告。
  - sensevoice-cpu（sensevoice）: '说出学习目标即可定制专属课程练完看错音报告'（171.3 ms，CER 0.0476）
  - funasr-nano-gpu（fun-asr-nano）: '说出学习目标即可定制专属课程，练完看错音报告。'（753.6 ms，CER 0.0476）
- **synthetic-degraded 06**（sentence，5.68s）参考：说出学习目标即可定制专属课程，练完看错因报告。
  - sensevoice-cpu（sensevoice）: '说出学习目标即可定制专属课程练完看错音报告'（154.2 ms，CER 0.0476）
  - funasr-nano-gpu（fun-asr-nano）: '说出学习目标即可定制专属课程，练完看错音报告。'（512.0 ms，CER 0.0476）
- **synthetic-clean 11**（sentence，3.92s）参考：连接服务器之后，在设置页面注册或登录账号。
  - sensevoice-cpu（sensevoice）: '连接服务器之后再设置页面注册或登录账号'（129.7 ms，CER 0.0526）
  - funasr-nano-gpu（fun-asr-nano）: '连接服务器之后，再设置页面注册或登录账号。'（514.0 ms，CER 0.0526）
- **synthetic-degraded 11**（sentence，3.92s）参考：连接服务器之后，在设置页面注册或登录账号。
  - sensevoice-cpu（sensevoice）: '连接服务器之后再设置页面注册或登录账号'（130.7 ms，CER 0.0526）
  - funasr-nano-gpu（fun-asr-nano）: '连接服务器之后，再设置页面注册或登录账号。'（527.6 ms，CER 0.0526）
- **synthetic-clean 12**（sentence，4.68s）参考：练完看错因报告，哪里不会就点开看讲解。
  - sensevoice-cpu（sensevoice）: '练完看错音报告哪里不会就点开看讲解'（141.5 ms，CER 0.0588）
  - funasr-nano-gpu（fun-asr-nano）: '练完看错音报告，哪里不会就点开看讲解。'（713.4 ms，CER 0.0588）
- **synthetic-degraded 12**（sentence，4.68s）参考：练完看错因报告，哪里不会就点开看讲解。
  - sensevoice-cpu（sensevoice）: '练完看错音报告哪里不会就点开看讲解'（147.3 ms，CER 0.0588）
  - funasr-nano-gpu（fun-asr-nano）: '练完看错音报告，哪里不会就点开看讲解。'（601.4 ms，CER 0.0588）
- **synthetic-clean 20**（mixed，4.68s）参考：更新Kotlin到2.4.21版本之后重新构建APK。
  - sensevoice-cpu（sensevoice）: '更新 cotton 到二四点二一版本之后重新构建 a p k'（156.3 ms，CER 0.1538）
  - funasr-nano-gpu（fun-asr-nano）: '更新coton到24.21版本之后，重新构建APK。'（602.2 ms，CER 0.1538）
- **synthetic-degraded 20**（mixed，4.68s）参考：更新Kotlin到2.4.21版本之后重新构建APK。
  - sensevoice-cpu（sensevoice）: '更新 cotton 到二四点二一版本之后重新构建 a p k'（153.9 ms，CER 0.1538）
  - funasr-nano-gpu（fun-asr-nano）: '更新coton到24.21版本之后，重新构建APK。'（728.7 ms，CER 0.1538）
- **synthetic-degraded 22**（mixed，3.36s）参考：TTS的首包延迟是2.13秒。
  - sensevoice-cpu（sensevoice）: 'p p s 的首包延迟十二点一三秒'（129.8 ms，CER 0.2143）
  - funasr-nano-gpu（fun-asr-nano）: 'T P S的首包延迟十二点一三秒。'（628.6 ms，CER 0.1429）
- **synthetic-clean 23**（mixed，4.28s）参考：这个bug只在iOS上出现，Android没问题。
  - sensevoice-cpu（sensevoice）: '这个 bug 只在 i o s 上出现 android的没问题'（189.3 ms，CER 0.0435）
  - funasr-nano-gpu（fun-asr-nano）: '这个bug只在iOS上出现，Android没问题。'（440.1 ms，CER 0.0）
- **synthetic-degraded 23**（mixed，4.28s）参考：这个bug只在iOS上出现，Android没问题。
  - sensevoice-cpu（sensevoice）: '这个 bug 只在 i o s 上出现安roid的没问题'（175.6 ms，CER 0.1739）
  - funasr-nano-gpu（fun-asr-nano）: '这个bug只在iOS上出现，Android没问题。'（315.5 ms，CER 0.0）
- **synthetic-clean 24**（mixed，4.2s）参考：我先看一下README，再运行npm install。
  - sensevoice-cpu（sensevoice）: '我先看一下 read me 在运行 n p m install'（132.6 ms，CER 0.0417）
  - funasr-nano-gpu（fun-asr-nano）: '我先看一下read me在运行n p m install。'（351.3 ms，CER 0.0417）
- **synthetic-degraded 24**（mixed，4.2s）参考：我先看一下README，再运行npm install。
  - sensevoice-cpu（sensevoice）: '我先看一下 read me 在运行 n p m install'（142.2 ms，CER 0.0417）
  - funasr-nano-gpu（fun-asr-nano）: '我先看一下redmi在运行n p m install。'（385.1 ms，CER 0.125）
- **real sensevoice-zh**（real，5.62s）参考：None
  - sensevoice-cpu（sensevoice）: '开饭时间早上九点至下午五点'（147.0 ms，CER None）
  - funasr-nano-gpu（fun-asr-nano）: '开饭时间早上九点至下午五点。'（302.7 ms，CER None）
- **real m14-65**（real，2.69s）参考：None
  - sensevoice-cpu（sensevoice）: '人工智能学习系统'（120.8 ms，CER None）
  - funasr-nano-gpu（fun-asr-nano）: '人工智能学习系统。'（362.3 ms，CER None）

## funasr-nano-gpu 连续识别时，生产 TTS 的流式首包延迟

- ASR 空闲时：[2267, 2348, 1846, 1852, 1774] ms（中位 1852）
- ASR 连续识别时：[2071, 2364, 2631, 2323, 2456] ms（中位 2364）
