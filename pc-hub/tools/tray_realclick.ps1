Add-Type -AssemblyName UIAutomationClient
Add-Type -AssemblyName UIAutomationTypes
Add-Type @"
using System;
using System.Runtime.InteropServices;
public class TrayInput {
  [DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y);
  [DllImport("user32.dll")] public static extern void mouse_event(uint f, uint dx, uint dy, int data, IntPtr extra);
  [DllImport("user32.dll")] public static extern bool GetCursorPos(out System.Drawing.Point p);
}
"@ -ReferencedAssemblies System.Drawing

$A = [System.Windows.Automation.AutomationElement]
$TS = [System.Windows.Automation.TreeScope]
$root = $A::RootElement

function Get-ByClass([string]$cls) {
    $cond = New-Object System.Windows.Automation.PropertyCondition($A::ClassNameProperty, $cls)
    return $root.FindFirst($TS::Children, $cond)
}

$trays = $root.FindAll($TS::Children, (New-Object System.Windows.Automation.PropertyCondition($A::ClassNameProperty, 'Shell_TrayWnd')))
$chev = $null
foreach ($t in $trays) {
    $all = $t.FindAll($TS::Descendants, [System.Windows.Automation.Condition]::TrueCondition)
    $chev = $all | Where-Object { $_.Current.Name -match '隐藏' } | Select-Object -First 1
    if ($chev) { break }
}
if (-not $chev) { 'no overflow chevron'; exit 1 }
$chev.GetCurrentPattern([System.Windows.Automation.InvokePattern]::Pattern).Invoke()

$fly = $null
for ($i = 0; $i -lt 15; $i++) {
    Start-Sleep -Milliseconds 200
    $fly = Get-ByClass 'TopLevelWindowForOverflowXamlIsland'
    if ($fly) { break }
}
if (-not $fly) { 'overflow flyout did not appear'; exit 2 }

$items = $fly.FindAll($TS::Descendants, [System.Windows.Automation.Condition]::TrueCondition)
"flyout items: $($items.Count)"
$names = @()
foreach ($it in $items) {
    $n = $it.Current.Name
    if ($n) { $names += "[$($it.Current.ClassName)] $n" }
}
$names -join "`n"

$hub = $items | Where-Object { $_.Current.Name -match '米游姬|Miyouji' } | Select-Object -First 1
if (-not $hub) { 'hub icon NOT found in flyout'; exit 3 }
$r = $hub.Current.BoundingRectangle
"hub icon at {0},{1} {2}x{3}" -f $r.X, $r.Y, $r.Width, $r.Height

$old = New-Object System.Drawing.Point
[TrayInput]::GetCursorPos([ref]$old) | Out-Null
$cx = [int]($r.X + $r.Width / 2)
$cy = [int]($r.Y + $r.Height / 2)
[TrayInput]::SetCursorPos($cx, $cy) | Out-Null
Start-Sleep -Milliseconds 250
[TrayInput]::mouse_event(0x0008, 0, 0, 0, [IntPtr]::Zero)   # right down
[TrayInput]::mouse_event(0x0010, 0, 0, 0, [IntPtr]::Zero)   # right up
Start-Sleep -Milliseconds 900

$before = @{}
$topAll = $root.FindAll($TS::Children, [System.Windows.Automation.Condition]::TrueCondition)
foreach ($w in $topAll) { $before[$w.Current.NativeWindowHandle] = $true }
Start-Sleep -Milliseconds 200
$topAll | ForEach-Object {
    $cl = $_.Current.ClassName
    if ($cl -match 'Menu|32768|Qt') { "window: [$cl] [$($_.Current.Name)]" }
}

[TrayInput]::SetCursorPos($old.X, $old.Y) | Out-Null
Write-Output 'done'
