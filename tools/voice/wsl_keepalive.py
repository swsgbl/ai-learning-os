#!/usr/bin/env python
"""WSL 实例保活（独立复核 2026-12：本机语音栈「一直离线」的根因修复，兜底层）。

现象（生产实证 2026-12-02）：aios-cosyvoice / aios-funasr 两个 systemd 服务每隔
几十秒就被杀、端口从不监听——Ubuntu 实例本身在反复被 WSL 关停。根因：WSL 2.5+
引入了独立的实例空闲超时 `general.instanceIdleTimeout`（源码默认值 15 s，
src/windows/common/WslCoreConfig.h），只跑 systemd 后台服务的实例被判为「空闲」；
`.wslconfig` 里已有的 `vmIdleTimeout=-1` 只管虚拟机，不管实例。两个服务从
/mnt/d 加载要 5 分钟以上，远超 15 s，所以永远加载不完。

两层修复：
1. 根因配置（持久，需 WSL 重启生效）：.wslconfig 增 `[general] instanceIdleTimeout`
   ——重启会连带重启 Docker 引擎（生产栈），留给维护窗口；
2. 本工具（立即生效、零中断）：让一个常驻 `wsl.exe -d <distro> --exec sleep infinity`
   附着在实例上——实例有附着进程就不算空闲（实测：附着后 75 s 仍 Running，服务
   存活并完成加载）。由计划任务 AIOS-WSL-KeepAlive（注册即生效、每 5 分钟）幂等 ensure。

纪律：
- 标准库实现，零第三方依赖；只在 Windows 上做实事，非 Windows 一律只读报「不适用」；
- start 幂等：已有附着进程 → 零 spawn；绝不 `wsl --shutdown` / `--terminate`，
  绝不触碰 docker-desktop 实例；
- 退出码：status 0=健康 / 1=未保护；start 0=健康（含幂等跳过）/ 1=启动失败。

计划任务注册（install/uninstall）：与 voice_sidecar_watchdog_task.py 同款——生成任务
XML、经 ``schtasks.exe /Create /TN <固定名> /XML <临时文件> /F`` 注册；不用
PowerShell 的 Register-ScheduledTask（本机实证：[TimeSpan]::MaxValue / Zero 作
RepetitionDuration 都生成非法 XML，省略则只重复 10 分钟）。install/uninstall 各自需要
精确确认短语（缺短语一律拒绝且零 schtasks 写调用）；check 只读。

用法（仓库根）：
  python tools/voice/wsl_keepalive.py status [--json]
  python tools/voice/wsl_keepalive.py start  [--distro Ubuntu] [--user NAME] [--json]
  python tools/voice/wsl_keepalive.py check
  python tools/voice/wsl_keepalive.py install   --confirm "EXECUTE WSL KEEPALIVE SCHEDULER CHANGE"
  python tools/voice/wsl_keepalive.py uninstall --confirm "EXECUTE WSL KEEPALIVE SCHEDULER CHANGE"
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
import time
from collections.abc import Callable
from pathlib import Path
from xml.sax.saxutils import escape as _xml_escape

#: 我们拉起的保活进程命令行特征（status 用它在 wsl.exe 进程里认出自己人）
KEEPALIVE_MARK = "sleep infinity"
DEFAULT_DISTRO = "Ubuntu"
DEFAULT_WAIT_SECONDS = 30
#: DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP | CREATE_NO_WINDOW——脱离当前控制台与
#: 调用方会话的 job，计划任务结束后继续存活
DETACHED_FLAGS = 0x00000008 | 0x00000200 | 0x08000000
NUL = b"\x00"

TASK_NAME = "AIOS-WSL-KeepAlive"
TASK_URI = "urn:aios:2026-12:wsl-keepalive"
TASK_DESCRIPTION = (
    "AIOS WSL instance keep-alive scheduled idempotent ensure; managed by"
    " tools/voice/wsl_keepalive.py - do not edit by hand"
)
#: 每 5 分钟幂等 ensure；执行时限 2 分钟 < 间隔；StartBoundary 取过去的固定时刻
#: ——注册即生效、按间隔无限期重复（Repetition 不带 Duration = indefinitely，
#: M14-14 / M14-77 同款形态）。
REPETITION_INTERVAL = "PT5M"
EXECUTION_TIME_LIMIT = "PT2M"
START_BOUNDARY = "2026-01-01T00:00:00"
WSCRIPT = "wscript.exe"
TASK_CONFIRM_PHRASE = "EXECUTE WSL KEEPALIVE SCHEDULER CHANGE"

Runner = Callable[[list[str], int], tuple[int, str]]


def _run(argv: list[str], timeout: int = 15) -> tuple[int, str]:
    """运行命令并按字节形态解码（wsl.exe 的列表输出是 UTF-16LE，不是控制台代码页）。"""
    completed = subprocess.run(argv, capture_output=True, timeout=timeout, check=False)
    return completed.returncode, decode_console_bytes(completed.stdout + completed.stderr)


def decode_console_bytes(raw: bytes) -> str:
    """UTF-16LE 的判据：首个 NUL 出现在奇数位（UTF-8 文本不含 NUL；UTF-16LE 里 ASCII
    字符的高字节恒为 NUL，落在奇数位——首字符无论是 BOM 还是汉字都成立）。"""
    first_nul = raw.find(NUL)
    if first_nul >= 0 and first_nul % 2 == 1:
        return raw.decode("utf-16-le", errors="replace").lstrip("\ufeff")
    return raw.decode("utf-8", errors="replace")


def parse_wsl_list(text: str) -> dict[str, str]:
    """`wsl -l -v` 输出 → {发行版名: 状态}（跳过表头与「没有分发」类提示行）。

    不用 `--list --running`：WSL 3.0.5 上它与 `-l -v` 的 STATE 列矛盾（实例明明
    Running 却报「没有正在运行的分发」）；以 `-l -v` 为准。
    """
    states: dict[str, str] = {}
    for line in text.splitlines():
        line = line.strip()
        if not line or line.upper().startswith("NAME ") or "Windows Subsystem" in line or "子系统" in line:
            continue
        tokens = line.lstrip("*").split()
        if len(tokens) >= 2:
            states[tokens[0]] = tokens[1]
    return states


def _is_running(state: str) -> bool:
    return state.lower().startswith("running") or state.startswith("正在运行")


def running_distros(runner: Runner = _run) -> set[str]:
    code, text = runner(["wsl.exe", "-l", "-v"], 15)
    if code != 0:
        return set()
    return {name for name, state in parse_wsl_list(text).items() if _is_running(state)}


def _powershell_json(query: str, runner: Runner) -> list[dict[str, object]]:
    code, text = runner([
        "powershell.exe", "-NoProfile", "-NonInteractive", "-Command",
        f"{query} | Select-Object ProcessId, CommandLine | ConvertTo-Json -Compress",
    ], 30)
    if code != 0 or not text.strip():
        return []
    data = json.loads(text.strip().splitlines()[-1])
    if isinstance(data, dict):
        return [data]
    return [item for item in data if isinstance(item, dict)]


def keepalive_processes(distro: str = DEFAULT_DISTRO, runner: Runner = _run) -> list[int]:
    """当前附着的保活进程 PID（命令行同时含 `-d <distro>` 与 KEEPALIVE_MARK 的 wsl.exe）。"""
    rows = _powershell_json("Get-CimInstance Win32_Process -Filter \"Name='wsl.exe'\"", runner)
    pids: list[int] = []
    for row in rows:
        command = str(row.get("CommandLine") or "")
        if KEEPALIVE_MARK in command and f"-d {distro}" in command:
            pids.append(int(row["ProcessId"]))
    return sorted(set(pids))


def status(distro: str = DEFAULT_DISTRO, runner: Runner = _run) -> dict[str, object]:
    running = distro in running_distros(runner)
    pids = keepalive_processes(distro, runner)
    return {
        "distro": distro,
        "distro_running": running,
        "keepalive_pids": pids,
        "protected": bool(pids),
        # 实例在跑但没有附着进程 = 15 s 后会被关停（「无保护」比「未运行」更隐蔽）
        "healthy": running and bool(pids),
    }


def spawn(distro: str, user: str | None) -> None:
    argv = ["wsl.exe", "-d", distro]
    if user:
        argv += ["-u", user]
    argv += ["--exec", "sleep", "infinity"]
    subprocess.Popen(
        argv, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        close_fds=True, creationflags=DETACHED_FLAGS,
    )


def start(
    distro: str = DEFAULT_DISTRO,
    user: str | None = None,
    *,
    wait_seconds: int = DEFAULT_WAIT_SECONDS,
    runner: Runner = _run,
    spawner: Callable[[str, str | None], None] = spawn,
    clock: Callable[[], float] = time.monotonic,
    sleep: Callable[[float], None] = time.sleep,
) -> dict[str, object]:
    """幂等 ensure：已有附着进程 → 零 spawn；否则拉起并等待实例进入 Running。"""
    current = status(distro, runner)
    if current["protected"]:
        return {**current, "started": False, "reason": "already-protected"}
    spawner(distro, user)
    deadline = clock() + wait_seconds
    while True:
        current = status(distro, runner)
        if current["healthy"]:
            return {**current, "started": True, "reason": "spawned"}
        if clock() >= deadline:
            return {**current, "started": True, "reason": "timeout-waiting-for-distro"}
        sleep(1)


# ---------- 计划任务注册（XML + schtasks；与 voice_sidecar_watchdog_task.py 同款） ----------

REPO_ROOT = Path(__file__).resolve().parents[2]


def build_task_xml(repo_root: Path = REPO_ROOT) -> str:
    """计划任务 XML（纯函数；无 secret，仅仓库路径）。Action 经 wscript //B //Nologo
    静默调用 run_wsl_keepalive_silent.vbs，退出码原样回到 Task Scheduler。"""
    vbs = (repo_root / "tools" / "voice" / "run_wsl_keepalive_silent.vbs").resolve()
    return f"""<?xml version="1.0" encoding="UTF-16"?>
