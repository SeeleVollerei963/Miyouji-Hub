param(
  [string]$Project = "C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest",
  [string]$Dest = "F:\SeeleAgest\watch-snapshots",
  [int]$Keep = 5
)

$ErrorActionPreference = "Stop"
$stamp = Get-Date -Format "yyyyMMdd-HHmmss"
$dir = Join-Path $Dest $stamp
New-Item -ItemType Directory -Force -Path $dir | Out-Null

function CopyDir([string]$src, [string]$dst) {
  if (-not (Test-Path $src)) { return }
  New-Item -ItemType Directory -Force -Path $dst | Out-Null
  robocopy $src $dst /E /NFL /NDL /NJH /NJS /NP /R:2 /W:2 | Out-Null
  if ($LASTEXITCODE -ge 8) { throw "robocopy failed ($LASTEXITCODE): $src" }
}

function CopyFile([string]$src, [string]$dst) {
  if (-not (Test-Path $src)) { return }
  cmd /c copy /Y "`"$src`"" "`"$dst`"" | Out-Null
  if ($LASTEXITCODE -ne 0) { throw "copy failed ($LASTEXITCODE): $src" }
}

CopyDir  "$Project\watch\src"   (Join-Path $dir "src")
CopyDir  "$Project\watch\include" (Join-Path $dir "include")
CopyFile "$Project\watch\platformio.ini" (Join-Path $dir "platformio.ini")
CopyFile "$Project\watch\README.md" (Join-Path $dir "README.md")
CopyFile "$Project\docs\watch-plan.md" (Join-Path $dir "watch-plan.md")
CopyFile "$Project\docs\watch-firmware-fix.md" (Join-Path $dir "watch-firmware-fix.md")
CopyFile "$Project\docs\watch-ui-mock.png" (Join-Path $dir "watch-ui-mock.png")

$bin = "$Project\watch\.pio\build\esp32-s3-devkitc-1\firmware.bin"
CopyFile $bin (Join-Path $dir "firmware.bin")

$ver = @()
$ver += "backup: $stamp"
if (Test-Path $bin) { $ver += ("firmware.bin: {0} bytes" -f (Get-Item $bin).Length) }
if (Test-Path "$Project\watch\src\main.cpp") { $ver += ("main.cpp: {0} bytes" -f (Get-Item "$Project\watch\src\main.cpp").Length) }
$ver | Set-Content -Encoding UTF8 (Join-Path $dir "VERSION.txt")

# Keep only the newest $Keep snapshot directories.
$snaps = Get-ChildItem $Dest -Directory | Sort-Object Name -Descending
if ($snaps.Count -gt $Keep) {
  $snaps | Select-Object -Skip $Keep | ForEach-Object { Remove-Item $_.FullName -Recurse -Force }
}

Write-Output "backup -> $dir"
Get-ChildItem $Dest -Directory | Sort-Object Name -Descending | Select-Object -First $Keep Name
