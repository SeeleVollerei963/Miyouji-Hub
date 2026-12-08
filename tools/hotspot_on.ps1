# 打开 Windows 移动热点（WinRT），输出状态与客户端数
Add-Type -AssemblyName System.Runtime.WindowsRuntime | Out-Null
$null = [Windows.Networking.NetworkOperators.NetworkOperatorTetheringManager, Windows.Networking.NetworkOperators, ContentType = WindowsRuntime]
$null = [Windows.Networking.Connectivity.NetworkInformation, Windows.Networking.Connectivity, ContentType = WindowsRuntime]

$profile = [Windows.Networking.Connectivity.NetworkInformation]::GetInternetConnectionProfile()
if (-not $profile) { Write-Output "no-internet-profile"; exit 1 }

$mgr = [Windows.Networking.NetworkOperators.NetworkOperatorTetheringManager]::CreateFromConnectionProfile($profile)
$cfg = $mgr.GetCurrentAccessPointConfiguration()
Write-Output ("ssid=" + $cfg.Ssid)
Write-Output ("state=" + $mgr.TetheringOperationalState)

if ($mgr.TetheringOperationalState -ne 'On') {
  $op = $mgr.StartTetheringAsync()
  # 等异步完成（最多 15 秒）
  for ($i = 0; $i -lt 30; $i++) {
    Start-Sleep -Milliseconds 500
    if ($op.Status -ne 'Started') { break }
  }
  Start-Sleep -Seconds 2
}

Write-Output ("state=" + $mgr.TetheringOperationalState)
$count = ($mgr.GetCurrentAccessPointConfiguration()).Ssid
$clients = ($mgr.GetTetheringClients()).Count
Write-Output ("clients=" + $clients)
