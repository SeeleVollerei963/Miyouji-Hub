param(
  [string]$Serial = "",
  [string]$Name = "shot"
)
$ErrorActionPreference = "Stop"
$adb = "C:\Users\y2463\AppData\Local\Android\Sdk\platform-tools\adb.exe"
if (-not (Test-Path $adb)) { throw "adb not found: $adb" }
$lines = @(& $adb devices | Select-Object -Skip 1 | Where-Object { $_ -match "\tdevice$" })
if (-not $Serial) {
  if ($lines.Count -ne 1) { throw "expected exactly one device; use -Serial. devices: $($lines -join ', ')" }
  $Serial = ($lines[0] -split "\t")[0]
} else {
  if (-not ($lines | Where-Object { $_ -like "$Serial`tdevice" })) { throw "device not online: $Serial" }
}
$root = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
$dir = Join-Path $root "screenshots\live"
New-Item -ItemType Directory -Force -Path $dir | Out-Null
$stamp = Get-Date -Format "yyyyMMdd-HHmmss"
$safe = ($Name -replace "[^A-Za-z0-9_.-]", "_")
$local = Join-Path $dir "$Serial-$stamp-$safe.png"
$remote = "/sdcard/$Serial-$stamp.png"
& $adb -s $Serial shell screencap -p $remote
if ($LASTEXITCODE -ne 0) { throw "screencap failed on $Serial" }
& $adb -s $Serial pull $remote $local | Out-Null
& $adb -s $Serial shell rm -f $remote | Out-Null
if (-not (Test-Path $local)) { throw "pull failed: $local" }
$h = (Get-FileHash $local -Algorithm SHA256).Hash
$meta = Join-Path $dir "latest.txt"
Set-Content -LiteralPath $meta -Value "$Serial`n$local`n$h`n$(Get-Date -Format o)" -Encoding UTF8
Write-Output "SERIAL=$Serial"
Write-Output "PATH=$local"
Write-Output "SHA256=$h"
Write-Output "META=$meta"

