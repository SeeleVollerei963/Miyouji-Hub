$ErrorActionPreference = 'Continue'
$base = 'C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\docs\v2\pages'
New-Item -ItemType Directory -Force -Path $base | Out-Null

$sp = New-Object System.IO.Ports.SerialPort 'COM3', 921600, 'None', 8, 'One'
$sp.ReadTimeout = 500
$sp.Open()
Start-Sleep -Milliseconds 500
while ($sp.BytesToRead -gt 0) { [void]$sp.ReadExisting() }

function Dump-Fb($path) {
  $sp.Write("G`n")
  $ms = New-Object System.IO.MemoryStream
  $buf = New-Object byte[] 16384
  $end = (Get-Date).AddSeconds(150)
  $target = 411800
  while ((Get-Date) -lt $end) {
    $n = 0
    try { $n = $sp.Read($buf, 0, $buf.Length) } catch { $n = 0 }
    if ($n -gt 0) { $ms.Write($buf, 0, $n) } else { Start-Sleep -Milliseconds 5 }
    if ($ms.Length -ge ($target + 64)) { break }
  }
  $bytes = $ms.ToArray()
  if ($bytes.Length -lt $target) {
    # 再等一会儿补齐
    $end2 = (Get-Date).AddSeconds(40)
    while ((Get-Date) -lt $end2 -and $ms.Length -lt ($target + 64)) {
      $n = 0
      try { $n = $sp.Read($buf, 0, $buf.Length) } catch { $n = 0 }
      if ($n -gt 0) { $ms.Write($buf, 0, $n) } else { Start-Sleep -Milliseconds 5 }
    }
    $bytes = $ms.ToArray()
  }
  [System.IO.File]::WriteAllBytes($path, $bytes)
  return $bytes.Length
}

$names = @('face', 'resin', 'event', 'voice', 'skin')
for ($k = 0; $k -lt 5; $k++) {
  if ($k -gt 0) { $sp.Write("p`n"); Start-Sleep -Milliseconds 900 }
  $len = Dump-Fb (Join-Path $base ("{0}-{1}.bin" -f $k, $names[$k]))
  "$($names[$k]) $len"
  Start-Sleep -Milliseconds 300
}

$sp.Write("s`n"); Start-Sleep -Milliseconds 900
$len = Dump-Fb (Join-Path $base 'selftest.bin')
"selftest $len"

$sp.Close()
"done"
