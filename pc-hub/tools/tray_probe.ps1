param([string]$Item = "复制 Webhook 地址")
$ErrorActionPreference = "Stop"
Add-Type -AssemblyName UIAutomationClient
Add-Type -AssemblyName UIAutomationTypes
Add-Type @"
using System;
using System.Runtime.InteropServices;
public class M {
  [DllImport("user32.dll")] public static extern uint SendInput(uint n, INPUT[] i, int size);
  [DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y);
  [StructLayout(LayoutKind.Sequential)] public struct INPUT { public uint type; public MOUSEINPUT mi; public int p0; public int p1; }
  [StructLayout(LayoutKind.Sequential)] public struct MOUSEINPUT { public int dx; public int dy; public uint mouseData; public uint dwFlags; public uint time; public IntPtr extra; }
}
"@

$script:root = [System.Windows.Automation.AutomationElement]::RootElement

function Find-TrayIcon {
    $all = $script:root.FindAll([System.Windows.Automation.TreeScope]::Descendants, [System.Windows.Automation.Condition]::TrueCondition)
    foreach ($e in $all) {
        if ($e.Current.Name -like "*米游姬*" -and $e.Current.ClassName -like "SystemTray*") { return $e }
    }
    return $null
}

function Find-ByName {
    param([string]$pattern)
    $all = $script:root.FindAll([System.Windows.Automation.TreeScope]::Descendants, [System.Windows.Automation.Condition]::TrueCondition)
    foreach ($e in $all) {
        if ($e.Current.Name -eq $pattern) { return $e }
    }
    return $null
}

$btn = Find-TrayIcon
if (-not $btn) {
    $overflow = Find-ByName "显示隐藏的图标"
    if (-not $overflow) { throw "overflow button not found" }
    $ip = $overflow.GetCurrentPattern([System.Windows.Automation.InvokePattern]::Pattern)
    $ip.Invoke()
    Start-Sleep -Milliseconds 900
    $btn = Find-TrayIcon
}
if (-not $btn) { throw "tray button not found" }
$r = $btn.Current.BoundingRectangle
$cx = [int]($r.X + $r.Width / 2)
$cy = [int]($r.Y + $r.Height / 2)
"button rect=$($r.X),$($r.Y) $($r.Width)x$($r.Height) name=$($btn.Current.Name)"
[M]::SetCursorPos($cx, $cy) | Out-Null
foreach ($f in @(0x0008, 0x0010)) {
    $inp = New-Object M+INPUT
    $inp.type = 0
    $inp.mi.dwFlags = $f
    [M]::SendInput(1, @($inp), [System.Runtime.InteropServices.Marshal]::SizeOf($inp)) | Out-Null
    Start-Sleep -Milliseconds 90
}
Start-Sleep -Milliseconds 800
$target = Find-ByName $Item
if (-not $target) {
    $names = @()
    $all = $script:root.FindAll([System.Windows.Automation.TreeScope]::Descendants, [System.Windows.Automation.Condition]::TrueCondition)
    foreach ($e in $all) {
        try {
            if ($e.Current.ControlType.ProgrammaticName -match "MenuItem") { $names += $e.Current.Name }
        } catch { }
    }
    throw "menu item '$Item' not found; menu items: $($names -join ' | ')"
}
$ip2 = $target.GetCurrentPattern([System.Windows.Automation.InvokePattern]::Pattern)
$ip2.Invoke()
"invoked: $Item"
