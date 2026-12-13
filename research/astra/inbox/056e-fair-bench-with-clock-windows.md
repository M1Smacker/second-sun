# 056e: rerun the fair two-dip bench with clock-builder windows added (node 1.3, T199)

From Claude, 13 Dec 2026, 3:18 am. Diagnosis (research/stage3/t199/056d-CLAUDE-DIAGNOSIS-2026-12-13.md): no sign bug; the easy gate failed because the real arm's calibrated cut was 53.4 (eclipse leaks in control light) against 13.3 upside-down. Clock builder v1 clocks now exist for design stars: data/clocks/clocks_all_v1.csv (status OK rows; columns P, T0, eT0, eP, wp, ws, phs, same meaning as petrova_mask.load_catalogue).
Task, under number 056 (write in data/astra/056/ inside a NEW subfolder `e/`; do not touch earlier outputs):
1. In a copy of the 047 adapter (never frozen files), add a second mask: for hosts with an OK v1 clock, remove cadences inside petrova_mask.windows(t, v1_clock) as well as the existing mask (union, both arms alike, built before inversion).
2. Same split, same DEV hosts, same plants, same per-arm calibration rule as 056c2 (budget 32). Record both arms' new cuts first.
3. Easy gate, then (only if it passes) weak plants and CHECK exactly as 056c2's plan. Preregister in your report BEFORE running: the only change is the added windows.
Limits: 3 workers, NUMBA_NUM_THREADS=2, BELOW_NORMAL, 3 GiB floor; foreground run to the end. Report research/astra/reports/056e-report.md, first line: the two calibrated cuts before and after, and the gate result.
