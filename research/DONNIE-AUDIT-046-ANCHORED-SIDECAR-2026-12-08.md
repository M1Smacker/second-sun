# Donnie 046: should we build the two-dip add-on? Claude's audit (8 Dec 2026, 11:47 pm)

**How Donnie did: very well on the substance, poor on length.** His verdict **TEST FIRST** stands. Everything re-checked held. It corrects something Claude had passed on wrongly.

Original: `D:\second-sun-donnie\outbox\046-REPORT.md` (task: reading only).

## Re-checked by Claude
- **CONFIRMED:** the sample-size table and power figures (exact binomial, recomputed): 59 / 149 / 299 untouched hosts with zero new alerts to rule out 5 / 2 / 1 points; ten controls would still allow 25.9 points; 458 hosts with at most 4 new alerts passes 91.8% of the time at a true 0.5% rate.
- **CONFIRMED (`work/045/anchor_plants_045.py`, `assessed()`):** 045's "4 of 36" counts any matched center in the held visit plus any in the fitted visits, not both planted anchor crossings.
- **CONFIRMED (`work/045/anchor_controls_045.py`, `pieces()` and `evaluate()`):** held samples are stacked and the score used to rank paths includes the held visit. So **4 of 36 was never a forecast made in advance.** Claude's earlier "4 of 36 predicted the unused crossing" was wrong.
- **CONFIRMED (`work/045/common_045.py`, `admission_grid()`):** the search starts after 35% of each visit, so 045's coverage and workload figures are for a restricted slice.
- **LIKELY:** about 8 to 11 extra top-tier catches are worth one point of P (from the 968 eligible plants in five bins).

## Not re-checked
- His paper quotes and reading of the literature: **NOT TESTED** by Claude. Open the paper before using any one of them.
- The ceiling (how many of Petrova's missed planets the add-on could reach at all): **NOT TESTED** by anyone. It is the cheapest next check.

## Fences
He reports that text searches surfaced reserved example timing details in published papers (Kostov et al., STANLEY, mono-cbp preprint) and that he stopped and did not use them. Self-reported; the report as read contains no such timing.

## What it changes
1. No build of the add-on yet.
2. Next test, if run: first the timing-only count of usable second and third crossings and the ceiling on P; stop there if small.
3. Any later test writes the third-crossing forecast down before looking at that light.
