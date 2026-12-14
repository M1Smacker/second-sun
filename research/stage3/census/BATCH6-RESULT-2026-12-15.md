# Census batch 6 (Census Petrova 1.1 with FIX 130 and FIX 131b): found nothing (Claude, 15 Dec 2026, 1:57 am)
50 stars, 417 groups, guard 0 problems (after one fix below). Final: real tier-1 0, upside-down tier-1 2 (TIC 47525573, TIC 456388692; not periodic).

First pass (old clocks): real tier-1 3, all eclipses repeating on a measured period (`periodic_vet.py`):
| Star | Depth | Repeats | Why Petrova let it through |
|---|---|---|---|
| TIC 15449266 | 85,745 ppm | 16 in 4 sectors on 1.6529 d | refused clock, catalogue 16.78 d; seed caught 18% of eclipsed points |
| TIC 120063112 | 40,185 ppm | 7 in 4 sectors on 6.2174 d | refused clock, catalogue 33.79 d; seed caught 40% |
| TIC 167526485 | 12,307 ppm | 156 in 38 sectors on 2.5057 d | NO clock: a cut-short download (S96 SPOC file, 0.59 of 1.87 MB) crashed its clock and one star-sector of TIC 31653503 |

Fixes put in (hunt mode, each tested):
1. Fetch check: every downloaded file is opened before the star is marked fetched; bad copies deleted from the cache and the batch folder. Scan of all Census files: 1 bad (fixed), 0 in batches 8 and 9.
2. FIX 131b switch changed from fold depth to coverage: a refused clock falls back to the light clock when the seed catches under half of the clearly eclipsed points (or folds under 30% as deep) and the light clock catches at least twice as many (and at least half). On refused clocks of batches 1, 3, 4, 6: switches on for 11 of 30, each raising the share caught from 6 to 40% to 64 to 100%.
Re-search of the 4 stars whose batch 6 clocks changed: real tier-1 3 -> 0, upside-down 2 -> 2. CONFIRMED (counts). T156 not rerun (clocks are a Census step, not in the bench).

## Batch 7 and the final re-runs (2:22 am)
Batch 7 (Petrova 1.1 final, FIX 131b clocks): found nothing at tier 1; upside-down 2.
Batches 1, 3, 4 re-run on the final Petrova 1.1: batch 1 real tier-1 9 (upside-down 11), batch 3 0 (1), batch 4 9 (1). All real events are the same ones already traced to firm answers (eclipses; TIC 219807735 S60 scattered-light ramp; TIC 160602429 variability; TIC 437037262 ordinary wobble). Verdicts unchanged: found nothing.
TIC 437037262 re-tested for revival (2:01 am): in all 8 TESS-SPOC/SPOC sectors (2,957 six-hour windows, eclipses removed) 11.1% of windows dip at least as deep and 8.5% rise as high: not revivable. CONFIRMED.
Open tuning (BUILD-QUEUE T205 sub-item): TIC 134902657 and TIC 319011942 still leak eclipses (FIX 131b coverage switch does not fire for them).
