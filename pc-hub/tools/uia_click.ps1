param(
    [string]$Name,
    [string]$Proc = "MiyoujiHub",
    [switch]$List
)
$ErrorActionPreference = "Stop"
Add-Type -AssemblyName UIAutomationClient
Add-Type -AssemblyName UIAutomationTypes
$p = Get-Process -Name $Proc | Select-Object -First 1
$root = [System.Windows.Automation.AutomationElement]::FromHandle($p.MainWindowHandle)
$scope = [System.Windows.Automation.TreeScope]::Descendants
$all = $root.FindAll($scope, [System.Windows.Automation.Condition]::TrueCondition)
if ($List) {
    foreach ($e in $all) {
        $n = $e.Current.Name
        if ($n) { Write-Output ("{0} | {1} | {2}" -f $e.Current.ControlType.ProgrammaticName, $n, $e.Current.AutomationId) }
    }
    return
}
$hit = $null
foreach ($e in $all) {
    if ($e.Current.Name -eq $Name) { $hit = $e; break }
}
if (-not $hit) { throw "element not found: $Name" }
$done = $false
foreach ($pname in @("InvokePattern", "TogglePattern", "SelectionItemPattern")) {
    try {
        $t = [System.Windows.Automation.AutomationPattern]::$pname
        $pat = $hit.GetCurrentPattern($t)
        if ($pname -eq "InvokePattern") { $pat.Invoke() }
        elseif ($pname -eq "TogglePattern") { $pat.Toggle() }
        else { $pat.Select() }
        Write-Output "acted via $pname : $Name"
        $done = $true
        break
    } catch { }
}
if (-not $done) {
    $r = $hit.Current.BoundingRectangle
    Write-Output ("no pattern worked; rect {0},{1} {2}x{3}" -f $r.X, $r.Y, $r.Width, $r.Height)
}
