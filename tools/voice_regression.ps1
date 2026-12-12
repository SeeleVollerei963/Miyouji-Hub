param(
  [string]$Adb = "C:\Users\y2463\AppData\Local\Android\Sdk\platform-tools\adb.exe",
  [string]$Pkg = "com.seele.agest",
  [string]$Hub = "http://127.0.0.1:8088",
  [int]$WaitSec = 12
)

$ErrorActionPreference = "Continue"
$script:results = @()

function Add-Result($name, $ok, $detail) {
  $script:results += [pscustomobject]@{ Case=$name; Pass=[bool]$ok; Detail=$detail }
  $mark = "FAIL"; if ($ok) { $mark = "PASS" }
  Write-Host ("[{0}] {1}  {2}" -f $mark, $name, $detail)
}
function Invoke-Adb([string[]]$a) { & $Adb @a 2>&1 | Out-String }
function Get-Log { Invoke-Adb @("shell","logcat","-d","-v","brief") }
function Restart-App([string[]]$extras) {
  Invoke-Adb @("shell","am","force-stop",$Pkg) | Out-Null
  Start-Sleep -Milliseconds 500
  Invoke-Adb @("shell","logcat","-c") | Out-Null
  $am = @("shell","am","start","-n","$Pkg/.MainActivity") + $extras
  Invoke-Adb $am | Out-Null
  Start-Sleep -Seconds $WaitSec
}
function Add-Case($name, $pattern, $extraWait=0) {
  if ($extraWait -gt 0) { Start-Sleep -Seconds $extraWait }
  $log = Get-Log
  $ok = $log -match $pattern
  $hit = (($log -split "`n") | Select-String -Pattern $pattern | Select-Object -First 2) -join " | "
  Add-Result $name $ok $hit
}

try {
  $h = Invoke-RestMethod -Uri "$Hub/health" -TimeoutSec 5
  Add-Result "hub-health" ($h.ok -eq $true) ("clients=" + $h.clients + " ws=" + $h.ws_port)
} catch { Add-Result "hub-health" $false $_.Exception.Message }

Restart-App @("--ez","listen","true")
Add-Case "wake/listen" "conversation enter trigger=|listen begin active=" 2

Restart-App @("--es","careTest","cold")
Add-Case "voicepack-care" "standby playing|voice play fixed"

Restart-App @("--ez","testEvent","true")
Add-Case "event-voice" "standby playing|voice take ev="

Restart-App @()
$body = '{"title":"语音回归","content":"自动化播报检查"}'
try {
  $r = Invoke-RestMethod -Method Post -Uri "$Hub/automation/starrail" -Body ([Text.Encoding]::UTF8.GetBytes($body)) -ContentType "application/json; charset=utf-8" -TimeoutSec 8
  Start-Sleep -Seconds 6
  $log = Get-Log
  $ok = (($log -match "voice rule=") -or ($log -match "voice take ev=") -or ($log -match "automation dedupe"))
  $hit = (($log -split "`n") | Select-String -Pattern "voice rule=|voice take ev=|automation dedupe" | Select-Object -First 1) -join ""
  Add-Result "hub-automation" $ok ("ok=" + $r.ok + " " + $hit)
} catch { Add-Result "hub-automation" $false $_.Exception.Message }

Restart-App @("--es","speakText","外面有点冷，记得添件外套。")
Add-Case "speak-local" "standby playing|tts|voice play" 2

Restart-App @("--ez","wake","true")
Add-Case "wake-word" "conversation enter trigger=" 2

Restart-App @("--ez","chargePreview","true")
Add-Case "charge-voice" "standby playing|charge preview" 2

Restart-App @("--es","speakLine","钓鱼结束了，收获怎么样？")
Add-Case "speak-line" "voice lookup|voice play fixed" 2

try {
  $h2 = Invoke-RestMethod -Uri "$Hub/health" -TimeoutSec 5
  Add-Result "hub-link" ($h2.clients -ge 1) ("clients=" + $h2.clients)
} catch { Add-Result "hub-link" $false $_.Exception.Message }

$pass = ($script:results | Where-Object { $_.Pass }).Count
$total = $script:results.Count
Write-Host ""
Write-Host ("完成：{0}/{1} 通过" -f $pass, $total)
if ($pass -lt $total) { exit 1 } else { exit 0 }
