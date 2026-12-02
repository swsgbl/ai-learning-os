# ASR 冷启动修复 —— 模型要等首个请求才加载（2026-12-03）

## 1. 现象

WSL 重启后，App 里第一次语音识别要等十几秒，之后恢复正常。最初以为是「闲置后冷启动」，
并在 12-02 23:05 复现：`request 1: wall=14.83s cpu=10.12s`，`request 2: 0.25s`，`request 3: 0.14s`。

## 2. 根因（journal 给出的直接证据）

`journalctl -u aios-funasr`：

```text
17:35:57 systemd[1]: Started aios-funasr.service            ← WSL 开机，服务启动
17:41:10 funasr-server[536]: Loading Fun-ASR-Nano vLLM engine...
17:41:31 funasr-server[536]: vLLM failed (No module named 'vllm'), falling back to AutoModel for fun-asr-nano
17:42:10 funasr-server[536]: Fallback AutoModel loaded for fun-asr-nano ...
17:42:10 funasr-server[536]: Uvicorn running on http://0.0.0.0:8010
23:05:30 funasr-server[536]: Loading fallback model 'sensevoice' with model=iic/SenseVoiceSmall   ← 第一个请求才加载
23:05:45 funasr-server[536]: POST /v1/audio/transcriptions 200 OK                                ← 15 s 后才返回
```

- 服务 17:35:57 启动，到 23:05:30 之间**没有加载 sensevoice**。「闲置 5.5 小时」其实是
  「进程启动后还没来过请求」——闲置阈值实验因此失去了前提（停止前拿到的一个数据点也印证：
  模型已加载时闲置 5 分钟后 ASR 仍只要 0.31 s）。
- 单元文件 `/etc/systemd/system/aios-funasr.service`（10 月手写，仓库无副本）用缺省参数启动：
  `funasr-server --host 0.0.0.0 --port 8010`。缺省 `--device cuda --model auto`，而 `auto` 在
  cuda 设备上预加载的是 **Fun-ASR-Nano**：
  - venv 里的 torch 是 `2.14.0+cpu`，根本没有 CUDA，`/health` 却报 `device: cuda`；
  - vLLM 没装 → 退回 AutoModel 加载 Fun-ASR-Nano，常驻 **5.6 GB**，而主 API（`LocalFunAsrAsrProvider`，
    `model="sensevoice"`）从不调用它；
  - 真正用的 sensevoice 走 `_load_fallback` 的按需加载分支——**首个请求**才加载。
- 仓库里的 `tools/voice/bootstrap_funasr_wsl.sh` 一直是对的
  （`--model sensevoice --device cpu`，并有契约测试），但 systemd 单元没有经过它。
- 附带：stdout 进 journal 是块缓冲，启动横幅的时间戳比真实时刻晚了 2 小时 40 分（20:16:47），
  容易误导排查。

## 3. 修复

| 项 | 内容 |
|---|---|
| 单元入库 | `tools/voice/systemd/aios-funasr.service` / `aios-cosyvoice.service`（占位符 `@REPO_ROOT@` / `@SERVICE_USER@`），`install_systemd_units.sh` 渲染安装（幂等、覆盖前备份、不 restart） |
| 启动参数 | `--model sensevoice --device cpu`——sensevoice 在监听端口之前加载；不再加载 Fun-ASR-Nano |
| 启动预热 | `ExecStartPost=-/usr/bin/python3 …/funasr_warmup.py`：等 `/health` 200，用自带样本转写并核对文本 |
| 时限 | `TimeoutStartSec=20min` > 预热脚本等待时限 900 s（否则预热还没放弃，systemd 已先判启动超时并重启） |
| 日志 | `Environment=PYTHONUNBUFFERED=1` |

预热样本的选型有实测依据（`asr_warm_audio_probe.py`，进程 CPU 时间）：

| 输入（1.5–6.4 s） | wall | 进程 CPU | 结论 |
|---|---|---|---|
| 真实语音（6.4 s） | 0.15–0.21 s | 0.57–0.79 s | 走到 ASR 模型 |
| 纯静音（1.5 s） | 0.01 s | **0.02–0.05 s** | **只跑了 VAD，ASR 模型没执行**——拿静音预热等于没预热 |
| 调幅谐波（1.5 s） | 0.08 s | 0.31 s | VAD 当成语音，模型执行，但文本为空 |

所以用真实语音：`funasr_warmup_sample.wav` 是本机 CosyVoice（Fun-CosyVoice3-0.5B-2512）合成的
「预热完成。」，16 kHz 单声道 16-bit，1.76 s，56,398 B；生成时三次识别均为 `预热完成`。

## 4. 真机实测（2026-12-03 00:10，WSL Ubuntu，systemd）

