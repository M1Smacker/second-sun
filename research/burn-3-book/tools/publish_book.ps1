# Publish the book to GitHub Pages (https://m1smacker.github.io/second-sun/) WITHOUT touching main.
#
# What it does: fresh clone of the COMMITTED main -> strict build into a scratch folder -> safety checks ->
# commit the built site to the gh-pages branch from a separate scratch clone -> push. GitHub Pages serves gh-pages.
# Your working tree, your git state and port 8471 are never touched. Only gh-pages is pushed (never main, never --force).
#
# Usage (PowerShell):  .\publish_book.ps1            build, check, publish
#                      .\publish_book.ps1 -DryRun    build + checks only, no push
#                      .\publish_book.ps1 -Test      same (kept for old notes); with -DryRun it also runs the browser tests
#                      .\publish_book.ps1 -Full      every browser test and the release gates on every page (version freezes)
# Every publish runs the browser tests: the light ones always, the heavy ones only for parts that changed (step 4a).
# Scratch folder: D:\ss-pages-work (outside the repo). Fast mode takes a few minutes; -Full about 30.
param([switch]$DryRun, [switch]$Test, [switch]$Full)

$ErrorActionPreference = "Continue"            # git writes progress to stderr; PowerShell 5.1 would treat that as an error under "Stop"
$work    = "D:\ss-pages-work"
$src     = "$work\src"
$build   = "$work\build"
$pub     = "$work\pub"
$live    = "D:\second-sun"                     # the working tree: read only, used for one ignored file (see below)
$mkdocs  = "$live\.venv-docs\Scripts\mkdocs.exe"
$url     = "https://m1smacker.github.io/second-sun/"
$repoUrl = "https://github.com/M1Smacker/second-sun.git"
$env:XDG_CACHE_HOME = "$live\.cache"           # never write caches to C:

function Run {                                  # run a native command, stop on a non-zero exit code
    $exe = $args[0]; $rest = @($args | Select-Object -Skip 1)
    & $exe @rest
    if ($LASTEXITCODE -ne 0) { throw "FAILED (exit $LASTEXITCODE): $exe $($rest -join ' ')" }
}
function RunNet {                               # same as Run, for commands that use the network: up to 3 tries (FIX 79: one transient getaddrinfo error stopped a publish after every check had passed)
    for ($try = 1; $try -le 3; $try++) {
        $exe = $args[0]; $rest = @($args | Select-Object -Skip 1)
        & $exe @rest
        if ($LASTEXITCODE -eq 0) { return }
        if ($try -lt 3) { Write-Host "network step failed (exit $LASTEXITCODE), retry $try of 2 in $($try * 10) s" -ForegroundColor Yellow; Start-Sleep -Seconds ($try * 10) }
    }
    throw "FAILED after 3 tries (exit $LASTEXITCODE): $($args -join ' ')"
}
function Step($t) { Write-Host "`n== $t" -ForegroundColor Cyan }

New-Item -ItemType Directory -Force $work | Out-Null

Step "1. Fresh clone of committed main (scratch)"
# LF everywhere (core.autocrlf=false), so the same commit always builds to the same bytes. A scratch clone made with
# the Windows default (CRLF) is deleted and re-cloned; it only ever holds a copy of GitHub's main.
if ((Test-Path "$src\.git") -and ((git -C $src config core.autocrlf) -ne "false")) { Remove-Item -Recurse -Force $src }
if (Test-Path "$src\.git") { Run git -C $src fetch --quiet --depth 1 origin main; Run git -C $src reset --quiet --hard origin/main }
else { Run git clone --quiet --depth 1 -c core.autocrlf=false $repoUrl $src }
$mainHash = (git -C $src rev-parse --short HEAD).Trim()
Write-Host "building main at $mainHash"

