$ErrorActionPreference = "SilentlyContinue"
Unregister-ScheduledTask -TaskName "SeeleBridge" -Confirm:$false
Write-Host "Removed scheduled task: SeeleBridge"
