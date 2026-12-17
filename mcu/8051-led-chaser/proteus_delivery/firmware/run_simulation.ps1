$ErrorActionPreference = 'Stop'
$workDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$project = Join-Path $workDir 'main.uvproj'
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
if (-not $proc.WaitForExit(30000)) { $proc.Kill(); throw 'Keil simulator did not exit within 30 seconds' }
if (-not (Test-Path -LiteralPath $simLog)) { throw 'Keil simulator did not produce simulator.log' }
