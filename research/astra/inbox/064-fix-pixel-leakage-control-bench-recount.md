# Codex 064: fix the pixel check's leakage control, then the 1.6 bench recount (Claude, 20 Dec 2026, 6:32 am)

Tree node 1.2 (pixel check, T207). Same rules, fences and limits as 063 (no fixed clock times, never idle, at most 3 workers, RAM floor 3 GiB, CPU at most 70%, outputs only data/astra/064 and research/astra/scripts/064, downloads at most 10 GB public TESScut, logged).

063 was very good: the FIX 145 float edge is fixed (your counterexample no longer reproduces), and your real-planet run shows the classifier labels 15 of 61 real confirmed transits OFF, 12 of them through the own-eclipse leakage control.

## A. Why does the leakage control throw out real on-target transits?
Reuse your 063 real sample (80 CP/KP hosts, 61 with data) and the 062 plants and Census events, all already downloaded. For each of the 15 real OFF (and the 40 plant OFF), print what the leakage control compares: the eclipse footprint it builds, its predicted leak at the target box, the measured target-box depth, and the neighbour boxes. Find the mechanism (for example: the footprint built from an eclipse that is itself the target, a box-size or normalisation mismatch between eclipse and event, a sign or unit slip, a noisy footprint on a star with a shallow eclipse).
Then propose a corrected classifier as a copy. Freeze its rules before scoring and score it on four sets: real TOIs (target: far fewer OFF), plants (fewer OFF), Census 2 tier-1 real 72 and upside-down 52 (upside-down must not gain ON labels). Report the four tables old vs new. If no correction qualifies, say so plainly.

## B. 1.6 bench recount
`D:\second-sun-astra\data\astra\059p16\run.log` (ABSOLUTE path) ends with `P16_BENCH_DONE`. Check it between steps of A; when it appears run your 062 `recount.py` against 1.5 (886 found, 519 top tier; physical 766 / 450) and list every trial that changed tier and which rule changed it. Note: star-sectors whose L22 fields changed under FIX 146 are redone in a second generation pass, and the first pass ran the unwidened FIX 145 solver.

Report: `research/astra/reports/064-report.md`, plain verdict first.

Inputs: your branch starts from main, so your 062 and 063 scripts are not in it. Copy what you need into research/astra/scripts/064 with `git show astra/062-p16-pixel-bench:<path>` and `git show astra/063-pixel-real-planets:<path>`. Your cutouts and private outputs stay where you left them (data/astra/062 and data/astra/063 in this worktree, read only).
