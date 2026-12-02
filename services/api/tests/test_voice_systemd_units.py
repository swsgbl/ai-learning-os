r"""tools/voice systemd 单元模板 + 安装脚本的契约测试（不触网、不碰 systemd、不需要 root）。

背景（2026-12-02 实证）：aios-funasr 单元是 10 月手写在 /etc/systemd/system 的，仓库里没有
副本，且漏了 bootstrap_funasr_wsl.sh 的 ``--model sensevoice --device cpu``——以缺省
``--model auto`` 起来后预加载的是没人调用的 Fun-ASR-Nano（常驻 ~5.6 GB），API 真正用的
sensevoice 要等首个请求才加载（每次 WSL 重启后第一次识别 ~15 s）。这些测试把
「单元模板 / bootstrap 脚本 / 预热脚本 / 安装脚本」钉在一起：

- 模板的启动参数与 bootstrap 脚本是同一组；预热经 ExecStartPost 且带 ``-`` 前缀；
  TimeoutStartSec 大于预热脚本自己的等待时限；
- 安装脚本：渲染后不留占位符；绝不 restart/stop 服务；非 dry-run 必须 root + systemd。
"""
from __future__ import annotations

import os
import re
from pathlib import Path

import pytest

from app.ops.bash_executor import BashExecutorError, resolve_bash
from tests._subprocess_utf8 import run_bash
from tests.test_voice_local_scripts import (
    BOOTSTRAP_FUNASR,
    SECRET_PATTERNS,
    _bash_flavor_is_wsl,
    _windows_to_wsl_path,
)

REPO_ROOT = Path(__file__).resolve().parents[3]
TOOLS_VOICE = REPO_ROOT / "tools" / "voice"
SYSTEMD_DIR = TOOLS_VOICE / "systemd"
FUNASR_UNIT = SYSTEMD_DIR / "aios-funasr.service"
COSYVOICE_UNIT = SYSTEMD_DIR / "aios-cosyvoice.service"
INSTALLER = TOOLS_VOICE / "install_systemd_units.sh"
BRIDGE = TOOLS_VOICE / "cosyvoice_openai_bridge.py"
BRIDGE_BOOTSTRAP = TOOLS_VOICE / "bootstrap_cosyvoice_wsl.sh"
WARMUP = TOOLS_VOICE / "funasr_warmup.py"
KNOWN_PLACEHOLDERS = {"@REPO_ROOT@", "@SERVICE_USER@"}

try:
    BASH = resolve_bash()
except BashExecutorError:
    BASH = None


def _bash_command(script: Path, *args: str) -> list[str]:
    """host-aware：显式指定的 bash 若是 WSL 启动器，脚本路径须先转成 /mnt/…。"""
    script_arg: str = str(script)
    if os.name == "nt" and _bash_flavor_is_wsl(BASH):
        script_arg = _windows_to_wsl_path(str(script))
    return [BASH, script_arg, *args]


def _timeout_start_seconds(text: str) -> float:
    match = re.search(r"^TimeoutStartSec=(\d+)(min|s)$", text, flags=re.MULTILINE)
    assert match is not None, "aios-funasr.service 必须显式设置 TimeoutStartSec"
    return float(match.group(1)) * (60.0 if match.group(2) == "min" else 1.0)


def _load_warmup_defaults() -> float:
    import importlib.util

    spec = importlib.util.spec_from_file_location("funasr_warmup_timeout_probe", WARMUP)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return float(module.DEFAULT_TIMEOUT_SECONDS)


# ---------- 单元模板 ----------


def test_funasr_unit_launch_flags_match_bootstrap() -> None:
    """单元与 bootstrap_funasr_wsl.sh 的启动参数必须是同一组——2026-12-02 的问题正是两者分叉。"""
    unit = FUNASR_UNIT.read_text(encoding="utf-8")
    bootstrap = BOOTSTRAP_FUNASR.read_text(encoding="utf-8")
    flags = "--model sensevoice --device cpu"
    assert flags in bootstrap
    assert flags in unit
    # 「不要用 auto」只约束生效的指令行；注释里提到 auto 是在解释原因
    directives = "\n".join(line for line in unit.splitlines() if not line.startswith("#"))
    assert "--model auto" not in directives
    exec_lines = [line for line in unit.splitlines() if line.startswith("ExecStart=")]
    assert len(exec_lines) == 1
    assert 'artifacts/voice/funasr/venv/bin/funasr-server"' in exec_lines[0]
    assert "--port 8010" in exec_lines[0]


def test_funasr_unit_warms_up_after_start_without_failing_the_start() -> None:
    """预热经 ExecStartPost 调用且带 ``-`` 前缀（失败只记日志）；等待时限小于 TimeoutStartSec。"""
    text = FUNASR_UNIT.read_text(encoding="utf-8")
    assert 'ExecStartPost=-/usr/bin/python3 "@REPO_ROOT@/tools/voice/funasr_warmup.py"' in text
    assert "Environment=PYTHONUNBUFFERED=1" in text
    assert "Restart=always" in text
    assert "User=@SERVICE_USER@" in text
    assert _timeout_start_seconds(text) > _load_warmup_defaults()


