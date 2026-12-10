# Register/update the daily soak report task for the current user (no admin needed).
# Usage: powershell -NoProfile -ExecutionPolicy Bypass -File tools\install_soak_task.ps1 [-At 04:10]
# Uses /XML so StartWhenAvailable is set: if the PC is off at 04:10, the run happens after next boot.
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

$start = [datetime]::Today.Add([timespan]::Parse($At))
$user = "$env:USERDOMAIN\$env:USERNAME"
$xml = @"
<?xml version="1.0" encoding="UTF-16"?>
<Task version="1.2" xmlns="http://schemas.microsoft.com/windows/2004/02/mit/task">
  <RegistrationInfo><Description>MiyoujiHub soak report (daily $At)</Description></RegistrationInfo>
  <Triggers><CalendarTrigger><StartBoundary>$($start.ToString('yyyy-MM-ddTHH:mm:ss'))</StartBoundary><Enabled>true</Enabled><ScheduleByDay><DaysInterval>1</DaysInterval></ScheduleByDay></CalendarTrigger></Triggers>
  <Principals><Principal id="Author"><UserId>$user</UserId><LogonType>InteractiveToken</LogonType><RunLevel>LeastPrivilege</RunLevel></Principal></Principals>
  <Settings>
    <StartWhenAvailable>true</StartWhenAvailable>
    <MultipleInstancesPolicy>IgnoreNew</MultipleInstancesPolicy>
    <DisallowStartIfOnBatteries>false</DisallowStartIfOnBatteries>
    <StopIfGoingOnBatteries>false</StopIfGoingOnBatteries>
    <AllowHardTerminate>true</AllowHardTerminate>
    <ExecutionTimeLimit>PT1H</ExecutionTimeLimit>
    <Enabled>true</Enabled>
  </Settings>
  <Actions Context="Author"><Exec><Command>$py</Command><Arguments>"$script"</Arguments><WorkingDirectory>$hub</WorkingDirectory></Exec></Actions>
</Task>
"@

$tmp = Join-Path $env:TEMP 'miyouji_soak_task.xml'
[IO.File]::WriteAllText($tmp, $xml, [Text.Encoding]::Unicode)

$old = $ErrorActionPreference
$ErrorActionPreference = 'Continue'
schtasks /Delete /TN $TaskName /F 2>&1 | Out-Null
schtasks /Create /TN $TaskName /XML $tmp /F 2>&1 | Out-Null
$rc = $LASTEXITCODE
$ErrorActionPreference = $old
Remove-Item $tmp -ErrorAction SilentlyContinue
if ($rc -ne 0) { throw "schtasks create failed: $rc" }

schtasks /Query /TN $TaskName /V /FO LIST | Select-String 'TaskName|Next Run Time|Status|Task To Run'
$confirm = [xml](schtasks /Query /TN $TaskName /XML | Out-String)
$swa = $confirm.Task.Settings.StartWhenAvailable
Write-Output "installed: $TaskName at $At -> $py $script ; StartWhenAvailable=$swa"
