<#
.SYNOPSIS
    Miyouji Hub - one-command build (app -> installer GUI -> setup exe -> archive)

.DESCRIPTION
    Pipeline:
      1. read __version__ from app/__init__.py, sync to installer APP_VER
      2. build.ps1 -NoCopy (PyInstaller app onedir)
      3. zip app onedir -> installer/gui/payload.zip
      4. PyInstaller installer GUI onedir (embeds payload.zip)
      5. zip installer onedir -> installer/boot/payload.zip
      6. csc build self-extracting setup -> dist/installer/MiyoujiHub.Install.<ver>.exe
      7. copy to D:\MiYouJi, archive to F:\SeeleAgest\apk-snapshots\pc-hub
      8. write MANIFEST-<ver>.md and keep only the newest Keep installers

.PARAMETER Notes
    Changelog text written into the MANIFEST.

.PARAMETER Keep
    How many archived installers to keep (default 4).

.PARAMETER NoDeploy
    Build only; skip copy/archive.
#>
[CmdletBinding()]
param(
    [string]$Notes = "routine build",
    [int]$Keep = 4,
    [switch]$NoDeploy
)

$ErrorActionPreference = "Stop"
$Root = $PSScriptRoot
Set-Location $Root

function Step($n, $text) { Write-Host ""; Write-Host "=== [$n] $text ===" -ForegroundColor Cyan }

# 0. version
Step 0 "read version"
$verFile = Join-Path $Root "app\version.py"
$m = [regex]::Match((Get-Content $verFile -Raw -Encoding UTF8), 'VERSION_NAME\s*=\s*"([^"]+)"')
if (-not $m.Success) { throw "cannot read VERSION_NAME from app/version.py" }
$Version = $m.Groups[1].Value
$codeM = [regex]::Match((Get-Content $verFile -Raw -Encoding UTF8), 'VERSION_CODE\s*=\s*(\d+)')
$BuildCode = if ($codeM.Success) { [int]$codeM.Groups[1].Value } else { 1 }
Write-Host "versionName=$Version versionCode=$BuildCode"

