# Sampler: read the main instance /health every 60s and append to soak/bridge-rate-*.csv.
# CSV schema is fixed to the one soak_report.py expects (9 columns):
#   ts,clients,rss_mb,cpu_pct,threads,queue,phone,version,miyoushe
# This sampler only reads /health; it never starts a hub and never binds UDP/WebSocket.
# Usage: powershell -NoProfile -ExecutionPolicy Bypass -File tools\sampler.ps1 [-Minutes 1440] [-Health http://127.0.0.1:8088/health]
param(
    [int]$Minutes = 1440,
    [string]$Health = 'http://127.0.0.1:8088/health'
)
$ErrorActionPreference = 'Stop'
$tools = Split-Path -Parent $MyInvocation.MyCommand.Path
$hub = Split-Path -Parent $tools
$soak = Join-Path $hub 'soak'
New-Item -ItemType Directory -Force -Path $soak | Out-Null

$csv = Join-Path $soak ("bridge-rate-{0}.csv" -f (Get-Date -Format 'yyyyMMdd'))
if (-not (Test-Path $csv)) {
    'ts,clients,rss_mb,cpu_pct,threads,queue,phone,version,miyoushe' | Set-Content -Path $csv -Encoding UTF8
}

function Num($v) {
    if ($null -eq $v) { return '' }
    return $v
}

$end = (Get-Date).AddMinutes($Minutes)
while ((Get-Date) -lt $end) {
    $ts = (Get-Date).ToString('yyyy-MM-ddTHH:mm:sszzz')
    try {
        $h = Invoke-RestMethod -Uri $Health -TimeoutSec 5
        $phone = if ($h.phone.connected) { 1 } else { 0 }
        $myy = if ($h.miyoushe -and $h.miyoushe.ok_at) { 1 } else { 0 }
        $line = '{0},{1},{2},{3},{4},{5},{6},{7},{8}' -f $ts,
            (Num $h.clients), (Num $h.proc.rss_mb), (Num $h.proc.cpu), (Num $h.proc.threads),
            (Num $h.queue), $phone, (Num $h.phone.app_version), $myy
        Add-Content -Path $csv -Value $line -Encoding UTF8
    } catch {
        Add-Content -Path $csv -Value ('{0},0,,,,,,,' -f $ts) -Encoding UTF8
    }
    Start-Sleep -Seconds 60
}
