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
   存活并完成加载）。由计划任务 AIOS-WSL-KeepAlive（登录时 + 每 5 分钟）幂等 ensure。

纪律：
- 标准库实现，零第三方依赖；只在 Windows 上做实事，非 Windows 一律只读报「不适用」；
- start 幂等：已有附着进程 → 零 spawn；绝不 `wsl --shutdown` / `--terminate`，
  绝不触碰 docker-desktop 实例；
- 退出码：status 0=健康 / 1=未保护；start 0=健康（含幂等跳过）/ 1=启动失败。

用法（仓库根）：
  python tools/voice/wsl_keepalive.py status [--json]
  python tools/voice/wsl_keepalive.py start  [--distro Ubuntu] [--user NAME] [--json]
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from collections.abc import Callable

#: 我们拉起的保活进程命令行特征（status 用它在 wsl.exe 进程里认出自己人）
KEEPALIVE_MARK = "sleep infinity"
DEFAULT_DISTRO = "Ubuntu"
DEFAULT_WAIT_SECONDS = 30
#: DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP | CREATE_NO_WINDOW——脱离当前控制台与
#: 调用方会话的 job，计划任务结束后继续存活
DETACHED_FLAGS = 0x00000008 | 0x00000200 | 0x08000000
NUL = b"\x00"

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


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("status", "start"))
    parser.add_argument("--distro", default=DEFAULT_DISTRO)
    parser.add_argument("--user", default=None, help="附着进程的 Linux 用户（缺省发行版默认用户）")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    if sys.platform != "win32":
        print(json.dumps({"applicable": False, "reason": "wsl_keepalive only applies to Windows"}))
        return 0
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