预合并验证用的单元由模板渲染而来（venv 指向主检出的 artifacts，预热脚本指向分支 worktree）；
旧单元备份为 `aios-funasr.service.bak-20261203T001000`。

| | 旧单元（缺省参数） | 新单元 |
|---|---|---|
| 重启后**第一个真实请求**（6.4 s 语音） | **14.83 s**（模型此时才加载） | **0.228 s** |
| 稳态请求 | 0.14–0.25 s | 0.14–0.15 s |
| `/health` | `device: cuda`，`models_loaded: [fun-asr-nano, sensevoice]` | `device: cpu`，`models_loaded: ["sensevoice"]` |
| 进程 RSS | 5,597,208 kB | **2,068,108 kB**（少 3.5 GB） |
| 首次推理的一次性开销 | 落在用户头上 | 预热请求 1.07 s，启动期吃掉 |
| 启动横幅时间戳 | 晚 2 h 40 min | 准确 |

重启时间线（journal，新单元）：

```text
00:10:55 systemd[1]: Starting aios-funasr.service ...
00:10:56 python3[7443]: [funasr-warmup] waiting for http://127.0.0.1:8010/health (timeout 900s)
00:10:56 python3[7443]: [funasr-warmup] health unreachable (URLError); t+0s
00:12:15 funasr-server[7442]: Loading fallback model 'sensevoice' ...          ← import 用了 80 s
00:12:28 funasr-server[7442]: ║  Device: cpu   ║  Model:  sensevoice
00:12:29 funasr-server[7442]: Uvicorn running on http://0.0.0.0:8010
00:12:30 python3[7443]: [funasr-warmup] ready after 94.0s (device=cpu models_loaded=sensevoice)
00:12:31 python3[7443]: [funasr-warmup] ok: ready after 94.0s, warmup request 1.07s, text='预热完成'
00:12:31 systemd[1]: Started aios-funasr.service                                ← systemctl restart 返回，rc=0，96.7 s
```

systemd 侧确认：`TimeoutStartUSec=20min`；`ExecStartPost` 解析为 `ignore_errors=yes`；
重启期间 `ActiveState=activating SubState=start-post`；重启后 `NRestarts=0`。

主 API 同款 provider 的真实引擎冒烟（`tools/voice/smoke_local_voice.py`，样本 = 预热样本）：
`asr provider=local-funasr latency_ms=126 … '预热完成'`，`asr=PASS tts=PASS`。

## 5. 测试

- `services/api/tests/test_funasr_warmup.py`（29）：就绪 / 连接拒绝 / 503 / 超时 / 500 / 文本不符 /
  样本缺失 / CLI 拒绝；样本指纹与格式；**真实回环端到端**——假 funasr 服务端 503→503→200、校验
  multipart 里确有样本字节，且在 `HTTP_PROXY=http://127.0.0.1:9`（没人监听）的敌对环境下仍直连成功
  （对照组：同样环境下缺省 opener 会被代理劫持）。
- `services/api/tests/test_voice_systemd_units.py`（9）：模板启动参数与 bootstrap 一致、预热带 `-`
  前缀、`TimeoutStartSec` > 预热时限、只用已知占位符、安装脚本绝不 restart、dry-run 实跑渲染。
- 突变检查 14 项全部检出（把每一处修复单独拿掉，对应测试失败）。其中两项暴露并修掉了测试自身的
  弱点：去掉超时判定会让假时钟用例死循环（加了轮询上限）；零代理用例原先在导入**之后**才设置
  代理环境，对「改成读环境代理」不敏感（改为在敌对环境下重新加载模块）。

## 6. 仍未解决

- **到就绪的 97 s 里 80 s 是 import**：venv 在 `/mnt/d`（9p/drvfs）上，`.pyc` 齐全也不是重复编译，
  单纯是成千上万次小文件打开的往返——单独 `import torch` 就要 8.46 s（页缓存已热）。只影响服务
  启动/重启，不影响单个请求。要压下去需把 venv 放到 Linux 文件系统，属部署布局变更，未做。
- 冷启动（WSL 整机重启、页缓存全冷）的到就绪时间本轮未测：今天 17:35 那次旧单元是 6 分 13 s
  （import 约 5 分 13 s + Fun-ASR-Nano 加载 1 分钟）；新单元少加载一个模型，但没有重新实测冷启动。
- 8010/8011 两个服务都绑 `0.0.0.0`（主 API 容器经 `host.docker.internal` 访问需要）。WSL 是 NAT，
  局域网进不来；但 distro 里跑着 `tailscaled`（当前 Logged out）——若日后登录 tailnet，这两个
  无鉴权端点会直接暴露在 tailnet 上。未在本次改动范围内，提请留意。
