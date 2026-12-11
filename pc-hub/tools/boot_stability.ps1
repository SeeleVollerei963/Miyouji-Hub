param(
  [int]$Count = 20,
  [string]$Exe = "D:\MiYouJi\MiyoujiHub.exe",
  [int]$TimeoutSec = 40,
  [string]$Out = "soak\boot-stability.csv"
)
$ErrorActionPreference = "Continue"
$log = Join-Path $env:LOCALAPPDATA "MiYouJiHub\logs\hub-$(Get-Date -Format yyyyMMdd).log"
$hangDir = Join-Path (Split-Path $Exe) "logs"
$rows = @()
$ok = 0; $hang = 0

function Get-HangCount { return @(Get-ChildItem $hangDir -Filter "boot-hang-*.log" -ErrorAction SilentlyContinue).Count }
function Read-LogShared([string]$path) {
  for ($k = 0; $k -lt 3; $k++) {
    try {
      $fs = [IO.File]::Open($path, [IO.FileMode]::Open, [IO.FileAccess]::Read, [IO.FileShare]::ReadWrite -bor [IO.FileShare]::Delete)
      try {
        $sr = New-Object IO.StreamReader($fs, [Text.Encoding]::UTF8)
        return $sr.ReadToEnd()
      } finally { $fs.Dispose() }
    } catch { Start-Sleep -Milliseconds 120 }
  }
  return $null
}

function Find-Marker([DateTime]$since, [string]$path) {
  $txt = Read-LogShared $path
  if (-not $txt) { return $false }
  foreach ($line in ($txt -split "`n")) {
    if ($line -notmatch "主界面已启动") { continue }
    if ($line -match "^(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})") {
      $t = [datetime]::ParseExact($Matches[1], "yyyy-MM-dd HH:mm:ss", $null)
      if ($t -ge $since) { return $true }
    }
  }
  return $false
}

for ($i = 1; $i -le $Count; $i++) {
  Get-Process -Name MiyoujiHub -ErrorAction SilentlyContinue | Stop-Process -Force
  Start-Sleep -Milliseconds 900
  $hangBefore = Get-HangCount
  $startAt = Get-Date

  $sw = [Diagnostics.Stopwatch]::StartNew()
  $p = Start-Process -FilePath $Exe -WorkingDirectory (Split-Path $Exe) -PassThru
  $ready = $false
  while ($sw.Elapsed.TotalSeconds -lt $TimeoutSec) {
    Start-Sleep -Milliseconds 250
    if ($p.HasExited) { break }
    if (Find-Marker $startAt $log) { $ready = $true; break }
  }
  $sw.Stop()
  $hangAfter = Get-HangCount
  $newHang = $hangAfter -gt $hangBefore
  $resp = $false
  if (-not $p.HasExited) { $resp = (Get-Process -Id $p.Id -ErrorAction SilentlyContinue).Responding }
  $status = if ($newHang) { "SLOW" } elseif ($ready -and $resp) { "OK" } elseif (-not $ready) { "TIMEOUT" } else { "NOT_RESPONDING" }
  if ($status -eq "OK") { $ok++ }
  if ($newHang) { $hang++ }
  $rows += [pscustomobject]@{ run = $i; status = $status; seconds = [math]::Round($sw.Elapsed.TotalSeconds, 2); responding = $resp; slowDump = $newHang }
  Write-Output ("run {0,2}: {1,-14} {2,6}s responding={3} slowDump={4}" -f $i, $status, [math]::Round($sw.Elapsed.TotalSeconds, 2), $resp, $newHang)
  Get-Process -Id $p.Id -ErrorAction SilentlyContinue | Stop-Process -Force
  Start-Sleep -Milliseconds 400
}

$dir = Split-Path $Out -Parent
if ($dir -and -not (Test-Path $dir)) { New-Item -ItemType Directory -Path $dir -Force | Out-Null }
$rows | Export-Csv -Path $Out -NoTypeInformation -Encoding UTF8
$avg = if ($rows.Count) { [math]::Round(($rows | Measure-Object seconds -Average).Average, 2) } else { 0 }
$max = if ($rows.Count) { ($rows | Measure-Object seconds -Maximum).Maximum } else { 0 }
Write-Output ("=== {0}/{1} OK, {2} slow(>8s), {3} timeout, avg {4}s max {5}s -> {6}" -f $ok, $Count, $hang, ($rows | Where-Object { $_.status -eq 'TIMEOUT' }).Count, $avg, $max, $Out)
if ($ok -ne $Count) { exit 1 }
