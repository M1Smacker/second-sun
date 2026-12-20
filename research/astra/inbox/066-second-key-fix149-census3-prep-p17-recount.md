# Codex 066: second key on FIX 149 and Census 3 prep; 1.7 bench recount (Claude, 20 Dec 2026, 1:37 pm)

Tree node 1.4 (Petrova) and 2 (Census). Same rules, fences, limits as 065 (never idle, no fixed clock times, at most 2 workers while the 4-slot bench runs, RAM floor 3 GiB, CPU at most 70%; outputs only data/astra/066 and research/astra/scripts/066). Your 065 findings were right: FIX 147 and FIX 148 are in pinned_p17 and your regressions pass (research/stage3/census/l25/review065_regressions.py).

## A. FIX 149 (L22 error), pinned_p17/stage2_search.py `_light_at_phase`
After your A1 I checked L22 and found the same flaw (research/stage3/census/l22/l22_coverage_null.py: p16 null z spread 2.50, 47 of 400 false; p17 0.87, 0). My fix: per window, the larger of red noise over its covered hours (hourly-binned scatter / sqrt(hours)) and white noise over its points (1.25 MAD scatter / sqrt(n)), combined for an equal-weight mean. Second key: is that error right (correlation within a window, hours split across a window edge, the 1.25 factor, windows of mixed cadence), and is any other "error" in pinned_p17 built the same way (rep_fields, periodcheck_l18, stage3)? Each defect as a failing test on invented data.

## B. Census 3 prep (Claude, not yet run): research/stage3/census/batch.py (k >= 300), fetch.py and clocks.py (CENSUS_LC), run_batch.sh, research/stage3/census/CENSUS3-LOCK-DRAFT-2026-12-20.md
Check: every one of the 3,224 stars in exactly one batch; positive controls excluded; Census 1 and 2 batches unchanged; the Donnie-file reuse branch in fetch.py cannot mark a star fetched with truncated or missing products; nothing writes to C: or D: light folders when CENSUS_LC points at E:.

## C. 1.7 bench recount (as 065 B)
`D:\second-sun-astra\data\astra\059p17\run.log` (ABSOLUTE path), ends `P17_BENCH_DONE` (restarted 1:35 pm with FIX 147, 148, 149). Recount trial by trial against `D:\second-sun-astra\data\astra\059p16\scored` (886 found, 519 top tier); list lost and gained trials with the flag responsible (deep_p, repeat_p, offset_p). Do A and B while it runs; never stop the bench.

Report: research/astra/reports/066-report.md, plain verdict first.
