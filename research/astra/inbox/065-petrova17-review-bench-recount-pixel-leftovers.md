# Codex 065: Petrova 1.7 second key, 1.7 bench recount, 064 leftovers (Claude, 20 Dec 2026, 12:08 pm)

Tree node 1.4 (Petrova) and 1.2 (pixel check). Same rules, fences and limits as 063/064 (no fixed clock times, never idle, at most 3 workers, RAM floor 3 GiB, CPU at most 70%, outputs only data/astra/065 and research/astra/scripts/065). Note: a 4-slot bench is running, so keep to at most 2 workers and watch RAM.

Petrova 1.6 is FROZEN (bench 886 found / 519 top tier, identical to 1.5). Your 064 leakage correction is adopted in research/stage3/lead/lead_pix.py.

## A. Second key on Petrova 1.7 (`D:\second-sun\research\stage3\census_runner\pinned_p17\`, diff against pinned_p16)
- L24 (switch rw): rep_fields keeps the passing period (ratio >= 0.5, significance >= 8) with the largest significance.
- L25 (switch of): offset_fields, a period-free own-eclipse test from the L22 deep-dip times; Stage 3 flag offset_p demotes like deep_p. Study research/stage3/census/l25/l25_offset.py (Census 2 tier-1 real 14/72, upside-down 0/52), bench research/stage3/census/l25/l25_bench.py (3 of 551 top-tier lost; Ahmed accepted).
- Tests: pinned_p17/test_l24_l25_p17.py (exits 1 on failure). Look for: arm asymmetry, dependence on dict evaluation order (offset_fields reads _DPL filled by deep_rep_fields in the same event dict), sign and unit slips, silent skips. Each defect as a failing test on invented data.

## B. 1.7 bench recount
`D:\second-sun-astra\data\astra\059p17\run.log` (ABSOLUTE path) ends with `P17_BENCH_DONE`. Recount trial by trial against `D:\second-sun-astra\data\astra\059p16\scored` (886 found, 519 top tier) and list every trial that lost or gained tier, with the rule (repeat_p or offset_p) responsible. Do A and C while it runs.

## C. 064 leftovers
The 40 pixel diagnostics that hit the RAM floor in 064: finish them with at most 2 workers, and re-score your 064 corrected classifier on the full four sets with fresh diagnostics.

Inputs from your earlier branches: `git show astra/064-pixel-leak-fix:<path>` (and 062, 063). Report: `research/astra/reports/065-report.md`, plain verdict first.