Step "2. Known repo problem: book/data/claims.csv is git-ignored (.gitignore has 'data/') so a clean clone cannot build"
$tracked = (git -C $src ls-files book/data/claims.csv)
if ($tracked) { Write-Host "claims.csv is tracked in the clone: good" }
else {
    New-Item -ItemType Directory -Force "$src\book\data" | Out-Null
    Copy-Item "$live\book\data\claims.csv" "$src\book\data\claims.csv" -Force
    Write-Host "WARNING: copied claims.csv from the working tree. Fix at the source: add '!book/data/' to .gitignore and commit book/data/claims.csv." -ForegroundColor Yellow
}

Step "2b. Mission readiness rules still hold (negative and positive tests, run on the committed copy)"
Run "$live\.venv-docs\Scripts\python.exe" "$src\book\tools\test_mission.py"

Step "2b2. Tree builder: every unsafe or broken drop is refused, awkward files pass, 1,000 drops build fast (Book 3.0)"
Run "$live\.venv-docs\Scripts\python.exe" "$src\research\tree\test_brain_build.py"

Step "2c. Colour contrast still 7:1 or better (high-contrast rule)"
Run "$live\.venv-docs\Scripts\python.exe" "$src\book\tools\test_contrast.py"

Step "2d. Eyes mode logic: scoring, truth banner, saving after every answer, pass line (answers can never be changed)"
Run node "$src\book\tools\test_eyes.mjs"

Step "2e. Eyes cloud uploader: offline queue, retries, no duplicates, nothing sent while a round is open"
Run node "$src\book\tools\test_eyes_cloud.mjs"

Step "2f. Eyes HARD test: best-of-a-sector noise cards, fake planets as strong as they say, no giveaway by position, the two lines never mix"
Run node "$src\book\tools\test_eyes_hard.mjs"

Step "2g. Eyes strength: the JavaScript box score gives the same numbers as the hunt's own Python box_scores (golden arrays)"
Run node "$src\book\tools\test_eyes_strength.mjs"

Step "2h. Eyes feedback text: 36 to 44 words, only measured numbers, the lead never looks at the label, no 'missed' on a false alarm, near misses never called plain noise, no repeats"
Run node "$src\book\tools\test_eyes_feedback.mjs"

Step "2i. Rehearsal (rung 3): statistics, pass line, locked answers, cloud document shape, no leak in the pictures, deck integrity"
Run node "$src\book\tools\test_rehearsal.mjs"

Step "2j. Twinlight answer grader: fractions, units, thousands commas, words; nothing evaluated as code (FIX 104)"
Run node "$src\book\tools\test_learn_grader.mjs"

Step "2k. Blind review (T174): locked answers, resume, practice answers only after all are locked, never for a scored deck"
Run node "$src\book\tools\test_blind_review.mjs"

Step "3. Strict build into $build"
Push-Location "$src\book"
Run $mkdocs build --strict -d $build
Pop-Location

Step "3d. The frozen Book 2 (tag book-2-final) goes to /v2/ unchanged (Ahmed, 15 Nov 2026: keep the old book as a backup he can open)"
if (-not (Test-Path "$src\book\archive-v2\index.html")) { throw "book/archive-v2 is missing: the frozen Book 2 must be published at /v2/." }
Copy-Item -Recurse -Force "$src\book\archive-v2" "$build\v2"
Write-Host "ok: Book 2 copied to /v2/ ($((Get-ChildItem "$build\v2" -Recurse -File).Count) files)"
# FIX 99 M-25: the frozen Book 2 offline worker expects a 404.html that the archive never had; add a plain one beside it (the archive itself stays byte-exact)
if (-not (Test-Path "$build\v2\404.html")) {
    Set-Content -Encoding utf8 "$build\v2\404.html" '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex, nofollow"><title>Not found - Book 2 (frozen)</title><style>body{font:17px/1.6 system-ui,sans-serif;margin:0 auto;max-width:36rem;padding:32px 16px;background:#070c19;color:#eef3fc}a{color:#7ad7ea}</style></head><body><h1>Page not found</h1><p>This page is not in the frozen Book 2.</p><p><a href="/second-sun/v2/">Book 2 home</a> &middot; <a href="/second-sun/">The current book</a></p></body></html>'
}
Step "3b. Every link and anchor in the built site resolves; every chapter has the template"
Run "$live\.venv-docs\Scripts\python.exe" "$src\book\tools\check_site.py" $build

