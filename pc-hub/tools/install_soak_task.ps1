# 注册/更新“每日 soak 汇总”计划任务（当前用户，无需管理员）。
# 用法：powershell -NoProfile -ExecutionPolicy Bypass -File tools\install_soak_task.ps1
param(
    [string]$TaskName = 'MiyoujiHub-SoakReport',
    [string]$At = '04:10'
)
$ErrorActionPreference = 'Stop'

$tools = Split-Path -Parent $MyInvocation.MyCommand.Path
$hub = Split-Path -Parent $tools
$py = (Get-Command python -ErrorAction Stop).Source
$script = Join-Path $tools 'soak_daily.py'
if (-not (Test-Path $script)) { throw "missing $script" }

$tr = '"{0}" "{1}"' -f $py, $script
# 先删再建，保证改了时间/路径也能覆盖；任务不存在时 schtasks 会报错，忽略即可
$old = $ErrorActionPreference
$ErrorActionPreference = 'Continue'
schtasks /Delete /TN $TaskName /F 2>&1 | Out-Null
schtasks /Create /TN $TaskName /TR $tr /SC DAILY /ST $At /F 2>&1 | Out-Null
$rc = $LASTEXITCODE
$ErrorActionPreference = $old
if ($rc -ne 0) { throw "schtasks create failed: $rc" }
schtasks /Query /TN $TaskName /V /FO LIST | Select-String 'TaskName|Next Run Time|Status|Task To Run'
Write-Output "installed: $TaskName at $At -> $py $script"
