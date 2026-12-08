# Keep the Seele PC services alive without a DSH/terminal job.
# Started hidden by start_services.vbs at logon; checks every 20 seconds.
$ErrorActionPreference = "SilentlyContinue"
$mutex = New-Object System.Threading.Mutex($false, "Global\SeeleAgestWatchdog")
if (-not $mutex.WaitOne(0)) { exit }
$root = Split-Path $PSScriptRoot -Parent
Set-Content -LiteralPath (Join-Path $PSScriptRoot "bridge_watchdog.pid") -Value $PID -Encoding ASCII
$bridgePython = "C:\Users\y2463\AppData\Local\Programs\Python\Python312\pythonw.exe"
$ttsPython = "C:\Users\y2463\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\pythonw.exe"
$asrPython = "D:\GPT-SoVITS-v2pro-20250604\GPT-SoVITS-v2pro-20250604\runtime\pythonw.exe"

function Test-Listening([int]$port) {
    return [bool](Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue)
}

while ($true) {
    if (-not (Test-Listening 8088)) {
        $env:P0_PORT = "8088"
        $env:P0_TOKEN = "seele-p0-9x7k2m"
        $env:P0_TTS_URL = "http://117.50.183.7:9871"
        $env:P0_TTS_PROTOCOL = "v2"
        $env:P0_TTS_REF = "/workspace/elysia_sovits/wavs/0004.wav"
        $env:P0_TTS_PROMPT = "好想要毛茸茸的抱枕哦，去找菲莉丝借一下罐头吧"
        Start-Process -FilePath $bridgePython `
            -ArgumentList @("`"$root\p0\bridge\server.py`"") `
            -WorkingDirectory $root -WindowStyle Hidden
    }

    if ((Test-Path $ttsPython) -and -not (Test-Listening 9880)) {
        Start-Process -FilePath $ttsPython `
            -ArgumentList @("`"$root\p0\tts_server.py`"") `
            -WorkingDirectory $root -WindowStyle Hidden
    }

    if ((Test-Path $asrPython) -and -not (Test-Listening 9881)) {
        $asrRunning = Get-CimInstance Win32_Process -Filter "Name='pythonw.exe'" |
            Where-Object { $_.CommandLine -like "*asr_server.py*" }
        if (-not $asrRunning) {
            $env:P0_ASR_MODEL = "small"
            $env:P0_ASR_DEVICE = "cuda"
            $env:P0_ASR_COMPUTE = "float16"
            Start-Process -FilePath $asrPython `
                -ArgumentList @("`"$root\p0\asr\asr_server.py`"", "--host", "127.0.0.1", "--port", "9881") `
                -WorkingDirectory $root -WindowStyle Hidden `
                -RedirectStandardOutput "$root\docs\asr_watchdog.out.log" `
                -RedirectStandardError "$root\docs\asr_watchdog.err.log"
        }
    }

    $monitorPidFile = "$root\p0\soak\soak_monitor.pid"
    $monitorAlive = $false
    if (Test-Path $monitorPidFile) {
        $monitorPid = 0
        [int]::TryParse((Get-Content $monitorPidFile -ErrorAction SilentlyContinue), [ref]$monitorPid) | Out-Null
        if ($monitorPid -gt 0) {
            $monitorProc = Get-CimInstance Win32_Process -Filter "ProcessId=$monitorPid" -ErrorAction SilentlyContinue
            if ($monitorProc -and $monitorProc.CommandLine -like "*-File*soak_monitor.ps1*") {
                $monitorAlive = $true
            }
        }
    }
    if (-not $monitorAlive) {
        Start-Process -FilePath "C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe" `
            -ArgumentList @(
                "-NoProfile", "-WindowStyle", "Hidden", "-ExecutionPolicy", "Bypass",
                "-File", "$root\p0\soak\soak_monitor.ps1"
            ) -WindowStyle Hidden
    }

    Start-Sleep -Seconds 20
}
