' AIOS WSL 实例保活静默入口（独立复核 2026-12；计划任务 AIOS-WSL-KeepAlive 的 Action
' 经 wscript //B //Nologo 调用）。
'
' 背景：WSL 2.5+ 的 general.instanceIdleTimeout（默认 15 s）会把只跑 systemd 服务的
' Ubuntu 实例判为空闲并关停——aios-cosyvoice / aios-funasr 因此从未加载完成。本入口
' 周期性幂等 ensure 一个附着在实例上的常驻进程（tools/voice/wsl_keepalive.py start）。
'
' 纪律（与 run_voice_sidecar_watchdog_silent.vbs 同款，M14-14 模式）：
' - 仓库根自脚本位置推导（文件 → voice → tools → repo），无盘符/机器特定路径；
' - 零弹窗零终端：WScript.Shell.Run(..., 0, True) 隐藏窗口运行并等待；
' - 不写/不传任何 secret；
' - 退出码透传：start 的退出码经 WScript.Quit 原样返回给计划任务
'   （0=健康/已拉起/幂等跳过；1=启动失败——Task Scheduler「上次运行结果」可见）。
'
' 预检失败退出码：2=venv python 缺失；3=保活脚本缺失。
Option Explicit

Dim fso, shell, repoRoot, voiceDir, pythonExe, keepaliveScript, command, exitCode

Set fso = CreateObject("Scripting.FileSystemObject")
Set shell = CreateObject("WScript.Shell")

repoRoot = fso.GetParentFolderName(fso.GetParentFolderName(fso.GetParentFolderName(WScript.ScriptFullName)))
voiceDir = fso.BuildPath(fso.BuildPath(repoRoot, "tools"), "voice")
pythonExe = fso.BuildPath(fso.BuildPath(fso.BuildPath(repoRoot, ".venv"), "Scripts"), "python.exe")
keepaliveScript = fso.BuildPath(voiceDir, "wsl_keepalive.py")

If Not fso.FolderExists(repoRoot) Then WScript.Quit 4
If Not fso.FileExists(pythonExe) Then WScript.Quit 2
If Not fso.FileExists(keepaliveScript) Then WScript.Quit 3

shell.CurrentDirectory = repoRoot
command = """" & pythonExe & """ """ & keepaliveScript & """ start"
exitCode = shell.Run(command, 0, True)

WScript.Quit exitCode
