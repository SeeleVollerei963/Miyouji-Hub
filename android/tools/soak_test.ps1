param(
    [int]$Hours = 24,
    [int]$IntervalSeconds = 60
)
$ErrorActionPreference = "Continue"
$root = "C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest"
$adb = "C:\Users\y2463\AppData\Local\Android\Sdk\platform-tools\adb.exe"
$outDir = Join-Path $root "soak"
New-Item -ItemType Directory -Force -Path $outDir | Out-Null
$stamp = Get-Date -Format "yyyyMMdd-HHmmss"
$csv = Join-Path $outDir "soak-$stamp.csv"
$log = Join-Path $outDir "soak-$stamp.log"
"time,pid,battery,temp_c,charging,crash,mem_pss_kb,bridge_ok" | Set-Content $csv -Encoding utf8
$end = (Get-Date).AddHours($Hours)
$samples = 0
$crashes = 0
while ((Get-Date) -lt $end) {
    $now = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    $pidText = (& $adb shell pidof com.seele.agest 2>$null | Out-String).Trim()
    $batt = & $adb shell dumpsys battery 2>$null
    $level = (($batt | Select-String "level:" | Select-Object -First 1) -replace ".*level:\s*", "").Trim()
    $temp = (($batt | Select-String "temperature:" | Select-Object -First 1) -replace ".*temperature:\s*", "").Trim()
    $status = (($batt | Select-String "status:" | Select-Object -First 1) -replace ".*status:\s*", "").Trim()
    $charging = if ($status -in @("2", "5")) { "yes" } else { "no" }
    $mem = ""
    if ($pidText) {
        $mi = & $adb shell dumpsys meminfo com.seele.agest 2>$null
        $line = $mi | Select-String -Pattern '^\s*TOTAL\s+\d+' | Select-Object -First 1
        if ($line -match 'TOTAL\s+(\d+)') { $mem = $matches[1] }
    }
    $crash = ""
    $cb = & $adb logcat -d -b crash -t 200 2>$null
    $hits = $cb | Select-String -Pattern "FATAL EXCEPTION|ANR in com.seele.agest|Process: com.seele.agest" -SimpleMatch:$false
    if ($hits) {
        $crash = ($hits | Select-Object -First 3) -join " | "
        $crash = $crash -replace "[,\r\n]", " "
        $crashes++
        Add-Content $log "[$now] $crash" -Encoding utf8
        & $adb logcat -b crash -c 2>$null | Out-Null
    }
    $bridge = "no"
    try {
        $h = Invoke-RestMethod -Uri "http://127.0.0.1:8088/health" -TimeoutSec 2
        if ($h.ok) { $bridge = "yes" }
    } catch { }
    if (-not $pidText) { Add-Content $log "[$now] PROCESS_DOWN" -Encoding utf8 }
    "$now,$pidText,$level,$temp,$charging,$crash,$mem,$bridge" | Add-Content $csv -Encoding utf8
    $samples++
    if ($samples % 30 -eq 0) { Add-Content $log "[$now] samples=$samples crashes=$crashes" -Encoding utf8 }
    Start-Sleep -Seconds $IntervalSeconds
}
"done samples=$samples crashes=$crashes csv=$csv" | Add-Content $log -Encoding utf8
