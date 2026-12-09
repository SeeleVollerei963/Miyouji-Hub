param(
    [string]$Proc = "MiyoujiHub",
    [ValidateSet("show", "hide", "get")] [string]$Action = "get"
)
$ErrorActionPreference = "Stop"
Add-Type @"
using System; using System.Text; using System.Collections.Generic; using System.Runtime.InteropServices;
public class E {
  public delegate bool Cb(IntPtr h, IntPtr l);
  [DllImport("user32.dll")] public static extern bool EnumWindows(Cb cb, IntPtr l);
  [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
  [DllImport("user32.dll")] public static extern int GetWindowText(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll")] public static extern int GetClassName(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c);
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  public static List<IntPtr> ByPid(uint pid) {
    var outl = new List<IntPtr>();
    EnumWindows((h, l) => { uint p; GetWindowThreadProcessId(h, out p); if (p == pid) outl.Add(h); return true; }, IntPtr.Zero);
    return outl;
  }
  public static string Text(IntPtr h) { var sb = new StringBuilder(256); GetWindowText(h, sb, 256); return sb.ToString(); }
  public static string Cls(IntPtr h) { var sb = new StringBuilder(256); GetClassName(h, sb, 256); return sb.ToString(); }
}
"@
$p = Get-Process -Name $Proc | Select-Object -First 1
$wins = [E]::ByPid([uint32]$p.Id) | ForEach-Object { [pscustomobject]@{ H = $_; Title = [E]::Text($_); Cls = [E]::Cls($_); Visible = [E]::IsWindowVisible($_) } }
$win = $wins | Where-Object { $_.Cls -like "*HubWindow*" -or $_.Title -like "*米游姬*" } | Select-Object -First 1
if (-not $win) { $win = $wins | Where-Object { $_.Title -ne "" } | Select-Object -First 1 }
if (-not $win) { throw "window not found for $Proc" }
switch ($Action) {
    "show" { [E]::ShowWindow($win.H, 9) | Out-Null; [E]::SetForegroundWindow($win.H) | Out-Null; Start-Sleep -Milliseconds 600 }
    "hide" { [E]::ShowWindow($win.H, 0) | Out-Null }
}
Write-Output ("{0}|{1}|{2}|visible={3}" -f $win.H, $win.Cls, $win.Title, $win.Visible)
