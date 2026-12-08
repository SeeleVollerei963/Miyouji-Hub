# 把移动热点强制切到 2.4GHz（ESP32 只支持 2.4G）
Add-Type -AssemblyName System.Runtime.WindowsRuntime | Out-Null
$null = [Windows.Networking.NetworkOperators.NetworkOperatorTetheringManager, Windows.Networking.NetworkOperators, ContentType = WindowsRuntime]
$null = [Windows.Networking.NetworkOperators.NetworkOperatorTetheringAccessPointConfiguration, Windows.Networking.NetworkOperators, ContentType = WindowsRuntime]
$null = [Windows.Networking.NetworkOperators.TetheringWiFiBand, Windows.Networking.NetworkOperators, ContentType = WindowsRuntime]
$null = [Windows.Networking.Connectivity.NetworkInformation, Windows.Networking.Connectivity, ContentType = WindowsRuntime]

$profile = [Windows.Networking.Connectivity.NetworkInformation]::GetInternetConnectionProfile()
$mgr = [Windows.Networking.NetworkOperators.NetworkOperatorTetheringManager]::CreateFromConnectionProfile($profile)
$cfg = $mgr.GetCurrentAccessPointConfiguration()
Write-Output ("before: band=" + $cfg.Band + " ssid=" + $cfg.Ssid)

try {
  $cfg.Band = [Windows.Networking.NetworkOperators.TetheringWiFiBand]::TwoPointFourGigahertz
  $op = $mgr.ConfigureAccessPointAsync($cfg)
  for ($i = 0; $i -lt 20; $i++) { Start-Sleep -Milliseconds 400; if ($op.Status -ne 'Started') { break } }
  Start-Sleep -Seconds 2
  Write-Output "configured: ok"
} catch {
  Write-Output ("configure failed: " + $_.Exception.Message)
}

$cfg2 = $mgr.GetCurrentAccessPointConfiguration()
Write-Output ("after: band=" + $cfg2.Band + " ssid=" + $cfg2.Ssid + " state=" + $mgr.TetheringOperationalState)
