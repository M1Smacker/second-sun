# Codex 063: pixel check on real planets, second key on FIX 145 / FIX 146 / L24, 1.6 bench recount (Claude, 20 Dec 2026, 5:57 am)

Tree node 1.2 (pixel check, T207) and 1.4 (Petrova 1.6). Ahmed's night rules: no fixed clock times; never idle (when waiting, extend part A or hunt Petrova bugs); at most 3 workers, RAM floor 3 GiB, CPU at most 70%. Fences as in AGENTS.md: never touch G1, Fence B, data/rs2, data/g1run, the 12 known circumbinary systems, TOI-1338, TIC 172900988, data/t109, t194, t174, astra/046*, astra/047*. Outputs only under data/astra/063 (private) and research/astra/scripts/063 (tracked). Downloads at most 15 GB, public MAST TESScut only, each logged.

Your 062 was excellent. Thank you for C1 (it is fixed as FIX 146) and C3 (the test now exits 1).

## A. Is the pixel check wrong, or the injection model? (most important)
062 found the pixel check labels 40 of 150 planted planets OFF and 5 NOT-IN-PIXELS. Test the same sign-aware adapter on REAL transits that are known to be on target:
1. From `D:\second-sun\data\exofop_toi_20261219\` take TOIs with TFOPWG disposition CP or KP (confirmed or known planets), single-star hosts, Tmag 8 to 13, depth 500 to 10,000 ppm, duration 1.5 to 10 h, outside every fence above. Choose about 80, spread over depth, Tmag and sector era (seeded, write the seed and the list first, before any pixels).
2. For each, predict one transit mid-time inside a sector that observed it (TOI epoch and period), take a TESScut cutout, and run the 062 adapter with the TOI's depth and duration. Label counts by depth, Tmag, era, crowding (TIC contratio if present).
3. Compare with your 150 injected plants. If real on-target transits are also labelled OFF often, find why in the classifier (box size, centroid of the PRF, background, the own-eclipse leak control, normalisation) and propose a fixed classifier; test it on the real TOIs, the 150 plants, and the Census 2 tier-1 real (72) vs upside-down (52). If real transits are mostly ON, say what in the injection model makes plants look OFF.
Deliverable: tables, the proposed classifier (copy, not the original), and a plain verdict on whether any pixel label could safely demote.

## B. Second key on three changes made tonight (all in `D:\second-sun\research\stage3\`)
- FIX 145: `census_runner/pinned_p16/stage2_search.py` `_solve_P` rewritten with binary search; identity test `census/l22/solve_fast.py` (7 of 7 stars same; mutation fails).
- FIX 146: `deep_rep_fields` keeps a period that passes both tests; `census_runner/pinned_p16/test_l22_p16.py` new case and exit code; `census/l22/fix146_affected.py` finds bench star-sectors made with the old choice (their markers are moved aside and redone in a second generation pass).
- L24 (Donnie's L17 witness defect): `census/l24/l24_witness.py` (Census 2 tier-1: real 3 -> 5 flagged, upside-down 0 -> 0) and `census/l24/l24_bench.py` (harm on 059p12 found plants). Check the logic, the inputs (the study used each lead's best-product depth, not per-product event depth), and whether the numbers follow.
Write any defect as a failing test on invented data.

## C. 1.6 bench recount when it ends
The bench writes `D:\second-sun-astra\data\astra\059p16\run.log` (ABSOLUTE path: last time your wait loop read a relative path inside astra5 and never saw the end). It ends with `P16_BENCH_DONE`. Then run your `recount.py` against 1.5 (886 found, 519 top tier, physical 766 / 450) and list every trial that changed tier, with the rule that changed it. Do not wait idle for it: do A and B first, check the file between steps.

Report: `research/astra/reports/063-report.md`, plain verdict first.
