$ErrorActionPreference = "SilentlyContinue"
$taskName = "DeckControllerCoverSync"
Stop-ScheduledTask -TaskName $taskName
Unregister-ScheduledTask -TaskName $taskName -Confirm:$false
Get-CimInstance Win32_Process -Filter "Name='pythonw.exe'" | Where-Object { $_.CommandLine -like "*DeckControllerCoverSync*" } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }
Remove-Item -Recurse -Force (Join-Path $env:LOCALAPPDATA "DeckController")
Write-Host "[OK] DeckControllerCoverSync removed." -ForegroundColor Green
