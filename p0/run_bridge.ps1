param(
    [int]$Port = 8088,
    [string]$Token = "seele-p0"
)

$env:P0_PORT = "$Port"
$env:P0_TOKEN = $Token
$py = "python"
if (Get-Command python -ErrorAction SilentlyContinue) { $py = "python" }
elseif (Get-Command py -ErrorAction SilentlyContinue) { $py = "py" }

Write-Host "Starting Seele P0 bridge on port $Port ..."
$ips = Get-NetIPAddress -AddressFamily IPv4 -ErrorAction SilentlyContinue |
    Where-Object { $_.IPAddress -notlike '127.*' -and $_.IPAddress -notlike '169.254.*' } |
    Select-Object -ExpandProperty IPAddress
$ips = @($ips | Sort-Object -Unique)
if ($ips) {
    Write-Host "Available PC IPv4: $($ips -join ', ')"
    Write-Host "Phone URL: http://$($ips[0]):$Port/?token=$Token  (use the Wi-Fi one, not 127.0.0.1)"
} else {
    Write-Host "Phone URL: http://<PC-LAN-IP>:$Port/?token=$Token"
}
& $py "$PSScriptRoot\server.py"
