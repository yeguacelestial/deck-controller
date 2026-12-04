<#
.SYNOPSIS
    Installs Deck Controller Cover Sync as a silent Windows background task.
.PARAMETER DeckIP
    Optional IP address or hostname of your Steam Deck (leave blank for automatic LAN discovery).
#>
param(
    [string]$DeckIP = ""
)

$ErrorActionPreference = "Stop"

$pyw = (Get-Command pythonw.exe -ErrorAction SilentlyContinue).Source
if (-not $pyw) {
    Write-Error "pythonw.exe (Python 3.10+) was not found in PATH. Install Python from python.org or 'winget install Python.Python.3.12' and re-run."
    exit 1
}

$installDir = Join-Path $env:LOCALAPPDATA "DeckController"
New-Item -ItemType Directory -Force -Path $installDir | Out-Null

$srcScript = Join-Path $PSScriptRoot "DeckControllerCoverSync.pyw"
$dstScript = Join-Path $installDir "DeckControllerCoverSync.pyw"
Copy-Item -Force $srcScript $dstScript

if ($DeckIP) {
    @{ deck_host = $DeckIP.Trim() } | ConvertTo-Json | Set-Content -Encoding UTF8 (Join-Path $installDir "config.json")
    Write-Host "[OK] Saved Steam Deck host: $DeckIP" -ForegroundColor Green
} else {
    Write-Host "[OK] Automatic LAN discovery enabled (will find your Steam Deck on port 17892)." -ForegroundColor Cyan
}

$taskName = "DeckControllerCoverSync"
$action = New-ScheduledTaskAction -Execute $pyw -Argument "`"$dstScript`""
$trigger = New-ScheduledTaskTrigger -AtLogOn -User $env:USERNAME
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -ExecutionTimeLimit ([TimeSpan]::Zero) -RestartCount 3 -RestartInterval (New-TimeSpan -Minutes 1)

Register-ScheduledTask -TaskName $taskName -Action $action -Trigger $trigger -Settings $settings -Description "Syncs active Windows game Hero covers to Steam Deck dimmed AOD" -Force | Out-Null
Start-ScheduledTask -TaskName $taskName

Write-Host "[OK] DeckControllerCoverSync installed and running silently in the background!" -ForegroundColor Green
Write-Host "     Log file: $(Join-Path $installDir 'sync.log')"
