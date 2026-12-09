param([int]$X, [int]$Y, [string]$Proc = "MiyoujiHub")
$ErrorActionPreference = "Stop"
Add-Type @"
using System;
using System.Runtime.InteropServices;
public class P {
  [DllImport("user32.dll")] public static extern IntPtr PostMessage(IntPtr h, uint m, IntPtr w, IntPtr l);
}
"@
$p = Get-Process -Name $Proc | Select-Object -First 1
$h = $p.MainWindowHandle
$lp = [IntPtr](($Y -shl 16) -bor ($X -band 0xFFFF))
[P]::PostMessage($h, 0x0201, [IntPtr]1, $lp) | Out-Null
Start-Sleep -Milliseconds 60
[P]::PostMessage($h, 0x0202, [IntPtr]0, $lp) | Out-Null
Write-Output "posted click $X,$Y"
