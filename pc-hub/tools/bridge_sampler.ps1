param(
  [int]$IntervalSeconds = 60,
  [string]$OutDir = "",
  [switch]$Once
)
$ErrorActionPreference = "SilentlyContinue"
if (-not $OutDir -or $OutDir -eq "") { $OutDir = Join-Path $PSScriptRoot "..\soak" }
New-Item -ItemType Directory -Force -Path $OutDir | Out-Null

function Sample-Once {
  $ts = (Get-Date).ToString("yyyy-MM-ddTHH:mm:sszzz")
  $day = (Get-Date).ToString("yyyyMMdd")
  $file = Join-Path $OutDir "bridge-rate-$day.csv"
  if (-not (Test-Path $file)) {
    "ts,clients,rss_mb,cpu_pct,threads,queue,phone,version,miyoushe" | Set-Content -Path $file -Encoding ascii
  }
  try {
    $h = Invoke-RestMethod -Uri "http://127.0.0.1:8088/health" -TimeoutSec 8 -Proxy $null
    $ok = 0
    if ($h.miyoushe -and $h.miyoushe.ok_at) { $ok = 1 }
    $row = "{0},{1},{2},{3},{4},{5},{6},{7},{8}" -f $ts, $h.clients, $h.proc.rss_mb, $h.proc.cpu, $h.proc.threads, $h.queue, [int]$h.phone.connected, $h.phone.app_version, $ok
  } catch {
    $row = "$ts,,,,,,,,"
  }
  Add-Content -Path $file -Value $row -Encoding ascii
}

while ($true) {
  Sample-Once
  if ($Once) { break }
  Start-Sleep -Seconds $IntervalSeconds
}
