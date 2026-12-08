# 24h soak monitor: phone battery/memory/crash + PC services.
# Runs every 5 minutes while the PC is on; survives only as long as the PC.
$ErrorActionPreference = "SilentlyContinue"
$mutex = New-Object System.Threading.Mutex($false, "Global\SeeleAgestSoakMonitor")
if (-not $mutex.WaitOne(0)) { exit }
$pidPath = Join-Path $PSScriptRoot "soak_monitor.pid"
Set-Content -LiteralPath $pidPath -Value $PID -Encoding ASCII
$root = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
$adb = "C:\Users\y2463\AppData\Local\Android\Sdk\platform-tools\adb.exe"
$dir = $PSScriptRoot
$csv = Join-Path $dir "soak_phone.csv"
$log = Join-Path $dir "soak_monitor.log"
$pkg = "com.seele.agest"
$alerts = Join-Path $dir "soak_alerts.log"
$lastStaleAlert = [datetime]::MinValue

function Append-Log([string]$msg) {
    $line = "{0} {1}" -f (Get-Date -Format "yyyy-MM-dd HH:mm:ss"), $msg
    Add-Content -LiteralPath $log -Value $line -Encoding UTF8
}

if (-not (Test-Path $csv)) {
    Set-Content -LiteralPath $csv -Value "time,battery,temp,charging,mem_total_kb,mem_used_kb,pid,version,crash,ports" -Encoding UTF8
}

Append-Log "monitor start root=$root"

$watchdogPidPath = Join-Path $root "p0\bridge_watchdog.pid"

while ($true) {
    $now = Get-Date -Format "yyyy-MM-dd HH:mm:ss"

    $watchdogAlive = $false
    if (Test-Path $watchdogPidPath) {
        $watchdogPid = 0
        [int]::TryParse((Get-Content $watchdogPidPath -ErrorAction SilentlyContinue), [ref]$watchdogPid) | Out-Null
        if ($watchdogPid -gt 0) {
            $watchdogProc = Get-CimInstance Win32_Process -Filter "ProcessId=$watchdogPid" -ErrorAction SilentlyContinue
            if ($watchdogProc -and $watchdogProc.CommandLine -like "*-File*bridge_watchdog.ps1*") {
                $watchdogAlive = $true
            }
        }
    }
    if (-not $watchdogAlive) {
        Start-Process -FilePath "C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe" `
            -ArgumentList @(
                "-NoProfile", "-WindowStyle", "Hidden", "-ExecutionPolicy", "Bypass",
                "-File", "$root\p0\bridge_watchdog.ps1"
            ) -WindowStyle Hidden
        Append-Log "watchdog missing; restart requested"
    }
    $ports = @(8088, 9880, 9881) | ForEach-Object {
        if (Get-NetTCPConnection -LocalPort $_ -State Listen -ErrorAction SilentlyContinue) { "1" } else { "0" }
    }
    $portStr = $ports -join ""

    $battery = ""; $temp = ""; $charging = ""
    $memTotal = ""; $memUsed = ""; $pidValue = ""; $version = ""; $crash = "0"

    if (Test-Path $adb) {
        $dev = & $adb get-state 2>$null
        if ($dev -match "device") {
            $b = & $adb shell dumpsys battery 2>$null
            $battery = (($b | Select-String "level:").Line -replace "[^0-9]", "")
            $temp = (($b | Select-String "temperature:").Line -replace "[^0-9]", "")
            $charging = if (($b | Select-String "status:").Line -match "2|5") { "1" } else { "0" }
            $m = & $adb shell dumpsys meminfo $pkg 2>$null
            $mi = & $adb shell cat /proc/meminfo 2>$null
            $memTotal = (($mi | Select-String "MemTotal:").Line -replace "[^0-9]", "")
            $mtext = $m -join "`n"
            $memUsed = if ($mtext -match "TOTAL:\s+(\d+)") { $matches[1] } else { "" }
            $pidValue = ((& $adb shell pidof $pkg 2>$null) -join "").Trim()
            if ([string]::IsNullOrWhiteSpace($pidValue)) {
                & $adb shell monkey -p $pkg -c android.intent.category.LAUNCHER 1 2>$null | Out-Null
                Start-Sleep -Seconds 3
                $pidValue = ((& $adb shell pidof $pkg 2>$null) -join "").Trim()
                Append-Log "app not running; restart requested pid=$pidValue"
            }
            $version = ((& $adb shell dumpsys package $pkg 2>$null | Select-String "versionName=").Line | Select-Object -First 1)
            $version = ($version -replace ".*versionName=", "").Trim()
            $logcat = & $adb logcat -d -t 800 2>$null
            if ($logcat | Select-String "FATAL EXCEPTION|ANR in com.seele.agest|Process: com.seele.agest.*died") {
                $crash = "1"
                Append-Log "CRASH detected"
                & $adb logcat -d -t 800 2>$null | Select-String "FATAL EXCEPTION|ANR in com.seele.agest|Process: com.seele.agest" |
                    Out-File -LiteralPath (Join-Path $dir "crash.log") -Append -Encoding UTF8
            }
            # 手机侧 soak.log 每轮抓一份，PC 关机前的记录也能留下
            & $adb pull "/sdcard/Android/data/$pkg/files/soak.log" (Join-Path $dir "soak_phone.log") 2>$null | Out-Null
            $phoneLog = Join-Path $dir "soak_phone.log"
            if (Test-Path $phoneLog) {
                $lastLine = Get-Content -LiteralPath $phoneLog -Tail 1 -ErrorAction SilentlyContinue
                if ($lastLine -match "^(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})") {
                    try {
                        $lastAt = [datetime]::ParseExact($matches[1], "yyyy-MM-dd HH:mm:ss", $null)
                        $ageMin = [int]((Get-Date) - $lastAt).TotalMinutes
                        if ($ageMin -ge 10 -and ((Get-Date) - $lastStaleAlert).TotalMinutes -ge 30) {
                            $lastStaleAlert = Get-Date
                            $msg = "WARN soak.log stale ageMin=$ageMin last=$lastLine"
                            Append-Log $msg
                            Add-Content -LiteralPath $alerts -Value ("{0} {1}" -f $now, $msg) -Encoding UTF8
                        }
                    } catch { }
                }
            }
        }
    }

    $prevPid = ""
    $lastCsv = Get-Content -LiteralPath $csv -Tail 1 -ErrorAction SilentlyContinue
    if ($lastCsv -match "^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2},[^,]*,[^,]*,[^,]*,([^,]*),([^,]*),(\d+),") {
        $prevPid = $matches[3]
    }
    if ($prevPid -and $pidValue -and $prevPid -ne $pidValue) {
        $msg = "app pid changed prev=$prevPid new=$pidValue"
        Append-Log $msg
        Add-Content -LiteralPath $alerts -Value ("{0} {1}" -f $now, $msg) -Encoding UTF8
    }

    $row = "$now,$battery,$temp,$charging,$memTotal,$memUsed,$pidValue,$version,$crash,$portStr"
    Add-Content -LiteralPath $csv -Value $row -Encoding UTF8
    Append-Log "sample $row"
    Start-Sleep -Seconds 300
}
