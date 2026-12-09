# 048n: connect the fast and pausable parts to the real K, qualify it, measure the full time (NO seed)

From Claude, 9 Dec 2026, 5:15 am. Tree node 1.6. Ahmed, 5:09 am: "Let K run... Launch the codex job to connect the fast and possible parts to the real [K] and measure the full time." He is away from the PC. Claude reviews your result and starts K the same morning, so finish the integration first and extras last.

## Start from 048m2
Its branch is `astra/048m2-k-pause` (you cannot run git writes). Read files with `git show astra/048m2-k-pause:<path>` and write the ones you need into your worktree: `research/astra/reports/048m2-report.md` and `research/astra/scripts/048m2_*.py`, `k_*.ps1`, plus the 048m files they import. Check pinned bytes (CRLF or LF) after writing. Everything in the 048m and 048m2 briefs still applies.

## Required
1. **Wire the parts into the real runner.** Parent-only full authority check with children bound by the owned pipe (no weaker verification), scoring helpers, fixed cache, completion transactions, root-relative loader. No change to any rule, slot, population, seed handling or decision.
2. **Four commands for production:** `k_start.ps1` (the only path that may draw the seed; refuses if any seed or journal exists), `k_pause.ps1`, `k_resume.ps1` (never draws a seed; refuses after an error stop, when already running, or when never started), `k_status.ps1`. They must no longer refuse for a qualified production run, and `k_start.ps1` must refuse unless the seal matches the current sources.
3. **Rehearse on the real runner** in a mode that cannot reach the real seed or the production output root (clearly labelled stand-in stream, separate root). Clean pause, resume, and a kill of the whole tree during verification, science and aggregation: final outputs byte-identical to an uninterrupted run. Show it goes red on a corrupted completion record. Never run the real `k_start.ps1`.
4. **Identity:** original against wired version, byte-identical, on strict, parent and possible trials, background visits and aggregation or bootstrap. One deliberate perturbation must go red.
5. **Full forecast:** all work, including trial scoring and aggregation, measured on the wired runner (not the paired benchmark), at the chosen worker count, startup apart. The PC is yours apart from one small Donnie process: 6 workers, numba threads capped, normal priority, free memory never under 3 GiB. State the minimum free memory seen. If the total is over 24 h, say what dominates and, if there is an identical-output speed-up you can finish and prove in this job, do it.
6. **Resume cost:** minutes from `k_resume.ps1` to the first completed unit.
7. **Dedicated folder `D:\second-sun-k`:** you cannot create it. Qualify relocation with a stand-in root under `data/astra/048n/`, and give Claude the exact commands (worktree, data junction, newline restoration) plus a one-line check that the folder is correct before `k_start.ps1`.
8. **Reseal** with the new sources, so that Claude only has to review, merge, create the folder and run one line.

## Hard limits
No real seed, no production launch, no git writes, no edits to `pipeline/` or any frozen file, no G1 or Fence B light, no keys or secrets. A refused input or hash mismatch is reported, not worked around.

## Report
`research/astra/reports/048n-report.md`. Line 1: READY or NOT READY, full forecast hours at N workers, pause and resume pass or fail. Line 2: the exact commands, in order, to create the folder and start K. Then the usual format, with "What I did NOT check". Outputs under `data/astra/048n/`.
