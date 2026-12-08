$svc = Get-Service "icssvc" -ErrorAction SilentlyContinue
if ($svc) { "icssvc=" + $svc.Status } else { "icssvc=missing" }
$t = Get-NetAdapter | Where-Object { $_.Name -match '本地连接|Local Area Connection' } | Select-Object -First 1
if ($t) { "tethering-adapter=" + $t.Name + " " + $t.Status } else { "tethering-adapter=missing" }
