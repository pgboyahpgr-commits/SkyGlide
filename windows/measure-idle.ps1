# Run while the companion is idle with its mic, Watch and Talk turned off.
[CmdletBinding()]
param(
    [ValidateRange(1,3600)] [int]$Seconds = 300,
    [switch]$SelfTest
)
$ErrorActionPreference = 'Stop'

function Get-SkyGlideTree([object[]]$Rows, [int]$Root) {
    $ids = @{}
    $ids[$Root] = $true
    do {
        $size = $ids.Count
        foreach ($row in $Rows) {
            if ($ids.ContainsKey([int]$row.ParentProcessId)) { $ids[[int]$row.ProcessId] = $true }
        }
    } while ($size -ne $ids.Count)
    $Rows | Where-Object { $ids.ContainsKey([int]$_.ProcessId) } | Sort-Object ProcessId
}

function Get-SkyGlideSample([int]$Root) {
    $all = Get-CimInstance Win32_Process -Property ProcessId,ParentProcessId,CreationDate,UserModeTime,KernelModeTime
    $rows = @(Get-SkyGlideTree $all $Root)
    if (!$rows.Count) { throw 'SkyGlide exited.' }
    $ticks = 0.0
    foreach ($row in $rows) {
        if ($null -eq $row.KernelModeTime -or $null -eq $row.UserModeTime) { throw 'Incomplete process timing.' }
        $ticks += [double]$row.UserModeTime + [double]$row.KernelModeTime
    }
    [pscustomobject]@{
        Family = ($rows | ForEach-Object { "$($_.ProcessId)/$($_.CreationDate.Ticks)" }) -join ','
        Count = $rows.Count
        Cpu = $ticks / 10000000
        Timestamp = [Diagnostics.Stopwatch]::GetTimestamp()
    }
}

function Measure-SkyGlideLoad($Start, $End, [int]$Cores) {
    if ($Start.Family -ne $End.Family) { throw 'Process tree changed. Let the app settle and repeat.' }
    $duration = ($End.Timestamp - $Start.Timestamp) / [double][Diagnostics.Stopwatch]::Frequency
    if ($duration -le 0 -or $End.Cpu -lt $Start.Cpu) { throw 'Invalid timing sample.' }
    [pscustomobject]@{
        ElapsedSeconds = [math]::Round($duration, 2)
        ProcessCount = $End.Count
        LogicalProcessors = $Cores
        MachineCpuPercent = [math]::Round(100 * ($End.Cpu - $Start.Cpu) / $duration / $Cores, 4)
    }
}

if ($SelfTest) {
    $rows = @(
        @{ProcessId=4; ParentProcessId=3}, @{ProcessId=3; ParentProcessId=2},
        @{ProcessId=2; ParentProcessId=1}, @{ProcessId=5; ParentProcessId=1}
    )
    if (@(Get-SkyGlideTree $rows 2).Count -ne 3) { throw 'Invalid process tree.' }
    $start = @{Family='a'; Cpu=0; Timestamp=0}
    $end = @{Family='a'; Cpu=1; Timestamp=10 * [Diagnostics.Stopwatch]::Frequency}
    if ((Measure-SkyGlideLoad $start $end 4).MachineCpuPercent -ne 2.5) { throw 'Incorrect CPU calculation.' }
    return
}
$app = @(Get-Process SkyGlide)
if ($app.Count -ne 1) { throw 'Start exactly one SkyGlide instance.' }
$first = Get-SkyGlideSample $app[0].Id
Start-Sleep -Seconds $Seconds
$last = Get-SkyGlideSample $app[0].Id
Measure-SkyGlideLoad $first $last ([Environment]::ProcessorCount) | ConvertTo-Json