<Task version="1.2" xmlns="http://schemas.microsoft.com/windows/2004/02/mit/task">
  <RegistrationInfo>
    <Description>{TASK_DESCRIPTION}</Description>
    <URI>{TASK_URI}</URI>
  </RegistrationInfo>
  <Triggers>
    <TimeTrigger>
      <StartBoundary>{START_BOUNDARY}</StartBoundary>
      <Enabled>true</Enabled>
      <Repetition>
        <Interval>{REPETITION_INTERVAL}</Interval>
      </Repetition>
    </TimeTrigger>
  </Triggers>
  <Settings>
    <MultipleInstancesPolicy>IgnoreNew</MultipleInstancesPolicy>
    <DisallowStartIfOnBatteries>false</DisallowStartIfOnBatteries>
    <StopIfGoingOnBatteries>false</StopIfGoingOnBatteries>
    <StartWhenAvailable>true</StartWhenAvailable>
    <ExecutionTimeLimit>{EXECUTION_TIME_LIMIT}</ExecutionTimeLimit>
    <Enabled>true</Enabled>
  </Settings>
  <Actions Context="Author">
    <Exec>
      <Command>{WSCRIPT}</Command>
      <Arguments>{_xml_escape(f'//B //Nologo "{vbs}"')}</Arguments>
      <WorkingDirectory>{_xml_escape(str(repo_root.resolve()))}</WorkingDirectory>
    </Exec>
  </Actions>
  <Principals>
    <Principal id="Author">
      <LogonType>InteractiveToken</LogonType>
      <RunLevel>LeastPrivilege</RunLevel>
    </Principal>
  </Principals>
