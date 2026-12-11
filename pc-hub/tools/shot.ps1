param(
    [string]$Out = "shot.png",
    [string]$Proc = "MiyoujiHub",
    [string]$Mode = "auto"   # auto | screen | print
)
# 注意：PrintWindow(WM_PRINT) 会让被拍窗口在自己的 UI 线程里同步重绘，
# 复杂页面重绘可能 >3s，从而触发中枢的卡顿 watchdog（hang-*.log 误报）。
# 因此默认 auto：窗口在前台且未被遮挡时走屏幕抓取（不打扰目标进程）。
$ErrorActionPreference = "Stop"
Add-Type -AssemblyName System.Drawing
Add-Type @"
using System;
using System.Runtime.InteropServices;
public class W4 {
  [StructLayout(LayoutKind.Sequential)] public struct RECT { public int L, T, R, B; }
  [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h, IntPtr hdc, uint flags);
  [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
  [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll")] public static extern bool IsIconic(IntPtr h);
}
"@
[W4]::SetProcessDPIAware() | Out-Null
$p = Get-Process -Name $Proc -ErrorAction Stop | Select-Object -First 1
$h = $p.MainWindowHandle
if ($h -eq [IntPtr]::Zero) { throw "no main window for $Proc" }
$r = New-Object W4+RECT
[W4]::GetWindowRect($h, [ref]$r) | Out-Null
$w = $r.R - $r.L
$hgt = $r.B - $r.T
if ($Mode -eq "auto") {
    $fg = [W4]::GetForegroundWindow() -eq $h
    $vis = [W4]::IsWindowVisible($h)
    $min = [W4]::IsIconic($h)
    $Mode = if ($vis -and (-not $min)) { "screen" } else { "print" }
}
$bmp = New-Object System.Drawing.Bitmap($w, $hgt)
$g = [System.Drawing.Graphics]::FromImage($bmp)
$ok = $false
if ($Mode -eq "screen") {
    $g.CopyFromScreen($r.L, $r.T, 0, 0, (New-Object System.Drawing.Size($w, $hgt)))
    $ok = $true
} else {
    $hdc = $g.GetHdc()
    $ok = [W4]::PrintWindow($h, $hdc, 2)
    $g.ReleaseHdc($hdc)
    if (-not $ok) { $g.CopyFromScreen($r.L, $r.T, 0, 0, (New-Object System.Drawing.Size($w, $hgt))) }
}
$bmp.Save($Out, [System.Drawing.Imaging.ImageFormat]::Png)
$g.Dispose()
$bmp.Dispose()
Write-Output ("{0} rect={1},{2} {3}x{4} mode={5}" -f $Out, $r.L, $r.T, $w, $hgt, $Mode)
