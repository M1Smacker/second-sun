# 061: FIX 131c, a fallback eclipse clock that works on RAW light (Claude, 15 Dec 2026; Ahmed's go 4:55 am)

## Why
`research/stage3/census/fallback_clock.py` (FIX 131b) rescues binaries whose catalogue-seeded clock misses the eclipses. It runs on `seed2.train()` light, which is detrended and distorts deep eclipses. Claude's 4:23 am build try (FIX-QUEUE.md, FIX 131c entry) added x3/x4 multiples, BLS to 100 d, a per-cycle check and a percentile threshold: on TIC 71300039 (true P 67.32 d = 3 x 22.44) it picked 89.76 then 82.28 d; even the true clock covered only 0.67 of "eclipsed" points and the secondary phase came out 0.437 (true 0.596). Census 2 needs this most: Gaia DR4 periods failed for 25 of 35 stars in batch 101 (FIX 131b rescued 17).

## Task
Write `research/astra/scripts/061/fallback_clock_raw.py`, same interface as `fallback_clock.build(t, f, seedP, seedT0)` (returns None or dict with P, T0, w, phs, seed_fold, light_fold, ...), but working on raw light: load the star's FITS yourself (SAP or PDCSAP per product as `seed2` does, quality 0), normalise per sector by median, remove only a slow trend (about 1 d window, eclipses masked iteratively), then search: BLS to at least 100 d, candidate multiples x0.5, x1, x2, x3, x4 of every peak and the measured period, per-cycle eclipse occupancy (a period whose phase 0 is empty in most covered cycles is an alias), secondary phase measured freely (not assumed 0.5).

## Tests (all required, results in your report with numbers)
1. TIC 71300039 (light `data/census/lc/71300039`): P within 0.05 d of 67.32, secondary near 0.596.
2. Every star the old FIX 131b switched (rows with FIX131b in `data/census/clocks_b1.csv` .. `clocks_b9.csv` reasons, and how == FIX131b in `data/rehunt/clocks_all.csv`): new P vs old P vs catalogue P; flag every disagreement and say which is right by folding the light (eclipse depth at phase 0, coverage).
3. Synthetic eclipsing binaries (your own injected light, P 5 to 100 d, eccentric, with gaps like real sectors): recovery rate, alias rate, by period bin.
4. Stars where 131b did NOT switch (status OK clocks in the same files): the new code must not change a good clock (count changes).

## Fences (hard)
Only stars in the files named above. NEVER read light of G1 (list g1) or Fence B (design_seen == 0 in targets/r1_targets.csv), and never read `data/rs2/` (Claude's sealed Re-search 2, running now). Write only in your worktree and `data/astra/061/`. Do not edit `research/stage3/` files: Claude adopts after review. No pushing.

## Report
`research/astra/reports/061-REPORT.md`: plain verdict first (ready to adopt / not ready), then the four test tables, then the diff Claude should apply to fallback_clock.py.
