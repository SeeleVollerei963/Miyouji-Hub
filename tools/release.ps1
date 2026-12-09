param(
    [string]$Version = "",
    [string]$Notes = ""
)
$ErrorActionPreference = "Stop"
$gh = Join-Path $PSScriptRoot "..\.tools\gh\bin\gh.exe"
$root = Resolve-Path (Join-Path $PSScriptRoot "..")
if (-not $env:GH_TOKEN) {
    $cred = "protocol=https`nhost=github.com`n`n" | git credential fill 2>$null
    $tok = (($cred | Select-String "^password=").Line -replace "password=","")
    if ($tok) { $env:GH_TOKEN = $tok }
}
if (-not $env:GH_TOKEN) { throw "No GH_TOKEN and no git credential token" }

Push-Location $root
try {
    $repo = (& $gh repo view --json nameWithOwner -q .nameWithOwner)
    if (-not $repo) { throw "Cannot resolve repo" }
    if (-not $Version) {
        $exe = Get-ChildItem "pc-hub\dist\installer\MiyoujiHub.Install.*.exe" |
            Sort-Object LastWriteTime -Descending | Select-Object -First 1
        if (-not $exe) { throw "No installer found" }
        $Version = ($exe.BaseName -replace "^MiyoujiHub\.Install\.", "")
    }
    $installer = Join-Path $root ("pc-hub\dist\installer\MiyoujiHub.Install.{0}.exe" -f $Version)
    if (-not (Test-Path $installer)) { throw "Installer missing: $installer" }
    # 1) 把最新 APK 归档并清理旧包（只保留当前版本，其余进 _legacy）
    $apkDir = Join-Path $env:TEMP "miyouji-apk"
    New-Item -ItemType Directory -Force $apkDir | Out-Null
    $legacy = Join-Path $apkDir "old"
    New-Item -ItemType Directory -Force $legacy | Out-Null
    $apkSrc = "android\app\build\outputs\apk\release\app-release.apk"
    if (Test-Path $apkSrc) {
        $gradle = Get-Content "android\app\build.gradle.kts" -Raw -Encoding UTF8
        if ($gradle -match 'versionName\s*=\s*"([^"]+)"') { $apkVer = $Matches[1] } else { $apkVer = "unknown" }
        $target = Join-Path $apkDir ("seele-agest-{0}.apk" -f $apkVer)
        Copy-Item $apkSrc $target -Force
        Write-Host ("APK archived: " + $target)
        Get-ChildItem (Join-Path $apkDir "*.apk") | Where-Object { $_.FullName -ne $target } | ForEach-Object {
            try { attrib -R $_.FullName 2>$null } catch {}
            Move-Item $_.FullName $legacy -Force -ErrorAction SilentlyContinue
        }
    }
    $apk = Get-ChildItem (Join-Path $apkDir "*.apk") | Sort-Object LastWriteTime -Descending | Select-Object -First 1
    $tag = "v" + $Version
    if (-not $Notes) {
        $Notes = "Miyouji Hub $Version" + "`n`n- PC installer (Windows x64)`n- Android APK (1.09) NOTE: phones must upgrade to 1.09+ for encrypted frames"
    }
    $exists = $false
    try { & $gh release view $tag --repo $repo 1>$null 2>$null; $exists = ($LASTEXITCODE -eq 0) } catch {}
    if (-not $exists) {
        Write-Host "creating release $tag"
        & $gh release create $tag --repo $repo --title "Miyouji Hub $Version" --notes $Notes
    } else {
        Write-Host "release $tag exists, uploading with --clobber"
    }
    $assets = @($installer)
    if ($apk) { $assets += $apk.FullName }
    & $gh release upload $tag @assets --clobber --repo $repo
    # 2) 自动写 docs/RELEASES.md
    $code = ""
    $verPy = Get-Content "pc-hub\app\version.py" -Raw -Encoding UTF8
    if ($verPy -match 'VERSION_CODE\s*=\s*(\d+)') { $code = $Matches[1] }
    $first = ($Notes -split "`n" | Where-Object { $_.Trim() } | Select-Object -Skip 1 | Select-Object -First 1)
    if (-not $first) { $first = "release $Version" }
    $row = "| $Version | $code | " + (Get-Date -Format "yyyy-MM-dd") + " | 全量 | " + $first.Trim().TrimStart("-"," ") + " | 云控 latestVersion=$Version |"
    $rel = "docs\RELEASES.md"
    if ((Test-Path $rel) -and -not ((Get-Content $rel -Raw -Encoding UTF8) -match ("\| " + [regex]::Escape($Version) + " \|"))) {
        Add-Content $rel $row -Encoding UTF8
        Write-Host "RELEASES.md updated"
    }
    & $gh release view $tag --repo $repo --json tagName,url,assets -q '"release=" + .tagName + " url=" + .url'
} finally {
    Pop-Location
}
