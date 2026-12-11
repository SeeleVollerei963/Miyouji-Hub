# restore power settings after 24h soak (baseline 2026-12-11 17:05)
powercfg /change standby-timeout-ac 20
powercfg /change hibernate-timeout-ac 0
powercfg /change monitor-timeout-ac 20
powercfg /setacvalueindex SCHEME_CURRENT SUB_SLEEP UNATTENDSLEEP 1200 | Out-Null
powercfg /setactive SCHEME_CURRENT | Out-Null
Write-Output "power restored: standby=20min hibernate=never monitor=20min unattend=20min"
