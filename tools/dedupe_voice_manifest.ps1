param([switch]$Apply)
$base = "C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\android\app\src\main\assets\voice"
function Norm($s) { return ($s -replace '[\s，。！？、～~…,.!?]', '') }
foreach ($c in @('seele', 'elysia', 'seele_black')) {
  $p = Join-Path $base "$c\manifest.json"
  $m = Get-Content $p -Raw -Encoding utf8 | ConvertFrom-Json
  $groups = @{}
  foreach ($it in $m.lines) {
    $k = Norm $it.text
    if (-not $groups.ContainsKey($k)) { $groups[$k] = New-Object System.Collections.ArrayList }
    [void]$groups[$k].Add([pscustomobject]@{ id = $it.id; file = $it.file })
  }
  $del = New-Object System.Collections.ArrayList
  foreach ($g in $groups.GetEnumerator()) {
    if ($g.Value.Count -le 1) { continue }
    $keep = $g.Value | Where-Object { $_.id -match '^gen_4(1|2)\d$' } | Select-Object -First 1
    if (-not $keep) { $keep = $g.Value[0] }
    foreach ($o in $g.Value) { if ($o.id -ne $keep.id) { [void]$del.Add($o) } }
  }
  if ($del.Count -eq 0) { Write-Host "${c}: no dup"; continue }
  $ids = @($del | ForEach-Object { $_.id })
  $m.lines = @($m.lines | Where-Object { $ids -notcontains $_.id })
  $m.version = [int]$m.version + 1
  Write-Host ("{0}: remove {1} (lines {2} -> {3})" -f $c, ($ids -join ','), ($ids.Count + $m.lines.Count), $m.lines.Count)
  if ($Apply) {
    ($m | ConvertTo-Json -Depth 10) | Set-Content $p -Encoding utf8
    foreach ($d in $del) {
      $f = Join-Path (Split-Path $p) $d.file
      if (Test-Path $f) { Remove-Item $f -Force }
    }
  }
}