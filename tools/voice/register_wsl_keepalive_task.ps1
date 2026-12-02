# AIOS WSL 实例保活计划任务注册（独立复核 2026-12）。
#
# 注册/卸载当前用户的计划任务 AIOS-WSL-KeepAlive：登录时触发 + 每 5 分钟幂等 ensure，
# Action 经 wscript //B //Nologo 静默调用 tools/voice/run_wsl_keepalive_silent.vbs。
# 只建当前用户任务（RunLevel Limited）——不需要提升令牌；不触碰任何既有 AIOS-* 任务。
#
# 纪律（与 voice_sidecar_watchdog_task.py 同款）：安装/卸载各自需要精确确认短语，
# 缺短语一律拒绝且零注册调用；默认 Check 模式只读报告任务现状。
#
# 用法（仓库根）：
#   pwsh -File tools/voice/register_wsl_keepalive_task.ps1                       # Check（只读）
#   pwsh -File tools/voice/register_wsl_keepalive_task.ps1 -Mode Install -Confirm "EXECUTE WSL KEEPALIVE SCHEDULER CHANGE"
#   pwsh -File tools/voice/register_wsl_keepalive_task.ps1 -Mode Uninstall -Confirm "EXECUTE WSL KEEPALIVE SCHEDULER CHANGE"
param(
    [ValidateSet('Check', 'Install', 'Uninstall')]
    [string]$Mode = 'Check',
    [string]$Confirm = '',
    [string]$TaskName = 'AIOS-WSL-KeepAlive'
)

$ErrorActionPreference = 'Stop'
$expected = 'EXECUTE WSL KEEPALIVE SCHEDULER CHANGE'
$repoRoot = Split-Path -Parent (Split-Path -Parent (Split-Path -Parent $PSCommandPath))
$vbs = Join-Path (Join-Path (Join-Path $repoRoot 'tools') 'voice') 'run_wsl_keepalive_silent.vbs'

if (-not (Test-Path $vbs)) { Write-Error "入口脚本缺失：$vbs"; exit 3 }

$existing = Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue
if ($Mode -eq 'Check') {
    if ($null -eq $existing) { Write-Output "任务 $TaskName 未注册"; exit 1 }
    $info = $existing | Get-ScheduledTaskInfo
    Write-Output ("任务 {0}：State={1} LastRun={2} LastResult=0x{3:X}" -f $TaskName, $existing.State, $info.LastRunTime, $info.LastTaskResult)
    exit 0
}
if ($Confirm -cne $expected) {
    Write-Error "拒绝：需要精确确认短语（-Confirm `"$expected`"）；未做任何计划任务变更"
    exit 2
}

if ($Mode -eq 'Uninstall') {
    if ($null -eq $existing) { Write-Output "任务 $TaskName 未注册（无需卸载）"; exit 0 }
    Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false
    Write-Output "已卸载任务 $TaskName"
    exit 0
}

$action = New-ScheduledTaskAction -Execute 'wscript.exe' -Argument ("//B //Nologo `"{0}`"" -f $vbs)
$trigger = New-ScheduledTaskTrigger -AtLogOn -User $env:USERNAME
$replicate = New-ScheduledTaskTrigger -Once -At (Get-Date) -RepetitionInterval (New-TimeSpan -Minutes 5) -RepetitionDuration ([TimeSpan]::MaxValue)
$trigger.Repetition = $replicate.Repetition
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries `
    -ExecutionTimeLimit (New-TimeSpan -Minutes 2) -MultipleInstances IgnoreNew
$description = 'AIOS：WSL 实例保活（WSL 2.5+ instanceIdleTimeout 默认 15 s 会关停只跑 systemd 服务的 Ubuntu；本任务幂等 ensure 附着进程，见 tools/voice/wsl_keepalive.py）'
Register-ScheduledTask -TaskName $TaskName -Action $action -Trigger $trigger -Settings $settings `
    -Description $description -RunLevel Limited -Force | Out-Null
Start-ScheduledTask -TaskName $TaskName
Write-Output "已注册并启动任务 $TaskName（登录时 + 每 5 分钟）"