$instFile = Join-Path $Root "installer\gui\installer.py"
$instText = Get-Content $instFile -Raw -Encoding UTF8
$instText = [regex]::Replace($instText, 'APP_VER\s*=\s*"[^"]+"', "APP_VER = `"$Version`"")
[System.IO.File]::WriteAllText($instFile, $instText, (New-Object System.Text.UTF8Encoding($false)))
Write-Host "installer APP_VER synced: $Version"

# 1. stop running hub
Step 1 "stop running hub"
Get-Process -Name MiyoujiHub -ErrorAction SilentlyContinue | Stop-Process -Force
Start-Sleep -Milliseconds 600

# 2. build app
Step 2 "build app (PyInstaller onedir)"
& (Join-Path $Root "build.ps1") -NoCopy
if ($LASTEXITCODE -ne 0) { throw "app build failed" }

# 3. app payload
Step 3 "pack app payload"
# 敏感数据闸门：发布包内绝不允许携带本机配置/日志/凭据
$bad = Get-ChildItem (Join-Path $Root "dist\MiYoujiHub") -Recurse -File -ErrorAction SilentlyContinue |
    Where-Object { $_.Name -match '^(config\.json|uninstall\.ps1|miyoushe_cookie\.enc)$' -or $_.FullName -match '\\logs\\' -or $_.Extension -eq '.log' }
if ($bad) {
    $bad | ForEach-Object { Write-Host ("  [BLOCK] " + $_.FullName) -ForegroundColor Red }
    throw "payload contains sensitive files; aborting release build"
}
& python (Join-Path $Root "scripts\zipdir.py") (Join-Path $Root "dist\MiyoujiHub") (Join-Path $Root "installer\gui\payload.zip")
if ($LASTEXITCODE -ne 0) { throw "app payload failed" }

# 4. installer GUI
Step 4 "build installer GUI"
& python -m PyInstaller --noconfirm --clean `
    --name MiyoujiHubInstaller --onedir --windowed `
    --icon (Join-Path $Root "assets\miyouji.ico") `
    --add-data "installer\gui\payload.zip;." `
    --add-data "assets\miyouji.ico;." `
    --add-data "installer\left.webp;." `
    --add-data "installer\gui\config.default.json;." `
    (Join-Path $Root "installer\gui\installer.py")
if ($LASTEXITCODE -ne 0) { throw "installer GUI build failed" }

# 5. installer payload
Step 5 "pack installer payload"
& python (Join-Path $Root "scripts\zipdir.py") (Join-Path $Root "dist\MiyoujiHubInstaller") (Join-Path $Root "installer\boot\payload.zip")
if ($LASTEXITCODE -ne 0) { throw "installer payload failed" }

# 6. setup exe
Step 6 "compile setup exe (csc)"
$csc = "C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe"
$fw = "C:\Windows\Microsoft.NET\Framework64\v4.0.30319"
$outDir = Join-Path $Root "dist\installer"
New-Item -ItemType Directory -Force -Path $outDir | Out-Null
$outExe = Join-Path $outDir "MiyoujiHub.Install.$Version.exe"
& $csc /nologo /target:winexe /codepage:65001 `
    "/win32icon:$(Join-Path $Root 'assets\miyouji.ico')" `
    "/r:$fw\System.IO.Compression.dll" `
    "/r:$fw\System.IO.Compression.FileSystem.dll" `
    /resource:installer\boot\payload.zip,payload.zip `
    "/out:$outExe" `
    (Join-Path $Root "installer\boot\Boot.cs")
if ($LASTEXITCODE -ne 0 -or -not (Test-Path $outExe)) { throw "setup compile failed" }

$size = (Get-Item $outExe).Length
$hash = (Get-FileHash $outExe -Algorithm SHA256).Hash
Step 7 "artifact"
Write-Host $outExe
Write-Host ("  {0:N0} B" -f $size)
Write-Host "  SHA-256 $hash"

if ($NoDeploy) { Write-Host "NoDeploy: skip copy/archive"; return }

# 7. deploy
Step 8 "deploy to D:\MiYouJi"
$deployDir = "D:\MiYouJi"
New-Item -ItemType Directory -Force -Path $deployDir | Out-Null
$keepName = Split-Path $outExe -Leaf
Get-ChildItem $deployDir -Filter "MiyoujiHub.Install.*.exe" -ErrorAction SilentlyContinue |
    Where-Object { $_.Name -ne $keepName } | Remove-Item -Force -ErrorAction SilentlyContinue
Copy-Item $outExe (Join-Path $deployDir $keepName) -Force

# 8. archive
Step 9 "archive to F:\SeeleAgest\apk-snapshots\pc-hub"
$archiveDir = "F:\SeeleAgest\apk-snapshots\pc-hub"
New-Item -ItemType Directory -Force -Path $archiveDir | Out-Null
Copy-Item $outExe (Join-Path $archiveDir $keepName) -Force

$lines = New-Object System.Collections.Generic.List[string]
$lines.Add("# Archive manifest - Miyouji Hub $Version")
$lines.Add("")
$lines.Add("- file: ``$keepName``")
$lines.Add("- size: $size B")
$lines.Add("- sha256: ``$hash``")
$lines.Add("- built: $((Get-Date).ToString('yyyy-MM-dd HH:mm:ss'))")
$lines.Add("- changes:")
foreach ($ln in ($Notes -split "`n")) { $lines.Add("  - $ln") }
[System.IO.File]::WriteAllLines((Join-Path $archiveDir "MANIFEST-$Version.md"), $lines, (New-Object System.Text.UTF8Encoding($false)))

# 9. prune
Step 10 "prune old versions (keep newest $Keep)"
$all = Get-ChildItem $archiveDir -Filter "MiyoujiHub.Install.*.exe" | Sort-Object Name -Descending
$drop = $all | Select-Object -Skip $Keep
foreach ($f in $drop) {
    $ver = [regex]::Match($f.Name, 'Install\.(.+)\.exe$').Groups[1].Value
    Remove-Item $f.FullName -Force -ErrorAction SilentlyContinue
    Remove-Item (Join-Path $archiveDir "MANIFEST-$ver.md") -Force -ErrorAction SilentlyContinue
    Write-Host "removed old $ver"
}
Write-Host ""
Write-Host "done: $keepName" -ForegroundColor Green

exit 0
