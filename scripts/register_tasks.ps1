# Windows 작업 스케줄러 등록 (멱등: 이미 있으면 교체)
#   CryptoDaily : 매일 09:30 KST  -> collectors.daily_job   (실행 제한 12시간)
#   CryptoWS    : 로그온 시 + 5분마다 감시 -> collectors.ws_collector (상시, 실행 제한 없음.
#                 이미 돌고 있으면 IgnoreNew 로 새 인스턴스를 띄우지 않고, 죽어 있으면 5분 안에 되살린다)
# 실행: powershell -ExecutionPolicy Bypass -File scripts/register_tasks.ps1
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
$py = Join-Path $root ".venv\Scripts\python.exe"
$logs = Join-Path $root "logs"
New-Item -ItemType Directory -Force $logs | Out-Null

function Register($name, $pyargs, $triggers, $limit) {
    $cmd = "/c set PYTHONIOENCODING=utf-8&& cd /d `"$root`" && `"$py`" $pyargs >> `"$logs\$name.log`" 2>&1"
    $action = New-ScheduledTaskAction -Execute "cmd.exe" -Argument $cmd
    $settings = New-ScheduledTaskSettingsSet -ExecutionTimeLimit $limit `
        -StartWhenAvailable -MultipleInstances IgnoreNew -DontStopIfGoingOnBatteries -AllowStartIfOnBatteries
    Unregister-ScheduledTask -TaskName $name -Confirm:$false -ErrorAction SilentlyContinue
    Register-ScheduledTask -TaskName $name -Action $action -Trigger $triggers -Settings $settings -RunLevel Limited | Out-Null
    Write-Host "registered $name"
}

Register "CryptoDaily" "-m collectors.daily_job" @(New-ScheduledTaskTrigger -Daily -At 09:30) (New-TimeSpan -Hours 12)

$watch = New-ScheduledTaskTrigger -Once -At (Get-Date).Date -RepetitionInterval (New-TimeSpan -Minutes 5)
Register "CryptoWS" "-m collectors.ws_collector" @((New-ScheduledTaskTrigger -AtLogOn -User $env:USERNAME), $watch) ([TimeSpan]::Zero)

# 백필 큐: 트리거 없음, 수동 실행(Start-ScheduledTask CryptoBackfill). 끊기면 다시 실행하면 이어받는다.
# cmd 리다이렉트를 쓰지 않는다 — 죽은 큐의 자식이 로그를 잡고 있으면 cmd 가 로그를 못 열어 바로 exit=1 이 됐음(11/17)
$qa = New-ScheduledTaskAction -Execute $py -Argument "-X utf8 scripts\backfill_queue.py" -WorkingDirectory $root
$qs = New-ScheduledTaskSettingsSet -ExecutionTimeLimit ([TimeSpan]::Zero) -MultipleInstances IgnoreNew -DontStopIfGoingOnBatteries -AllowStartIfOnBatteries
Unregister-ScheduledTask -TaskName CryptoBackfill -Confirm:$false -ErrorAction SilentlyContinue
Register-ScheduledTask -TaskName CryptoBackfill -Action $qa -Settings $qs -RunLevel Limited | Out-Null
Write-Host "registered CryptoBackfill"

Get-ScheduledTask -TaskName CryptoDaily, CryptoWS, CryptoBackfill | Format-Table TaskName, State
