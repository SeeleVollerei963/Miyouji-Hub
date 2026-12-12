param([int]$Minutes = 30, [int]$IntervalSec = 30)
$here = Split-Path -Parent $PSScriptRoot
Push-Location $here
try {
  $end = (Get-Date).AddMinutes($Minutes)
  $n = 0
  while ((Get-Date) -lt $end) {
    powershell -NoProfile -ExecutionPolicy Bypass -File "$PSScriptRoot\bridge_sampler.ps1" -Once | Out-Null
    $n++
    Write-Output ("sample {0} at {1}" -f $n, (Get-Date -Format "HH:mm:ss"))
    Start-Sleep -Seconds $IntervalSec
  }
  Write-Output "done $n samples"
} finally { Pop-Location }
