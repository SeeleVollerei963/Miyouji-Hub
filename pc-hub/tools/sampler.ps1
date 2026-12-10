# 采样器：每 60 秒读一次主实例 /health，追加到 soak/bridge-rate-*.csv。
# 与主实例同机运行，因此默认 --no-poll（不重复轮询米游社/星铁）且不再绑 UDP 18000。
# 用法：powershell -NoProfile -ExecutionPolicy Bypass -File tools\sampler.ps1 [-Minutes 1440]
param([int]$Minutes = 1440)
$ErrorActionPreference = 'Stop'
$tools = Split-Path -Parent $MyInvocation.MyCommand.Path
$hub = Split-Path -Parent $tools
$soak = Join-Path $hub 'soak'
New-Item -ItemType Directory -Force -Path $soak | Out-Null

# 主实例的 /health（默认 8088；采样实例用 8089）
$health = 'http://127.0.0.1:8088/health'
$py = (Get-Command python -ErrorAction Stop).Source
$csv = Join-Path $soak ("bridge-rate-{0}.csv" -f (Get-Date -Format 'yyyyMMdd'))
if (-not (Test-Path $csv)) {
    'ts,clients,online,rss_mb,cpu_pct,threads,ws_port' | Set-Content -Path $csv -Encoding UTF8
}

$env:PYTHONIOENCODING = 'utf-8'
$end = (Get-Date).AddMinutes($Minutes)
while ((Get-Date) -lt $end) {
    try {
        $h = Invoke-RestMethod -Uri $health -TimeoutSec 5
        $ts = (Get-Date).ToString('yyyy-MM-ddTHH:mm:sszzz')
        $line = '{0},{1},{2},{3},{4},{5},{6}' -f $ts, $h.clients, ([int]$h.online), $h.mem.rss_mb, $h.mem.cpu_pct, $h.mem.threads, $h.ws_port
        Add-Content -Path $csv -Value $line -Encoding UTF8
    } catch {
        $ts = (Get-Date).ToString('yyyy-MM-ddTHH:mm:sszzz')
        Add-Content -Path $csv -Value ('{0},0,0,,,,' -f $ts) -Encoding UTF8
    }
    Start-Sleep -Seconds 60
}
