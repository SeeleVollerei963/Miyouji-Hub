param([switch]$Reset)
$ErrorActionPreference = "SilentlyContinue"
$root = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
$adb = "C:\Users\y2463\AppData\Local\Android\Sdk\platform-tools\adb.exe"
$baseline = Join-Path $root "docs\soak_baseline.json"
$stateFile = Join-Path $PSScriptRoot "unplug_state.txt"
$log = Join-Path $PSScriptRoot "unplug_watch.log"

function Say($m) {
    Add-Content -LiteralPath $log -Value ("{0} {1}" -f (Get-Date -Format "yyyy-MM-dd HH:mm:ss"), $m) -Encoding UTF8
}

if ($Reset) {
    if (Test-Path $baseline) { Remove-Item $baseline -Force }
    if (Test-Path $stateFile) { Remove-Item $stateFile -Force }
    Say "reset requested"
}

$prev = $null
if (Test-Path $stateFile) {
    $txt = (Get-Content $stateFile -Raw).Trim()
    if ($txt -eq "1") { $prev = $true }
    elseif ($txt -eq "0") { $prev = $false }
}

Say "watch start prev=$prev"
while ($true) {
    $b = & $adb shell dumpsys battery 2>$null
    if (($b -join "`n") -notmatch "level:") {
        Start-Sleep -Seconds 3
        continue
    }
    $usb = (($b | Select-String "USB powered:").Line -match "true")
    $ac = (($b | Select-String "AC powered:").Line -match "true")
    $plugged = ($usb -or $ac)
    $charging = if (($b | Select-String "status:").Line -match "status:\s*(2|5)") { $true } else { $false }
    $active = ($plugged -or $charging)

    if (-not $active -and ($prev -ne $false)) {
        $level = (($b | Select-String "level:").Line -replace "[^0-9]", "")
        $pidValue = ((& $adb shell pidof com.seele.agest 2>$null) -join "").Trim()
        $ver = ((& $adb shell dumpsys package com.seele.agest 2>$null | Select-String "versionName=").Line | Select-Object -First 1)
        $ver = ($ver -replace ".*versionName=", "").Trim()
        $ts = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
        $obj = [ordered]@{
            baseline = $ts
            battery = $level
            pid = $pidValue
            version = $ver
            source = "unplug transition detected by unplug_watch.ps1"
            detectedAt = $ts
        }
        $obj | ConvertTo-Json | Set-Content -LiteralPath $baseline -Encoding UTF8
        Say "baseline recorded at $ts battery=$level pid=$pidValue version=$ver"
    }

    $stateText = if ($active) { "1" } else { "0" }
    Set-Content -LiteralPath $stateFile -Value $stateText -Encoding ASCII
    $prev = $active
    Start-Sleep -Seconds 3
}
