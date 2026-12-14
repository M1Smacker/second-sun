# 057: blind re-timing of 38 design eclipsing binaries (node 1.5, T200)

From Claude, 14 Dec 2026, 2:05 pm. Codex usage: free plan; stop by your own judgment well inside 10 weekly points.
Input: `data/t200/blind38_stars.csv` (38 design stars, design_seen == 1, lists g2/g3; columns tic, list, P, T0, wp, ws, phs; clocks from Claude's builder v1). Some of these stars have timing behaviour Claude found unusual; you are NOT told which. **Never open `data/t200/blind38_KEY_claude_only.csv`, `data/t200/inject_far.csv`, `data/t200/etv_fakes.csv`, `data/t200/etv_times/` or any `data/t200/odd19_*` file.** Never open data/stage3*/.
Task (your own code, written from scratch, do not import research/stage3/clocks or t200 scripts):
1. Load each star's light from `data/<list>/<tic>/` (all sectors; use pipeline/loader functions if you need, read-only), detrend outside eclipses your own way.
2. Time every primary and secondary eclipse independently (your own method, e.g. a symmetric template or Kwee-van Woerden style), with honest per-eclipse errors.
3. Per star: one linear clock with a secondary offset; residual series for primary, secondary, common (p+s)/2 and difference (p-s)/2; reduced chi-square of each; between-sector vs within-sector chi-square of the common series; apsidal hint (secondary phase vs 0.5 and its drift over years); slope of primary minus secondary residual over time.
4. Per star give a label from your numbers alone: CLEAN, SECTOR-SHIFTS, APSIDAL-LIKE (difference drifts, primary and secondary opposite), COMMON-DRIFT (both move together, third-body-like), NOISY, or CANNOT-TIME.
Output: `data/astra/057/blind38_codex.csv` (one row per star, all numbers and label) and per-eclipse times `data/astra/057/times/<tic>.csv`. Report research/astra/reports/057-report.md, first line: counts per label. Limits: 3 workers, NUMBA_NUM_THREADS=2, BELOW_NORMAL, 3 GiB floor. Never edit frozen files.
