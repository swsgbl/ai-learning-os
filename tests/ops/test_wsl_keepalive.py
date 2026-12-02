"""独立复核 2026-12：tools/voice/wsl_keepalive.py（WSL 实例保活）单元测试。

全部经注入 runner / spawner / clock / sleep——不调用真实 wsl.exe、不 spawn、不等待。
- 解码：wsl.exe 的 UTF-16LE 输出（首字符为 BOM 或任意汉字两种形态）与普通 UTF-8；
- `wsl -l -v` 解析：Running/Stopped、带 * 的默认发行版、中文提示行；
- status：实例在跑但无附着进程 = 未保护（healthy=False）——最隐蔽的状态；
- start：已有附着 → 零 spawn；拉起后等待实例 Running；超时如实返回；
- main 退出码：健康 0 / 未保护 1。
"""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
TOOL = REPO_ROOT / "tools" / "voice" / "wsl_keepalive.py"


@pytest.fixture()
def keepalive():
    spec = importlib.util.spec_from_file_location("wsl_keepalive", TOOL)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# ---------- 编码 ----------


@pytest.mark.parametrize("text", ["  NAME            STATE\n* Ubuntu          Running", "适合 Linux 的 Windows 子系统没有正在运行的分发"])
def test_decode_handles_utf16le_with_and_without_bom(keepalive, text: str) -> None:
    assert keepalive.decode_console_bytes(text.encode("utf-16-le")) == text
    assert keepalive.decode_console_bytes(b"\xff\xfe" + text.encode("utf-16-le")) == text


def test_decode_handles_utf8(keepalive) -> None:
    assert keepalive.decode_console_bytes("普通输出\n".encode()) == "普通输出\n"


# ---------- `wsl -l -v` 解析 ----------


def test_parse_wsl_list_reads_state_column(keepalive) -> None:
    text = "  NAME              STATE           VERSION\n* Ubuntu            Running         2\n  docker-desktop    Running         2\n  Debian            Stopped         2\n"
    assert keepalive.parse_wsl_list(text) == {"Ubuntu": "Running", "docker-desktop": "Running", "Debian": "Stopped"}
    assert keepalive.running_distros(lambda argv, timeout: (0, text.encode("utf-16-le").decode("utf-16-le"))) == {
        "Ubuntu", "docker-desktop",
    }


def test_running_distros_empty_when_wsl_fails(keepalive) -> None:
    assert keepalive.running_distros(lambda argv, timeout: (1, "error")) == set()


# ---------- status ----------


def _runner(list_text: str, processes: list[dict]):
    def run(argv: list[str], timeout: int) -> tuple[int, str]:
        if argv[:2] == ["wsl.exe", "-l"]:
            return 0, list_text
        return 0, json.dumps(processes)

    return run


_RUNNING = "  NAME       STATE      VERSION\n* Ubuntu     Running    2\n"
_PROCS = [
    {"ProcessId": 11, "CommandLine": '"C:\\WINDOWS\\system32\\wsl.exe" -d Ubuntu -u hongfu --exec sleep infinity'},
    {"ProcessId": 12, "CommandLine": "wsl.exe -d docker-desktop -e /usr/bin/vpnkit-bridge"},
]


def test_status_healthy_when_running_and_attached(keepalive) -> None:
    result = keepalive.status("Ubuntu", _runner(_RUNNING, _PROCS))
    assert result == {"distro": "Ubuntu", "distro_running": True, "keepalive_pids": [11],
                      "protected": True, "healthy": True}


def test_status_unprotected_when_running_without_attached_process(keepalive) -> None:
    """实例在跑但没有附着进程：15 s 后会被关停——必须报未保护，不能因为「Running」就放行。"""
    result = keepalive.status("Ubuntu", _runner(_RUNNING, [_PROCS[1]]))
    assert result["distro_running"] is True and result["protected"] is False and result["healthy"] is False


def test_status_stopped_without_keepalive(keepalive) -> None:
    result = keepalive.status("Ubuntu", _runner(_RUNNING.replace("Running", "Stopped"), []))
    assert (result["distro_running"], result["healthy"]) == (False, False)


# ---------- start ----------


class _Clock:
    def __init__(self) -> None:
        self.now = 0.0

    def __call__(self) -> float:
        return self.now

    def sleep(self, seconds: float) -> None:
        self.now += seconds


def test_start_is_idempotent_when_already_protected(keepalive) -> None:
    spawned: list[tuple[str, str | None]] = []
    result = keepalive.start("Ubuntu", "hongfu", runner=_runner(_RUNNING, _PROCS),
                             spawner=lambda d, u: spawned.append((d, u)))
    assert spawned == [] and result["started"] is False and result["reason"] == "already-protected"
    assert result["healthy"] is True


def test_start_spawns_and_waits_for_running_instance(keepalive) -> None:
    spawned: list[tuple[str, str | None]] = []
    clock = _Clock()
    phase = {"spawned": False, "polls": 0}
    stopped = _RUNNING.replace("Running", "Stopped")

    def runner(argv: list[str], timeout: int) -> tuple[int, str]:
        is_list = argv[:2] == ["wsl.exe", "-l"]
        if not phase["spawned"]:
            return 0, stopped if is_list else "[]"
        if is_list:
            phase["polls"] += 1  # spawn 后前两次探测仍 Stopped，第三次 Running
        ready = phase["polls"] > 2
        return 0, (_RUNNING if is_list else json.dumps(_PROCS)) if ready else (stopped if is_list else "[]")

    def spawner(distro: str, user: str | None) -> None:
        spawned.append((distro, user))
        phase["spawned"] = True

    result = keepalive.start("Ubuntu", "hongfu", runner=runner, spawner=spawner,
                             clock=clock, sleep=clock.sleep, wait_seconds=30)
    assert spawned == [("Ubuntu", "hongfu")]
    assert result["started"] is True and result["healthy"] is True and result["reason"] == "spawned"
    assert phase["polls"] == 3 and clock.now == 2  # 等了两拍才就绪，不是立刻


def test_start_reports_timeout_when_instance_never_runs(keepalive) -> None:
    clock = _Clock()
    stopped = _RUNNING.replace("Running", "Stopped")
    result = keepalive.start("Ubuntu", None, runner=_runner(stopped, []), spawner=lambda d, u: None,
                             clock=clock, sleep=clock.sleep, wait_seconds=5)
    assert result["reason"] == "timeout-waiting-for-distro" and result["healthy"] is False


# ---------- main 退出码 ----------


def test_main_exit_codes(monkeypatch, capsys, keepalive) -> None:
    monkeypatch.setattr(keepalive.sys, "platform", "win32")
    monkeypatch.setattr(keepalive, "status", lambda distro="Ubuntu", runner=None: {
        "distro": distro, "distro_running": True, "keepalive_pids": [1], "protected": True, "healthy": True,
    })
    assert keepalive.main(["status", "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["healthy"] is True
    monkeypatch.setattr(keepalive, "status", lambda distro="Ubuntu", runner=None: {
        "distro": distro, "distro_running": True, "keepalive_pids": [], "protected": False, "healthy": False,
    })
    assert keepalive.main(["status"]) == 1


def test_main_is_read_only_off_windows(monkeypatch, capsys, keepalive) -> None:
    monkeypatch.setattr(keepalive.sys, "platform", "linux")
    assert keepalive.main(["start"]) == 0
    assert json.loads(capsys.readouterr().out) == {"applicable": False, "reason": "wsl_keepalive only applies to Windows"}