Step "3c. Fonts: every non-ASCII character in the sources and in the built pages is drawn by a font the book serves (F4)"
Run "$live\.venv-docs\Scripts\python.exe" "$src\book\tools\test_fonts.py" $build

Step "4. Safety checks on the built site"
$html = Get-ChildItem $build -Recurse -Filter *.html
$missing = @($html | Where-Object { -not (Select-String -Path $_.FullName -Pattern 'noindex' -Quiet) })
if ($missing.Count) { throw "noindex missing in $($missing.Count) page(s), e.g. $($missing[0].FullName). Refusing to publish." }
$mb = [math]::Round((Get-ChildItem $build -Recurse -File | Measure-Object Length -Sum).Sum / 1MB, 1)
if ($mb -gt 50) { throw "built site is $mb MB (limit 50). Refusing to publish." }
$secret = Get-ChildItem $build -Recurse -File -Include *.html, *.js, *.json, *.css, *.xml, *.webmanifest |
    Select-String -Pattern 'ghp_[A-Za-z0-9]{20,}|gho_[A-Za-z0-9]{20,}|ntfy\.sh/[A-Za-z0-9_-]{8,}|BEGIN (RSA|OPENSSH) PRIVATE KEY' | Select-Object -First 1
if ($secret) { throw "possible secret in $($secret.Path): refusing to publish." }
if (-not (Test-Path "$build\sw.js")) { throw "sw.js missing: the hook did not run." }
Write-Host "ok: $($html.Count) pages, all noindex; $mb MB; no secret patterns"

