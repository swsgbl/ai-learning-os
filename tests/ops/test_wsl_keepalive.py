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


# ---------- 计划任务注册（XML + schtasks；全部经注入 runner，零真实 schtasks） ----------


def test_task_xml_is_well_formed_with_indefinite_repetition(keepalive) -> None:
    import xml.etree.ElementTree as ET

    xml = keepalive.build_task_xml(Path("/repo/with space"))
    root = ET.fromstring(xml.encode("utf-16"))
    ns = {"t": "http://schemas.microsoft.com/windows/2004/02/mit/task"}
    assert root.find(".//t:TimeTrigger/t:StartBoundary", ns).text == "2026-01-01T00:00:00"
    assert root.find(".//t:Repetition/t:Interval", ns).text == "PT5M"
    assert root.find(".//t:Repetition/t:Duration", ns) is None  # 不带 Duration = 无限期重复
    repo = Path("/repo/with space")
    vbs = (repo / "tools" / "voice" / "run_wsl_keepalive_silent.vbs").resolve()  # 分隔符随 OS（CI 在 Linux 上跑）
    assert root.find(".//t:Exec/t:Arguments", ns).text == f'//B //Nologo "{vbs}"'
    assert root.find(".//t:Exec/t:Command", ns).text == "wscript.exe"
    assert root.find(".//t:Exec/t:WorkingDirectory", ns).text == str(repo.resolve())
    assert root.find(".//t:Principal/t:RunLevel", ns).text == "LeastPrivilege"


def _fake_schtasks(registered: bool, fail_create: bool = False, processes: list | None = None):
    calls: list[list[str]] = []
    state = {"registered": registered}

    def runner(argv: list[str], timeout: int) -> tuple[int, str]:
        calls.append(list(argv))
        if argv[0] == "wsl.exe":
            return 0, _RUNNING if argv[:2] == ["wsl.exe", "-l"] else ""
        if argv[0] == "powershell.exe":
            return 0, json.dumps(processes or [])
        if argv[:2] == ["schtasks.exe", "/Query"]:
            return (0 if state["registered"] else 1), ""
        if "/Create" in argv:
            if fail_create:
                return 1, "ERROR: Access is denied."
            state["registered"] = True
            return 0, "SUCCESS: The scheduled task was successfully created."
        if "/Delete" in argv:
            state["registered"] = False
            return 0, "SUCCESS"
        return 0, ""

    return runner, calls, state


def test_install_creates_task_from_xml_and_starts_it(keepalive, tmp_path) -> None:
    runner, calls, state = _fake_schtasks(registered=False)
    result = keepalive.install(runner, repo_root=tmp_path)
    assert result == {"task": "AIOS-WSL-KeepAlive", "ok": True, "installed": True, "reason": "created-and-started"}
    create = next(c for c in calls if "/Create" in c)
    assert create[:7] == ["schtasks.exe", "/Create", "/TN", "AIOS-WSL-KeepAlive", "/XML", create[5], "/F"]
    assert create[5].endswith(".xml") and not Path(create[5]).exists()  # 临时 XML 用后即删
    assert ["schtasks.exe", "/Run", "/TN", "AIOS-WSL-KeepAlive"] in calls and state["registered"]


def test_install_is_idempotent_and_reports_failure(keepalive, tmp_path) -> None:
    runner, calls, _state = _fake_schtasks(registered=True)
    assert keepalive.install(runner, repo_root=tmp_path)["reason"] == "already-registered"
    assert not any("/Create" in c or "/Run" in c for c in calls)  # 已注册 → 零写调用
    runner, _calls, _s = _fake_schtasks(registered=False, fail_create=True)
    result = keepalive.install(runner, repo_root=tmp_path)
    assert result["ok"] is False and result["reason"] == "create-failed" and "Access is denied" in result["detail"]
    assert not any("/Run" in c for c in _calls)  # 创建失败不启动


def test_uninstall_deletes_only_when_registered(keepalive) -> None:
    runner, calls, _state = _fake_schtasks(registered=False)
    assert keepalive.uninstall(runner)["reason"] == "not-registered"
    assert not any("/Delete" in c for c in calls)
    runner, calls, state = _fake_schtasks(registered=True)
    assert keepalive.uninstall(runner) == {"task": "AIOS-WSL-KeepAlive", "ok": True, "registered": False, "reason": "deleted"}
    assert ["schtasks.exe", "/Delete", "/TN", "AIOS-WSL-KeepAlive", "/F"] in calls and not state["registered"]


def test_check_is_read_only_and_merges_task_and_keepalive_state(keepalive) -> None:
    runner, calls, _state = _fake_schtasks(registered=True, processes=_PROCS)
    assert keepalive.check(runner) == {"task": "AIOS-WSL-KeepAlive", "registered": True, "distro": "Ubuntu",
                                       "distro_running": True, "keepalive_pids": [11], "protected": True, "healthy": True}
    assert not any("/Create" in c or "/Delete" in c or "/Run" in c for c in calls)
    runner, _calls, _s = _fake_schtasks(registered=False, processes=[])
    result = keepalive.check(runner)
    assert result["registered"] is False and result["healthy"] is False


def test_main_refuses_install_without_exact_phrase(monkeypatch, capsys, keepalive) -> None:
    monkeypatch.setattr(keepalive.sys, "platform", "win32")
    invoked: list[str] = []
    monkeypatch.setattr(keepalive, "install", lambda *a, **k: invoked.append("install") or {"ok": True})
    monkeypatch.setattr(keepalive, "uninstall", lambda *a, **k: invoked.append("uninstall") or {"ok": True})
    for argv in (["install"], ["uninstall"], ["install", "--confirm", "execute wsl keepalive scheduler change"],
                 ["install", "--confirm", "EXECUTE WSL KEEPALIVE SCHEDULER CHANGES"]):
        assert keepalive.main(argv) == 2
    assert invoked == []  # 短语必须一字不差（大小写、每个字符）
    assert "未做任何计划任务变更" in capsys.readouterr().err
    assert keepalive.main(["install", "--confirm", keepalive.TASK_CONFIRM_PHRASE]) == 0
    assert keepalive.main(["uninstall", "--confirm", keepalive.TASK_CONFIRM_PHRASE]) == 0
    assert invoked == ["install", "uninstall"]


def test_main_install_exit_code_follows_ok(monkeypatch, capsys, keepalive) -> None:
    monkeypatch.setattr(keepalive.sys, "platform", "win32")
    monkeypatch.setattr(keepalive, "install", lambda: {"task": "AIOS-WSL-KeepAlive", "ok": False, "reason": "create-failed"})
    assert keepalive.main(["install", "--confirm", keepalive.TASK_CONFIRM_PHRASE]) == 1
