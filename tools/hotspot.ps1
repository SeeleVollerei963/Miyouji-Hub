Add-Type -AssemblyName System.Runtime.WindowsRuntime | Out-Null
[Windows.Networking.NetworkOperators.NetworkOperatorTetheringManager, Windows.Networking.NetworkOperators, ContentType = WindowsRuntime] | Out-Null
[Windows.Networking.Connectivity.NetworkInformation, Windows.Networking.Connectivity, ContentType = WindowsRuntime] | Out-Null

$profile = [Windows.Networking.Connectivity.NetworkInformation]::GetInternetConnectionProfile()
if ($null -eq $profile) { Write-Output "no-internet-profile"; exit }
$mgr = [Windows.Networking.NetworkOperators.NetworkOperatorTetheringManager]::CreateFromConnectionProfile($profile)
Write-Output ("state=" + $mgr.TetheringOperationalState)
Write-Output ("clients=" + $mgr.ClientCount)
$ap = $mgr.GetCurrentAccessPointConfiguration()
Write-Output ("ssid=" + $ap.Ssid)
