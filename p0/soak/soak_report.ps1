# Summarize the 24h soak evidence from the phone log and PC CSV.
param([string]$Since = "")
$ErrorActionPreference = "SilentlyContinue"
$sinceAt = if ($Since) { [datetime]::Parse($Since) } else { [datetime]::MinValue }
$dir = $PSScriptRoot
$phone = Join-Path $dir "soak_phone.log"
$csv = Join-Path $dir "soak_phone.csv"
$out = Join-Path $dir "soak_report.txt"

if (-not (Test-Path $phone)) {
    "No phone log yet: $phone" | Set-Content -LiteralPath $out -Encoding UTF8
    exit
}

$lines = Get-Content -LiteralPath $phone
$times = New-Object System.Collections.Generic.List[datetime]
$alarmTimes = New-Object System.Collections.Generic.List[datetime]
$alarms = 0
$snapshots = 0
$batteries = New-Object System.Collections.Generic.List[int]
$heaps = New-Object System.Collections.Generic.List[int]
$bridges = @{}
$services = 0
$appStarts = 0
$ttsFallbacks = 0

foreach ($line in $lines) {
    $lineAt = $null
    if ($line -match "^(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})") {
        $lineAt = [datetime]::ParseExact($matches[1], "yyyy-MM-dd HH:mm:ss", $null)
        if ($lineAt -lt $sinceAt) { continue }
        $times.Add($lineAt)
    }
    if ($line -match " alarm wake") {
        $alarms++
        if ($lineAt) { $alarmTimes.Add($lineAt) }
    }
    if ($line -match " snapshot ") {
        $snapshots++
        if ($line -match "battery=(\d+)") { $batteries.Add([int]$matches[1]) }
        if ($line -match "heapUsedMb=(\d+)") { $heaps.Add([int]$matches[1]) }
        if ($line -match "bridge=([a-z]+)") { $bridges[$matches[1]] = 1 + ($bridges[$matches[1]] | ForEach-Object { $_ }) }
    }
    if ($line -match "service (create|destroy)") { $services++ }
    if ($line -match " app onCreate ") { $appStarts++ }
    if ($line -match "tts .*fallback") { $ttsFallbacks++ }
}

$maxGapMin = 0.0
$maxGapAt = ""
$longGaps = New-Object System.Collections.Generic.List[string]
for ($i = 1; $i -lt $times.Count; $i++) {
    $gap = ($times[$i] - $times[$i - 1]).TotalMinutes
    if ($gap -gt $maxGapMin) {
        $maxGapMin = $gap
        $maxGapAt = "{0} -> {1}" -f $times[$i - 1], $times[$i]
    }
    if ($gap -gt 10) {
        $longGaps.Add(("{0} -> {1} ({2} min)" -f $times[$i - 1], $times[$i], [math]::Round($gap, 1)))
    }
}

$alarmMinGap = ""
$alarmMaxGap = ""
if ($alarmTimes.Count -ge 2) {
    $intervals = @()
    for ($i = 1; $i -lt $alarmTimes.Count; $i++) {
        $intervals += ($alarmTimes[$i] - $alarmTimes[$i - 1]).TotalMinutes
    }
    $alarmMinGap = [math]::Round(($intervals | Measure-Object -Minimum).Minimum, 1)
    $alarmMaxGap = [math]::Round(($intervals | Measure-Object -Maximum).Maximum, 1)
}

$first = if ($times.Count) { $times[0] } else { $null }
$last = if ($times.Count) { $times[$times.Count - 1] } else { $null }
$spanH = if ($first -and $last) { [math]::Round(($last - $first).TotalHours, 2) } else { 0 }
$minBattery = if ($batteries.Count) { ($batteries | Measure-Object -Minimum).Minimum } else { "" }
$maxHeap = if ($heaps.Count) { ($heaps | Measure-Object -Maximum).Maximum } else { "" }

$csvRows = 0
$csvDistinctPids = @()
$csvMaxMem = ""
$csvPortsDown = 0
$csvCrashes = 0
if (Test-Path $csv) {
    $rowsAll = @(Import-Csv -LiteralPath $csv)
    $rows = @($rowsAll | Where-Object {
        if (-not $_.time) { return $false }
        $rowAt = [datetime]::MinValue
        if ([datetime]::TryParse($_.time, [ref]$rowAt)) { return $rowAt -ge $sinceAt }
        return $false
    })
    $csvRows = $rows.Count
    $csvDistinctPids = @($rows | Where-Object { $_.pid } | Select-Object -ExpandProperty pid -Unique)
    $mems = @($rows | Where-Object { $_.mem_used_kb -match "^\d+$" } | ForEach-Object { [int]$_.mem_used_kb })
    if ($mems.Count) { $csvMaxMem = ($mems | Measure-Object -Maximum).Maximum }
    $csvPortsDown = @($rows | Where-Object { $_.ports -ne "111" }).Count
    $csvCrashes = @($rows | Where-Object { $_.crash -eq "1" }).Count
}

$passHours = $spanH -ge 23.5
$passGap = $maxGapMin -le 10
$passAlarms = $alarms -ge 90
$passCrashes = $csvCrashes -eq 0
$verdict = if ($passHours -and $passGap -and $passAlarms -and $passCrashes) { "PASS" } else { "NOT YET" }

$report = @(
    "Seele Agest soak report",
    "generated: $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')",
    "since: $sinceAt",
    "phone log: $phone",
    "first: $first",
    "last:  $last",
    "spanHours: $spanH",
    "maxGapMinutes: $([math]::Round($maxGapMin,1))",
    "maxGapAt: $maxGapAt",
    "longGapsOver10Min: $($longGaps.Count)",
    "alarms: $alarms",
    "alarmMinGapMinutes: $alarmMinGap",
    "alarmMaxGapMinutes: $alarmMaxGap",
    "snapshots: $snapshots",
    "serviceEvents: $services",
    "appStarts: $appStarts",
    "ttsFallbacks: $ttsFallbacks",
    "minBattery: $minBattery",
    "maxHeapUsedMb: $maxHeap",
    "bridgeStates: $($bridges.Keys -join ',')",
    "csvRows: $csvRows",
    "csvDistinctPids: $($csvDistinctPids -join ',')",
    "csvMaxMemUsedKb: $csvMaxMem",
    "csvPortsDownSamples: $csvPortsDown",
    "csvCrashes: $csvCrashes",
    "verdict: $verdict",
    "criteria: span>=23.5h, maxGap<=10min, alarms>=90, crashes=0"
)

if ($longGaps.Count) {
    $report += "longGapSamples:"
    $report += ($longGaps | Select-Object -First 20 | ForEach-Object { "  $_" })
}

$report | Set-Content -LiteralPath $out -Encoding UTF8
$report
