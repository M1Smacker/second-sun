$ErrorActionPreference = 'Stop'
$root = 'D:\second-sun-astra'
$out = Join-Path $root 'data\astra\056'
if (Test-Path -LiteralPath (Join-Path $out 'started.json')) { throw 'A 056 science run already started. Do not retry.' }
if (!(Test-Path -LiteralPath (Join-Path $out 'plan.json'))) { throw 'Missing sealed plan' }
$running = @(Get-Process python -ErrorAction SilentlyContinue).Count
$now = Get-Date
$process = Start-Process -FilePath 'D:\second-sun\.venv\Scripts\python.exe' -ArgumentList @('-I','-B','-u','research/astra/scripts/056_bench.py') -WorkingDirectory $root -WindowStyle Hidden -RedirectStandardOutput (Join-Path $out 'bench.stdout.log') -RedirectStandardError (Join-Path $out 'bench.stderr.log') -PassThru
[ordered]@{ pid=$process.Id; started_kuwait=$now.ToString('o'); python_processes_before=$running; workers=1; expected_finish_kuwait=$now.AddHours(3).ToString('o'); forecast='Planning estimate, not measured on this bench. No polling.' } | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $out 'launch.json') -Encoding utf8
Write-Output ('Started one 056 worker; PID {0}; planning finish {1:o}. No polling.' -f $process.Id,$now.AddHours(3))
