$ErrorActionPreference = "Stop"
$log = Join-Path $env:TEMP "fwadd.log"
try {
    $prog = "D:\MiYouJi\MiyoujiHub.exe"
    foreach ($n in @("MiyoujiHub UDP 18000", "MiyoujiHub (all profiles)")) {
        Get-NetFirewallRule -DisplayName $n -ErrorAction SilentlyContinue | Remove-NetFirewallRule -ErrorAction SilentlyContinue
    }
    New-NetFirewallRule -DisplayName "MiyoujiHub UDP 18000" -Direction Inbound -Protocol UDP -LocalPort 18000 -Program $prog -Profile Any -Action Allow -Enabled True | Out-Null
    New-NetFirewallRule -DisplayName "MiyoujiHub (all profiles)" -Direction Inbound -Program $prog -Profile Any -Action Allow -Enabled True | Out-Null
    Get-NetFirewallRule -DisplayName "MiyoujiHub*" | Select-Object DisplayName, Enabled, Profile, Action | Format-Table -AutoSize | Out-String -Width 120 | Set-Content $log -Encoding UTF8
    Add-Content $log "OK $($env:USERNAME) $(Get-Date -Format 'HH:mm:ss')" -Encoding UTF8
}
catch {
    Add-Content $log "FAIL $($_.Exception.Message)" -Encoding UTF8
}
