# 以管理员身份运行：允许局域网访问 P0 桥的 8088 端口（仅专用网络）
# 用法：右键“使用 PowerShell 运行”，或在管理员 PowerShell 中执行：
#   powershell -ExecutionPolicy Bypass -File .\allow_firewall.ps1

$ErrorActionPreference = "Stop"
$ruleName = "Seele Agest P0 Bridge 8088"

$isAdmin = ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole(
    [Security.Principal.WindowsBuiltInRole]::Administrator
)
if (-not $isAdmin) {
    Write-Host "需要管理员权限，正在请求 UAC ..."
    $argList = "-NoProfile -ExecutionPolicy Bypass -File `"$PSCommandPath`""
    Start-Process powershell -Verb RunAs -ArgumentList $argList
    exit
}

$existing = Get-NetFirewallRule -DisplayName $ruleName -ErrorAction SilentlyContinue
if ($existing) {
    Write-Host "规则已存在：$ruleName"
} else {
    New-NetFirewallRule -DisplayName $ruleName -Direction Inbound -Action Allow `
        -Protocol TCP -LocalPort 8088 -Profile Private -Description "Seele Agest P0 local webhook/phone test"
    Write-Host "已添加规则：$ruleName（仅专用网络，TCP 8088）"
}

Write-Host ""
Write-Host "当前 PC IPv4："
Get-NetIPAddress -AddressFamily IPv4 -ErrorAction SilentlyContinue |
    Where-Object { $_.IPAddress -notlike '127.*' -and $_.IPAddress -notlike '169.254.*' } |
    Select-Object IPAddress, InterfaceAlias | Format-Table -AutoSize

Write-Host "手机打开：http://<上面的Wi-Fi IP>:8088/"
Write-Host "如果仍打不开：把当前 Wi-Fi 网络配置改成“专用”，或检查路由器 AP 隔离。"
Read-Host "按回车退出"
