$ErrorActionPreference = 'Stop'
$workDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$project = Join-Path $workDir 'led_chaser.uvproj'
$buildLog = Join-Path $workDir 'build.log'
$simLog = Join-Path $workDir 'simulator.log'
$uv4 = if ($env:KEIL_UV4) { $env:KEIL_UV4 } else { 'C:\Keil_v5\UV4\UV4.exe' }
if (-not (Test-Path -LiteralPath $uv4)) { throw 'Set KEIL_UV4 to your licensed uVision executable.' }

Remove-Item -LiteralPath $buildLog,$simLog -ErrorAction SilentlyContinue
$buildArgs = '-r "{0}" -t "Simulator" -j0 -o "{1}"' -f $project, $buildLog
$buildProc = Start-Process -FilePath $uv4 -ArgumentList $buildArgs -WorkingDirectory $workDir -WindowStyle Hidden -PassThru -Wait
if ($buildProc.ExitCode -gt 1) { throw "Keil build failed with exit code $($buildProc.ExitCode)" }

$debugArgs = '-d "{0}" -t "Simulator" -j0' -f $project
$proc = Start-Process -FilePath $uv4 -ArgumentList $debugArgs -WorkingDirectory $workDir -WindowStyle Hidden -PassThru
if (-not $proc.WaitForExit(30000)) {
    $proc.Kill()
    throw 'Keil simulator did not exit within 30 seconds'
}
if (-not (Test-Path -LiteralPath $simLog)) { throw 'Keil simulator did not produce simulator.log' }

$samples = Select-String -LiteralPath $simLog -Pattern 'SAMPLE\s+\d+\s+states=(\d+)\s+time_s=([0-9.]+)\s+P0=0x([0-9A-Fa-f]{2})' | ForEach-Object {
    [pscustomobject]@{ states = [long]$_.Matches[0].Groups[1].Value; time_s = [double]$_.Matches[0].Groups[2].Value; P0 = ('0x' + $_.Matches[0].Groups[3].Value.ToUpper()) }
}
$expected = @('0xFF','0xFE','0xFD','0xFB','0xF7','0xEF','0xDF','0xBF','0x7F','0xFE','0xFD','0xFB','0xF7','0xEF','0xDF','0xBF','0x7F','0xFF')
$sequencePass = ($samples.Count -eq $expected.Count)
for ($i = 0; $sequencePass -and $i -lt $expected.Count; ++$i) { $sequencePass = ($samples[$i].P0 -eq $expected[$i]) }
$intervals = for ($i = 2; $i -lt 18; ++$i) { $samples[$i].time_s - $samples[$i-1].time_s }
$result = [ordered]@{
    tool = 'Keil uVision 8051 Simulator (S8051.dll)'
    clock_hz = 12000000
    clocks_per_machine_cycle = 12
    active_low = $true
    sample_count = $samples.Count
    sequence_pass = $sequencePass
    step_interval_s_min = ($intervals | Measure-Object -Minimum).Minimum
    step_interval_s_max = ($intervals | Measure-Object -Maximum).Maximum
    samples = @($samples)
}
$csvRows = for ($i = 0; $i -lt $samples.Count; ++$i) {
    [pscustomobject]@{ index = $i; time_s = ('{0:F6}' -f $samples[$i].time_s); p0_hex = $samples[$i].P0; states = $samples[$i].states }
}
$csvRows | Export-Csv -LiteralPath (Join-Path $workDir 'p0_trace.csv') -NoTypeInformation -Encoding UTF8
$result | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath (Join-Path $workDir 'results.json') -Encoding UTF8
$result | ConvertTo-Json -Depth 4
