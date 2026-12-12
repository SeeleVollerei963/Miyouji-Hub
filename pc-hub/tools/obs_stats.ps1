param([string]$Csv = "soak\bridge-rate-20261212.csv", [string]$From = "2026-12-12T18:56", [string]$To = "2026-12-12T19:27")
$rows = Import-Csv $Csv | Where-Object { $_.ts -ge $From -and $_.ts -le $To }
if (-not $rows) { "no rows"; exit 1 }
$n = $rows.Count
$phone = ($rows | Where-Object { $_.phone -eq "1" }).Count
$hub = ($rows | Where-Object { [int]$_.clients -ge 1 }).Count
$queue = ($rows | ForEach-Object { [int]$_.queue } | Measure-Object -Maximum).Maximum
$ver = ($rows | Select-Object -Last 1).version
"samples=$n"
"hub_clients_ok_pct=" + [math]::Round($hub * 100.0 / $n, 2)
"phone_online_pct=" + [math]::Round($phone * 100.0 / $n, 2)
"max_queue=$queue"
"last_version=$ver"
"first=" + $rows[0].ts
"last=" + $rows[-1].ts
