param([string]$File = "..\..\.shots\hub30.txt", [string]$From = "18:56", [string]$To = "19:27")
$lines = Get-Content $File | Where-Object { $_ -match "2026-12-12 ($From|19:[0-2])" }
$ts = foreach ($l in $lines) {
  if ($l -match "2026-12-12 (\d{2}:\d{2}:\d{2}\.\d{3})") {
    [pscustomobject]@{ t = [datetime]::ParseExact("2026-12-12 $($Matches[1])", "yyyy-MM-dd HH:mm:ss.fff", $null); raw = $l }
  }
}
$opens = ($lines | Where-Object { $_ -match "hub ws open" }).Count
$fails = ($lines | Where-Object { $_ -match "hub fail" }).Count
$maxgap = 0.0; $at = ""
for ($i = 1; $i -lt $ts.Count; $i++) {
  $g = ($ts[$i].t - $ts[$i - 1].t).TotalSeconds
  if ($g -gt $maxgap) { $maxgap = $g; $at = $ts[$i - 1].t.ToString("HH:mm:ss") + " -> " + $ts[$i].t.ToString("HH:mm:ss") }
}
"lines=$($lines.Count) reconnects=$opens fails=$fails"
"max_gap_sec=" + [math]::Round($maxgap, 1) + " at " + $at
"first=" + $ts[0].t.ToString("HH:mm:ss") + " last=" + $ts[-1].t.ToString("HH:mm:ss")
