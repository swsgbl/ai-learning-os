#!/usr/bin/env bash
# 在 WSL 内以 root 运行：渲染并安装本地语音服务的 systemd 单元（aios-funasr / aios-cosyvoice）。
#
# 为什么要入库（2026-12-02）：这两个单元此前是 10 月手写在 /etc/systemd/system 里的，仓库里
# 没有副本。aios-funasr 漏了 bootstrap_funasr_wsl.sh 的 `--model sensevoice --device cpu`，
# 以缺省 --model auto 起来：预加载的是没人调用的 Fun-ASR-Nano（常驻 ~5.6 GB），API 真正用的
# sensevoice 要等首个请求才加载——每次 WSL 重启后第一次识别都要等 ~15 s。模板入库后，启动
# 参数与 bootstrap 脚本由契约测试钉在一起（services/api/tests/test_voice_systemd_units.py）。
#
# 行为：把 tools/voice/systemd/<unit>.service 里的 @REPO_ROOT@ / @SERVICE_USER@ 换成实际值，
# 写入 /etc/systemd/system，daemon-reload + enable。幂等：内容相同则不写；不同则先把旧文件
# 备份为 <unit>.service.bak-<时间戳>。**不 restart 任何服务**——要立即生效请显式执行
#   systemctl restart aios-funasr      # 预热期间 is-active 显示 activating (post)，属正常
# 回滚：把 .bak-<时间戳> 拷回原名，systemctl daemon-reload，再 restart。
#
# 用法：
#   Windows 侧（仓库根；路径含空格整体加引号）：
#     wsl.exe -d Ubuntu -u root --exec bash "/mnt/d/AI Learning OS/<repo-dir>/tools/voice/install_systemd_units.sh" --user <NAME>
#   只看渲染结果（零写入、不需要 root / systemd）：
#     bash tools/voice/install_systemd_units.sh --dry-run --user hongfu
#
# 可选环境变量：
#   AIOS_SERVICE_USER      服务运行用户（等价于 --user；sudo 调用时缺省取 SUDO_USER）
#   AIOS_SYSTEMD_UNIT_DIR  安装目录（缺省 /etc/systemd/system；测试用）
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd -P)"
TEMPLATE_DIR="$REPO_ROOT/tools/voice/systemd"
UNIT_DIR="${AIOS_SYSTEMD_UNIT_DIR:-/etc/systemd/system}"
UNITS=(aios-funasr aios-cosyvoice)
SERVICE_USER="${AIOS_SERVICE_USER:-${SUDO_USER:-}}"
DRY_RUN=0

say() { printf '[install-systemd-units] %s\n' "$*"; }
fail() { printf '[install-systemd-units] FAIL: %s\n' "$*" >&2; exit 1; }

while [ $# -gt 0 ]; do
  case "$1" in
    --user) [ "$#" -ge 2 ] || fail "--user 需要参数"; SERVICE_USER="$2"; shift 2 ;;
    --dry-run) DRY_RUN=1; shift ;;
    -h|--help) sed -n '2,23p' "$0"; exit 0 ;;
    *) fail "未知参数：$1（可用：--user NAME、--dry-run）" ;;
  esac
done
[ -n "$SERVICE_USER" ] || fail "未指定服务运行用户：加 --user NAME（模型缓存 ~/.cache/modelscope 的属主必须与之一致）"
[ -d "$TEMPLATE_DIR" ] || fail "模板目录缺失：$TEMPLATE_DIR"
for unit in "${UNITS[@]}"; do
  [ -f "$TEMPLATE_DIR/$unit.service" ] || fail "模板缺失：$TEMPLATE_DIR/$unit.service"
done

# bash 5.2 起 patsub_replacement 缺省开启：${var//pat/rep} 的 rep 里 & 会被展开成匹配文本。
# 关掉它，让仓库路径/用户名按字面替换。
shopt -u patsub_replacement 2>/dev/null || true

# 渲染：逐行替换两个占位符；顺手去掉行尾 CR（Windows checkout 的模板也能用）。
render_unit() {
  local template="$1" line
  while IFS= read -r line || [ -n "$line" ]; do
    line="${line%$'\r'}"
    line="${line//@REPO_ROOT@/$REPO_ROOT}"
    line="${line//@SERVICE_USER@/$SERVICE_USER}"
    printf '%s\n' "$line"
  done < "$template"
}

if [ "$DRY_RUN" -eq 1 ]; then
  for unit in "${UNITS[@]}"; do
    printf '===== %s =====\n' "$unit.service"
    render_unit "$TEMPLATE_DIR/$unit.service"
  done
  exit 0
fi

[ "$(id -u)" -eq 0 ] || fail "需要 root（wsl.exe … -u root，或 sudo）"
[ -d /run/systemd/system ] || fail "当前不是 systemd 会话（请在 WSL 的 Ubuntu 内运行）"
id -u "$SERVICE_USER" >/dev/null 2>&1 || fail "用户不存在：$SERVICE_USER"
[ -x "$REPO_ROOT/artifacts/voice/funasr/venv/bin/funasr-server" ] \
  || fail "funasr-server 不存在：先按 tools/voice/README.md 跑 bootstrap_funasr_wsl.sh 装好 venv"
[ -d /etc/systemd/system ] || fail "安装目录不存在：$UNIT_DIR"

STAMP="$(date +%Y%m%dT%H%M%S)"
mkdir -p "$UNIT_DIR"
for unit in "${UNITS[@]}"; do
  dst="$UNIT_DIR/$unit.service"
  tmp="$(mktemp "$UNIT_DIR/.$unit.service.XXXXXX")"
  render_unit "$TEMPLATE_DIR/$unit.service" > "$tmp"
  if [ -f "$dst" ] && cmp -s "$tmp" "$dst"; then
    rm -f "$tmp"
    say "$unit.service 已是最新（未改动）"
    continue
  fi
  if [ -f "$dst" ]; then
    cp -a "$dst" "$dst.bak-$STAMP"
    say "已备份旧文件：$dst.bak-$STAMP"
  fi
  chmod 0644 "$tmp"
  mv -f "$tmp" "$dst"
  say "已安装：$dst"
done

systemctl daemon-reload
systemctl enable "${UNITS[@]}" >/dev/null 2>&1 || true
say "daemon-reload 完成；${UNITS[*]} 已 enable"
say "单元文件变更要对运行中的服务生效，需显式重启（见本脚本 --help）"
