param(
  [Parameter(Mandatory=$true)][string]$Version,
  [string]$Firmware = "C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\.pio\build\esp32-s3-devkitc-1\firmware.bin",
  [string]$ArchiveDir = "F:\SeeleAgest\watch-snapshots",
  [int]$Keep = 5
)
$ErrorActionPreference = "Stop"
if (-not (Test-Path $Firmware)) { throw "firmware not found: $Firmware" }
if (-not (Test-Path $ArchiveDir)) { New-Item -ItemType Directory -Path $ArchiveDir | Out-Null }
$hash = (Get-FileHash $Firmware -Algorithm SHA256).Hash
$short = $hash.Substring(0,8).ToLower()
$name = "seele-watch-$Version-$short.bin"
$dest = Join-Path $ArchiveDir $name
if (Test-Path $dest) { throw "snapshot exists: $dest" }
Copy-Item $Firmware $dest
$manifest = [ordered]@{
  product = "Seele-Watch"
  board = "Waveshare ESP32-S3-Touch-AMOLED-2.06"
  version = $Version
  firmware = $dest
  sha256 = $hash
  size = (Get-Item $dest).Length
  builtAt = (Get-Date).ToString("yyyy-MM-dd HH:mm:ss")
}
$manifest | ConvertTo-Json | Set-Content (Join-Path $ArchiveDir "MANIFEST-$Version.json") -Encoding UTF8
icacls $dest /deny "$($env:USERNAME):(W)" | Out-Null
# Keep only the newest N .bin snapshots; remove their manifests too.
$old = Get-ChildItem $ArchiveDir -Filter "seele-watch-*.bin" | Sort-Object LastWriteTime -Descending | Select-Object -Skip $Keep
foreach ($f in $old) {
  icacls $f.FullName /remove:d "$($env:USERNAME)" | Out-Null
  $v = ($f.BaseName -split "-")[2]
  Remove-Item $f.FullName -Force
  $m = Join-Path $ArchiveDir "MANIFEST-$v.json"
  if (Test-Path $m) { Remove-Item $m -Force }
  Write-Host "pruned $($f.Name)"
}
Write-Host "archived $dest ($((Get-Item $dest).Length) bytes) sha=$hash"
