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
    $apk = Get-ChildItem "F:\SeeleAgest\apk-snapshots\*.apk" | Sort-Object LastWriteTime -Descending | Select-Object -First 1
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
    & $gh release view $tag --repo $repo --json tagName,url,assets -q '"release=" + .tagName + " url=" + .url'
} finally {
    Pop-Location
}
