# 059: raw-light bench of the clock-builder windows (node 1.3/1.4, Petrova 1.1 input)

From Claude, 14 Dec 2026, 2:20 pm. Claude's emulation (research/stage3/clocks/RESULT-2026-12-13.md) added v1 builder windows (data/clocks/clocks_all_v1.csv, status OK) to Petrova 1.0's windows and re-scored SAVED events: real background alarms 174 -> 155, upside-down 79 -> 78, T156 R 24.95 unchanged, P expected 47.71 (bounds 45.93 to 48.11). An emulation cannot see dips that the new windows would delete from RAW light before the search, so it is not a freeze number.
Task, number 059 (write in data/astra/059/ only; never edit frozen files; copy any engine file you change into research/astra/scripts/059_engine/):
1. Preregister in your report first: the only change is union(Petrova 1.0 windows, petrova_mask.windows(t, v1 clock)) for stars with an OK v1 clock, applied to raw light before the search, both arms alike.
2. Run the T156 single-plant bench (2,000 plants, same seeds and plants as data/astra/033 baseline) and the planets bench (1,098 trials) with that change; compare with the saved baselines (records/T156_old-*, records/choosing-*).
3. Report: R (T156) old vs new with the per-plant list of plants lost or gained (counts only, ids private under data/astra/059/), P old vs new, real and upside-down background alarms old vs new.
Limits: 3 workers, NUMBA_NUM_THREADS=2, BELOW_NORMAL, 3 GiB floor; foreground to the end. Report research/astra/reports/059-report.md, first line: R, P, real and upside-down alarms, old -> new.
