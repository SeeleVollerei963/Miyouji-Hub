param(
  [string]$Adb = "C:\Users\y2463\AppData\Local\Android\Sdk\platform-tools\adb.exe",
  [string]$Pkg = "com.seele.agest",
  [string]$Hub = "http://127.0.0.1:8088",
  [int]$WaitSec = 12
)

# 语音回归：唤醒 / ASR 链路 / 事件播报 / 角色语音包 / TTS 兜底 / 中枢链路
# 真机 ASR 识别需要真实说话，本脚本覆盖「可无音频复现」的部分，识别准确率仍需人工。

$ErrorActionPreference = "Continue"
$results = @()

function Add-Result($name, $ok, $detail) {
  $script:results += [pscustomobject]@{ Case = $name; Pass = [bool]$ok; Detail = $detail }
  $mark = if ($ok) { "PASS" } else { "FAIL" }
  Write-Host ("[{0}] {1}  {2}" -f $mark, $name, $detail)
}

function Invoke-Adb([string[]]$argsList) {
  & $Adb @argsList 2>&1 | Out-String
}

function Restart-App([string[]]$extras) {
  Invoke-Adb @("shell", "am", "force-stop", $Pkg) | Out-Null
  Start-Sleep -Milliseconds 400
  Invoke-Adb @("shell", "logcat", "-c") | Out-Null
  $am = @("shell", "am", "start", "-n", "$Pkg/.MainActivity") + $extras
  Invoke-Adb $am | Out-Null
  Start-Sleep -Seconds $WaitSec
}

function Get-Log { Invoke-Adb @("shell", "logcat", "-d", "-v", "brief") }

# 0. 中枢在线
try {
  $h = Invoke-RestMethod -Uri "$Hub/health" -TimeoutSec 5
  Add-Result "hub-health" ($h.ok -eq $true) ("clients=" + $h.clients + " ws=" + $h.ws_port)
} catch {
  Add-Result "hub-health" $false $_.Exception.Message
}

# 1. 唤醒入口（listen extra 走和通知唤醒同一条函数）
Restart-App @("--ez", "listen", "true")
$log = Get-Log
Add-Result "wake/listen" ($log -match "conversation enter trigger=") `
  (($log -split "`n" | Select-String -Pattern "conversation enter|asr" | Select-Object -First 2) -join " | ")

# 2. 角色语音包：关怀句
Restart-App @("--ez", "careTest", "cold")
$log = Get-Log
Add-Result "voicepack-care" ($log -match "standby playing") `
  ((($log -split "`n" | Select-String -Pattern "voice lookup|standby playing" | Select-Object -First 2) -join " | "))

# 3. 事件播报：本地测试事件
Restart-App @("--ez", "testEvent", "true")
$log = Get-Log
Add-Result "event-voice" (($log -match "voice take ev=") -or ($log -match "standby playing")) `
  ((($log -split "`n" | Select-String -Pattern "voice take ev=|standby playing|quiet" | Select-Object -First 2) -join " | "))

# 4. 中枢自动化事件（规则播报）
Invoke-Adb @("shell", "logcat", "-c") | Out-Null
try {
  $body = @{ title = "语音回归"; content = "自动化播报检查" } | ConvertTo-Json -Compress
  $bytes = [Text.Encoding]::UTF8.GetBytes($body)
  $r = Invoke-RestMethod -Uri "$Hub/automation/starrail" -Method Post -Body $bytes -ContentType "application/json; charset=utf-8" -TimeoutSec 8
  Start-Sleep -Seconds 8
  $log = Get-Log
  Add-Result "hub-automation" (($log -match "voice rule=") -or ($log -match "automation dedupe")) `
    ("ok=" + $r.ok + " " + ((($log -split "`n" | Select-String -Pattern "voice rule=|automation dedupe" | Select-Object -First 1) -join "")))
} catch {
  Add-Result "hub-automation" $false $_.Exception.Message
}

# 5. TTS / 本地播报兜底
Invoke-Adb @("shell", "logcat", "-c") | Out-Null
Invoke-Adb @("shell", "am", "start", "-n", "$Pkg/.MainActivity", "--es", "speakText", "语音回归测试") | Out-Null
Start-Sleep -Seconds 10
$log = Get-Log
Add-Result "speak-local" (($log -match "standby playing") -or ($log -match "tts")) `
  ((($log -split "`n" | Select-String -Pattern "standby playing|tts|speak" | Select-Object -First 2) -join " | "))

# 6. 中枢链路仍在
try {
  $h2 = Invoke-RestMethod -Uri "$Hub/health" -TimeoutSec 5
  $log2 = Get-Log
  Add-Result "hub-link" (($log2 -match "hub ws open") -or ($h2.clients -ge 1)) ("clients=" + $h2.clients)
} catch {
  Add-Result "hub-link" $false $_.Exception.Message
}

$pass = ($results | Where-Object { $_.Pass }).Count
Write-Host ""
Write-Host ("完成：{0}/{1} 通过" -f $pass, $results.Count)
if ($pass -ne $results.Count) { exit 1 }