Step "4a. Which browser tests this publish needs (fast mode: Ahmed, 4 Dec 2026, 1:42 am: 'not stress test everything to the max')"
# Every publish runs the light browser tests and the release gates on the quick page set (Chrome and WebKit).
# A heavy test runs only when files it covers changed since the last published main (read from the last gh-pages commit).
# Anything shared by every page (theme, templates, hooks, service worker, book.js, book3.js, tour.js, watch.js, CSS, fonts)
# or an unknown last publish means the FULL run, as before. -Full forces it (use at a version freeze).
$allModes = "layout", "tree", "learn", "chapter", "eyeslayout", "offline", "jsoff", "eyes", "eyescloud", "rehearsal", "rehearsalcloud", "blind", "blindcloud", "watchtimers", "headertitle", "textfloor"
$light = "layout", "chapter", "offline", "jsoff", "headertitle", "textfloor"
$heavy = [ordered]@{
    tree      = 'tree'
    learn     = 'learn|twinlight'
    eyes      = 'eyes'; eyeslayout = 'eyes'; eyescloud = 'eyes'
    rehearsal = 'rehearsal'; rehearsalcloud = 'rehearsal'
    blind     = 'blind|train'; blindcloud = 'blind|train'
}
$shared = '^book/(mkdocs\.yml|overrides/|hooks\.py|shape\.py|sw-template\.js|requirements|docs/assets/(book3?\.js|tour\.js|watch\.js|demos\.js|katex/|fonts/|(extra|observatory|shape|book3).css$))|^book/docs/stylesheets/|^research/burn-3-book/tools/(site_check|release_gates|webkit_gates|gates_measure|serve)'
$full = [bool]$Full
$why = "forced with -Full"
if (-not $full) {
    $last = $null
    if (Test-Path "$pub\.git") {
        RunNet git -C $pub fetch --quiet origin gh-pages
        $msg = (git -C $pub log -1 --format=%s origin/gh-pages)
        if ($msg -match 'built from main ([0-9a-f]{7,})') { $last = $Matches[1] }
    }
    # A build whose browser tests all passed (dry run or publish) leaves its main hash in tested-main.txt; everything up to it was tested
    # (each run tests everything changed since the run before), so compare against it when it is newer than the last publish.
    $head = (git -C $src rev-parse HEAD).Trim()
    $stamp = if (Test-Path "$work\tested-main.txt") { (Get-Content "$work\tested-main.txt" -Raw).Trim() } else { $null }
    if ($stamp -and $last) { git -C $live merge-base --is-ancestor $last $stamp 2>$null; if ($LASTEXITCODE -eq 0) { git -C $live merge-base --is-ancestor $stamp $head 2>$null; if ($LASTEXITCODE -eq 0) { $last = $stamp } } }
    $changed = if ($last) { @(git -C $live diff --name-only $last $head 2>$null) } else { $null }
    $diffOk = $LASTEXITCODE -eq 0
    # The version footer line in mkdocs.yml changes at every publish; a change to that one line alone is not a shared change.
    if ($diffOk -and $changed -contains "book/mkdocs.yml") {
        $mk = @(git -C $live diff -U0 $last $head -- book/mkdocs.yml | Where-Object { $_ -match '^[+-][^+-]' -and $_ -notmatch '^[+-]copyright:' })
        if (-not $mk.Count) { $changed = @($changed | Where-Object { $_ -ne "book/mkdocs.yml" }) }
    }
    if (-not $last -or -not $diffOk -or $null -eq $changed) { $full = $true; $why = "last published commit unknown" }
    elseif (@($changed | Where-Object { $_ -match $shared }).Count) { $full = $true; $why = "shared files changed: $((@($changed | Where-Object { $_ -match $shared }) | Select-Object -First 3) -join ', ')" }
}
if ($full) { $modes = $allModes; $gatePages = "all" }
else {
    $modes = @($light) + @($heavy.Keys | Where-Object { $p = $heavy[$_]; @($changed | Where-Object { $_ -match $p }).Count })
    $gatePages = "quick"
    $why = "$($changed.Count) files changed since main $last"
}
Write-Host "browser tests: $(if ($full) { 'FULL' } else { 'fast' }) ($why): $($modes -join ', '); gates on $gatePages pages"