</Task>
"""


def _schtasks_run(argv: list[str], timeout: int = 60) -> tuple[int, str]:
    completed = subprocess.run(argv, capture_output=True, timeout=timeout, check=False)
    raw = completed.stdout + completed.stderr
    first_nul = raw.find(NUL)
    if first_nul >= 0 and first_nul % 2 == 1:
        return completed.returncode, raw.decode("utf-16-le", errors="replace").lstrip("\ufeff")
    # schtasks 的文本输出走控制台代码页（中文系统为 GBK 类），不是 UTF-8
    return completed.returncode, raw.decode("mbcs", errors="replace")


def task_exists(runner: Runner = _schtasks_run) -> bool:
    return runner(["schtasks.exe", "/Query", "/TN", TASK_NAME], 30)[0] == 0


def install(runner: Runner = _schtasks_run, *, repo_root: Path = REPO_ROOT) -> dict[str, object]:
    """注册并立即启动任务（幂等：已注册 → 零写调用）。ok=False 表示变更失败。"""
    if task_exists(runner):
        return {"task": TASK_NAME, "ok": True, "installed": False, "reason": "already-registered"}
    with tempfile.NamedTemporaryFile("w", suffix=".xml", encoding="utf-16", delete=False) as handle:
        handle.write(build_task_xml(repo_root))
        xml_path = handle.name
    try:
        code, text = runner(["schtasks.exe", "/Create", "/TN", TASK_NAME, "/XML", xml_path, "/F"], 60)
    finally:
        Path(xml_path).unlink(missing_ok=True)
    if code != 0:
        return {"task": TASK_NAME, "ok": False, "installed": False, "reason": "create-failed",
                "detail": text.strip()[-300:]}
    runner(["schtasks.exe", "/Run", "/TN", TASK_NAME], 30)  # 立即跑一轮，不等下一个间隔
    return {"task": TASK_NAME, "ok": True, "installed": True, "reason": "created-and-started"}


def uninstall(runner: Runner = _schtasks_run) -> dict[str, object]:
    if not task_exists(runner):
        return {"task": TASK_NAME, "ok": True, "registered": False, "reason": "not-registered"}
    code, text = runner(["schtasks.exe", "/Delete", "/TN", TASK_NAME, "/F"], 60)
    if code != 0:
        return {"task": TASK_NAME, "ok": False, "registered": True, "reason": "delete-failed",
                "detail": text.strip()[-300:]}
    return {"task": TASK_NAME, "ok": True, "registered": False, "reason": "deleted"}


def check(runner: Runner = _schtasks_run) -> dict[str, object]:
    """只读：任务是否注册 + 当前保活状态。"""
    return {"task": TASK_NAME, "registered": task_exists(runner), **status(runner=runner)}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("status", "start", "check", "install", "uninstall"))
    parser.add_argument("--distro", default=DEFAULT_DISTRO)
    parser.add_argument("--user", default=None, help="附着进程的 Linux 用户（缺省发行版默认用户）")
    parser.add_argument("--confirm", default="", help="install/uninstall 的精确确认短语")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    if sys.platform != "win32":
        print(json.dumps({"applicable": False, "reason": "wsl_keepalive only applies to Windows"}))
        return 0
    if args.command in ("install", "uninstall"):
        if args.confirm != TASK_CONFIRM_PHRASE:
            print(f"拒绝：{args.command} 需要精确确认短语（--confirm \"{TASK_CONFIRM_PHRASE}\"）；未做任何计划任务变更",
                  file=sys.stderr)
            return 2
        result = install() if args.command == "install" else uninstall()
        print(json.dumps(result, ensure_ascii=False))
        return 0 if result["ok"] else 1
    if args.command == "check":
        result = check()
        print(json.dumps(result, ensure_ascii=False))
        return 0 if result["registered"] and result["healthy"] else 1
    result = status(args.distro) if args.command == "status" else start(args.distro, args.user)
    if args.json:
        print(json.dumps(result, ensure_ascii=False))
    else:
        state = "健康" if result["healthy"] else "未保护"
        print(f"WSL 实例保活 [{args.distro}]: {state} | 实例 {'运行中' if result['distro_running'] else '未运行'}"
              f" | 附着进程 {result['keepalive_pids'] or '无'}"
              + (f" | {result['reason']}" if result.get("reason") else ""))
        if not result["healthy"]:
            print("提示：根因配置为 .wslconfig 的 [general] instanceIdleTimeout（需 WSL 重启生效）；"
                  "本工具是零中断的兜底层。", file=sys.stderr)
    return 0 if result["healthy"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