def test_cosyvoice_unit_launches_bridge_and_needs_no_exec_start_post() -> None:
    """bridge 加载完模型后自己预热（_warm_up），/health 200 即已预热——单元不该再挂预热。"""
    text = COSYVOICE_UNIT.read_text(encoding="utf-8").replace("@REPO_ROOT@", str(REPO_ROOT))
    bridge = BRIDGE.read_text(encoding="utf-8")
    exec_lines = [line for line in text.splitlines() if line.startswith("ExecStart=")]
    assert len(exec_lines) == 1
    for anchor in (
        "artifacts/voice/cosyvoice/venv/bin/python",
        "tools/voice/cosyvoice_openai_bridge.py",
        "--port 8011",
        "artifacts/voice/cosyvoice/CosyVoice",
        "artifacts/voice/cosyvoice/Fun-CosyVoice3-0.5B",
    ):
        assert anchor in exec_lines[0], anchor
    assert "ExecStartPost" not in "".join(line for line in text.splitlines() if not line.startswith("#"))
    assert "Restart=always" in text and "User=@SERVICE_USER@" in text
    assert "def _warm_up" in bridge  # 上面「不需要预热」的前提


@pytest.mark.parametrize("unit", [FUNASR_UNIT, COSYVOICE_UNIT], ids=["funasr", "cosyvoice"])
def test_unit_templates_use_only_known_placeholders_and_no_secrets(unit: Path) -> None:
    text = unit.read_text(encoding="utf-8")
    assert set(re.findall(r"@[A-Z_]+@", text)) <= KNOWN_PLACEHOLDERS
    assert {placeholder.split("@")[1] for placeholder in re.findall(r"@[A-Z_]+@", text)} == {
        "REPO_ROOT", "SERVICE_USER",
    }
    for pattern in SECRET_PATTERNS:
        assert pattern not in text
    assert "\r" not in text  # .gitattributes: *.service text eol=lf


# ---------- 安装脚本：文本契约 ----------


def test_installer_script_contract() -> None:
    text = INSTALLER.read_text(encoding="utf-8")
    for anchor in (
        "set -euo pipefail",
        "shopt -u patsub_replacement",  # bash 5.2 起 & 在替换串里有含义
        '"${line%$\'\\r\'}"',  # 模板行尾 CR 一律剥掉
        '--dry-run',
        '--user',
        "[ \"$(id -u)\" -eq 0 ]",
        "/run/systemd/system",
        "cmp -s",  # 幂等：内容相同不写
        ".bak-$STAMP",  # 覆盖前备份
        "systemctl daemon-reload",
        "systemctl enable",
        "aios-funasr",
        "aios-cosyvoice",
        "AIOS_SYSTEMD_UNIT_DIR",
    ):
        assert anchor in text, anchor
    # 安装脚本绝不重启/停止服务：非注释、非 say 提示行里不得出现这些子命令
    code_lines = [line.strip() for line in text.splitlines()
                  if line.strip() and not line.strip().startswith("#") and not line.strip().startswith("say ")]
    offenders = [line for line in code_lines if re.search(r"systemctl\s+(restart|stop|start|kill|isolate)\b", line)]
    assert offenders == [], offenders


# ---------- 安装脚本：dry-run 实跑（零写入） ----------


@pytest.mark.skipif(BASH is None, reason="bash 不可用（install_systemd_units.sh --dry-run 需要 bash）")
def test_installer_dry_run_renders_both_units() -> None:
    result = run_bash(_bash_command(INSTALLER, "--dry-run", "--user", "hongfu"), timeout=60)
    assert result.returncode == 0, result.stderr
    out = result.stdout
    assert "===== aios-funasr.service =====" in out and "===== aios-cosyvoice.service =====" in out
    for placeholder in KNOWN_PLACEHOLDERS:
        assert placeholder not in out
    assert out.count("User=hongfu") == 2
    assert re.search(
        # 仓库路径可能含空格（如 "AI Learning OS"），所以用 [^"]+ 而不是 \S+
        r'^ExecStart="[^"]+/artifacts/voice/funasr/venv/bin/funasr-server" '
        r"--host 0\.0\.0\.0 --port 8010 --model sensevoice --device cpu$",
        out, flags=re.MULTILINE,
    ), out[:600]
    assert 'ExecStartPost=-/usr/bin/python3 "' in out and '/tools/voice/funasr_warmup.py"' in out
    assert "\r" not in out


@pytest.mark.skipif(BASH is None, reason="bash 不可用")
@pytest.mark.parametrize(
    "args, needle",
    [
        ((), "--user"),
        (("--user", "hongfu", "--bogus"), "未知参数"),
    ],
    ids=["missing-user", "unknown-option"],
)
def test_installer_dry_run_refuses_bad_invocation(args: tuple[str, ...], needle: str) -> None:
    result = run_bash(_bash_command(INSTALLER, "--dry-run", *args), timeout=60)
    assert result.returncode != 0
    assert needle in result.stderr