if ($Test -or -not $DryRun) {
    Step "4b. Browser tests on a spare port (8490), four at a time"
    $tools = "$live\research\burn-3-book\tools"
    $env:MSYS_NO_PATHCONV = "1"
    $srv = Start-Process node -ArgumentList "$tools\serve.mjs", "--dir=$build", "--port=8490" -PassThru -WindowStyle Hidden
    Start-Sleep -Seconds 2
    $outDir = "$work\tests"; Remove-Item -Recurse -Force $outDir -ErrorAction SilentlyContinue; New-Item -ItemType Directory -Force $outDir | Out-Null
    try {
        # Each job: a name and its node arguments. Each test starts its own Chrome with its own profile, so they can run side by side.
        $jobs = @($modes | ForEach-Object { , @($_, @("$tools\site_check.mjs", $_, "http://127.0.0.1:8490/", "--site=$build")) })
        foreach ($g in "release_gates.mjs", "webkit_gates.mjs") { $jobs += , @($g, @("$tools\$g", "http://127.0.0.1:8490/", "--pages=$gatePages")) }
        $testsDone = $false
        $t0 = Get-Date
        for ($try = 1; $try -le 2; $try++) {
            $max = if ($try -eq 1) { 4 } else { 1 }        # the retry runs one at a time
            $queue = [Collections.Queue]::new(); foreach ($j in $jobs) { $queue.Enqueue($j) }
            $run = [Collections.Generic.List[object]]::new(); $failed = @()
            while ($queue.Count -or $run.Count) {
                while ($queue.Count -and $run.Count -lt $max) {
                    $j = $queue.Dequeue(); $f = "$outDir\$($j[0])-$try"
                    $p = Start-Process node -ArgumentList ($j[1] | ForEach-Object { "`"$_`"" }) -PassThru -WindowStyle Hidden -WorkingDirectory $live -RedirectStandardOutput "$f.out" -RedirectStandardError "$f.err"
                    $null = $p.Handle                         # keep the handle, or ExitCode reads empty after the process ends
                    $run.Add([pscustomobject]@{ job = $j; proc = $p; file = $f })
                }
                Start-Sleep -Milliseconds 300
                foreach ($r in @($run | Where-Object { $_.proc.HasExited })) {
                    $r.proc.WaitForExit()
                    [void]$run.Remove($r)
                    $o = ((Get-Content "$($r.file).out", "$($r.file).err" -Raw -ErrorAction SilentlyContinue) -join "`n")
                    if ($r.proc.ExitCode -eq 0) { Write-Host "$($r.job[0]) : pass$(if ($try -gt 1) { ' (after a retry)' }) ($([int]((Get-Date) - $t0).TotalSeconds) s)" }
                    else {
                        # Headless Chrome occasionally fails to start (seen twice, never a real defect): one retry; the first failure is PRINTED and kept.
                        Write-Host "$($r.job[0]) attempt $try FAILED (exit $($r.proc.ExitCode)): $($o.Substring(0, [Math]::Min(700, $o.Length)))" -ForegroundColor Yellow
                        [IO.File]::AppendAllText("$PSScriptRoot\..\browser-test-failures.log", "=== $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') $($r.job[0]) attempt $try`n$o`n", (New-Object Text.UTF8Encoding $false))
                        $failed += , $r.job
                    }
                }
            }
            if (-not $failed.Count) { break }
            if ($try -eq 2) { throw "browser test(s) failed twice: $(($failed | ForEach-Object { $_[0] }) -join ', '). Refusing to publish." }
            $jobs = $failed
        }
        $testsDone = $true
        Set-Content -Encoding ascii "$work\tested-main.txt" (git -C $src rev-parse HEAD).Trim()
        Write-Host "all browser tests and release gates passed in $([int]((Get-Date) - $t0).TotalSeconds) s"
    }
    finally { Stop-Process -Id $srv.Id -Force -ErrorAction SilentlyContinue }
    # fail closed: any error that skipped the end of the test block (not only a failed test) stops the publish
    if (-not $testsDone) { Write-Host "Browser tests did not all finish. Refusing to publish." -ForegroundColor Red; exit 1 }
}

Step "4c. Same-day lesson rule: is the book behind the work? (reminder, never blocks)"
& "$live\.venv-docs\Scripts\python.exe" "$live\book\tools\teach_check.py"

if ($DryRun) { Write-Host "`nDry run: nothing pushed." -ForegroundColor Yellow; exit 0 }

Step "5. Publish to gh-pages"
if (-not (Test-Path "$pub\.git")) { RunNet git clone --quiet --branch gh-pages --single-branch $repoUrl $pub }
Run git -C $pub config user.name "M1Smacker"
Run git -C $pub config user.email "208063596+M1Smacker@users.noreply.github.com"
Run git -C $pub config core.autocrlf false      # keep LF; no line-ending warnings
RunNet git -C $pub pull --quiet --ff-only origin gh-pages
Get-ChildItem $pub -Force | Where-Object { $_.Name -ne ".git" } | Remove-Item -Recurse -Force
Copy-Item "$build\*" $pub -Recurse -Force
New-Item -ItemType File -Force "$pub\.nojekyll" | Out-Null
Run git -C $pub add -A
if (-not (git -C $pub status --porcelain)) { Write-Host "Nothing changed since the last publish." -ForegroundColor Green; Write-Host $url; exit 0 }
Run git -C $pub commit --quiet -m "Publish book (built from main $mainHash, strict build + checks passed)`n`nCo-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>"
RunNet git -C $pub push origin gh-pages
Write-Host "`nPublished. GitHub takes 1 to 2 minutes to go live: $url" -ForegroundColor Green
