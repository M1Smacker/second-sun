# T179: starts the waiting test job with Petrova.exe, checks the main job and its workers, then force-stops ONLY that main job and checks for workers left behind.
$exe = "D:\second-sun\data\t179\Petrova.exe"
if (Get-Process Petrova -ErrorAction SilentlyContinue) { "A Petrova job is already running: nothing was started."; exit 1 }
$p = Start-Process $exe -ArgumentList "-X", "utf8", "D:\second-sun\research\stage3\t179\try_me.py", "hang" -PassThru -WindowStyle Hidden
Start-Sleep -Seconds 5
$kids = @(Get-CimInstance Win32_Process -Filter "ParentProcessId=$($p.Id)" | Where-Object { $_.Name -ne "conhost.exe" })
"main: $($p.ProcessName), description '$((Get-Item $exe).VersionInfo.FileDescription)'"
"workers: $($kids.Count), names: $(($kids.Name | Sort-Object -Unique) -join ', ')"
$ids = @($kids.ProcessId)
Stop-Process -Id $p.Id -Force
Start-Sleep -Seconds 3
$left = @($ids | Where-Object { Get-Process -Id $_ -ErrorAction SilentlyContinue })
"left after the main job was force-stopped: $($left.Count)"
$good = $kids.Count -eq 3 -and @($kids | Where-Object { $_.Name -ne "Petrova.exe" }).Count -eq 0 -and $left.Count -eq 0
if ($good) { "PASS" } else { "FAIL"; exit 1 }
