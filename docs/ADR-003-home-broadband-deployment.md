# ADR-003: 本地宽带下的部署——保持 VPS 边缘 + frp 入口，修 WSL 实例关停，升级栈内而非入口

## 决策

1. 公网入口**保持**现状（VPS Nginx + frp WSS 隧道 + `/aios` 路径 ingress），不改为家庭
   宽带直接暴露。
2. 修复使本机语音栈长期离线的根因：WSL 实例空闲关停（`.wslconfig` 根因配置 + 常驻保活
   兜底，见下）。
3. 把「更快」的投资放在栈内（流式 TTS、WSL 保活），而不是换入口。

## 事实（2026-12-02 本机实测）

| 项 | 值 |
|---|---|
| 出口 | 深圳 / 广东，AS9808 中国移动 |
| 路由器外网地址 | 私有 `192.168.x.x` → **两级 NAT**（路由器在运营商 NAT 之后） |
| 公网 IPv4 | `223.73.x.x`（动态） |
| 全球 IPv6 | 本机无；无 IPv6 路由（只有 Tailscale 的 ULA） |
| 公网路径（本机 → 广州 VPS → frp → 本机 API） | TTFB 均值 **79 ms**、最大 112 ms（6 次） |
| VPS | 华为云广州（同省） |
| 默认路由 | WLAN（192.168.5.1）与以太网（192.168.1.1）度量相同，上网走 WLAN |

10 月证据（m14-203：公网 TTFB p95 5.8 s）是旧网络下测得；切到本地宽带后入口路径已不慢。

## 原因

1. **直接暴露目前不可行也不划算。** 两级 NAT + 无 IPv6 → 没有可达的入站地址。即便在路由器
   开启 IPv6 或申请到公网 IPv4：
2. **法规**：在境内（含家庭宽带）以域名或 IP 提供网站须履行 ICP 备案（《非经营性互联网
   信息服务备案管理办法》第五条，适用于「利用互联网域名访问的网站或者利用仅能通过互联网
   IP 地址访问的网站」；第二十二条：责令改正并处一万元罚款，拒不改正关闭网站）；公安备案
   30 日内。现行 VPS 入口的备案状态是维护者的事实，仓库内无备案号记录。
3. **收益已经拿到。** 入口延迟 79 ms 已低于一次 TTS 首包（1.3–1.65 s）的一个零头；
   真正的延迟在栈内。
4. **Web 端构建期绑定了公网 origin**（`NEXT_PUBLIC_BASE_PATH`、`AIOS_PUBLIC_API_BASE_URL`），
   换入口要重建镜像并重做自愈链（5 个计划任务 + 看护）。

## WSL 实例关停：根因与两层修复

WSL 3.0.5 的 `general.instanceIdleTimeout` 默认 **15 s**（源码 `src/windows/common/
WslCoreConfig.h`），只跑 systemd 服务的 Ubuntu 实例被判为空闲并关停；两个语音服务加载要
5.6 分钟，永远加载不完。`.wslconfig` 原有的 `vmIdleTimeout=-1` 只管虚拟机。

| 层 | 状态 |
|---|---|
| 根因配置：`.wslconfig` 增 `[general] instanceIdleTimeout=2147483647`（int32 上限 ≈ 24.8 天，不用 -1 哨兵值） | 已写入（原文件备份为 `.wslconfig.bak-20261202-aios`）；**需 WSL 重启生效**——重启会连带重启 Docker 引擎（生产栈），留待维护窗口 |
| 兜底：常驻 `wsl.exe -d Ubuntu --exec sleep infinity` 附着实例 | 本会话已挂（进程 45872/42116），实测保活；重启后由计划任务 `AIOS-WSL-KeepAlive`（每 5 分钟幂等 ensure）接管 |
| 工具 | `tools/voice/wsl_keepalive.py`（status/start/check/install/uninstall；install/uninstall 需确认短语）、`tools/voice/run_wsl_keepalive_silent.vbs`。注册走任务 XML + `schtasks /Create /XML`——本机实证 PowerShell 的 `Register-ScheduledTask` 生成不出「无限期重复」（`[TimeSpan]::MaxValue`/`Zero` 都是非法 XML，省略则只重复 10 分钟），故移除原 PowerShell 注册脚本（register_wsl_keepalive_task.ps1） |

计划任务的注册须从**主检出**执行（任务里的脚本路径取自注册位置），属于部署步骤，见
`docs/evidence/voice-upgrade-2026-12/README.md`。

## 评估过但不做 / 留作建议

- **frp 传输改 KCP/QUIC**：官方文档称可降 30–40% 延迟，但需要在 VPS 防火墙开 UDP 端口；
  当前隧道延迟已 ~60 ms，收益小，留作建议。
- **compose 钉 LiveKit 镜像**：当前运行 `livekit/livekit-server:latest`（digest
  `sha256:e37d68f172556d02aa77968b9fc55ef481468c0315fa38e4fa6c56ce72e3a815`）。镜像引用被
  `tools/ops/production_restore_preflight.py` 等运维工具精确匹配，应走既有的镜像采纳流程
  （同 M14-13 MinIO），不在本 PR 顺手改。**已另行落实**：compose 改为 digest 引用，预检锚点与
  契约测试同步（见 CHANGELOG「compose 固定 LiveKit 镜像摘要」）。
- **compose 日志轮转 / 资源限额**：当前两者皆无；日志轮转低风险，但 compose 被 12+ 个契约
  测试钉住，建议单独 PR。**日志轮转已另行落实**（七服务 `20m × 5`）；资源限额仍未做。
- **IPv6 入站**（路由器开启 IPv6 + 放行 LiveKit UDP 段）：技术上可绕开 IPv4 CGNAT，但同样
  落入境内托管与备案义务，且家宽 80/443 入站是否被过滤无一手来源——仅在维护者决定走
  备案路线后评估。
