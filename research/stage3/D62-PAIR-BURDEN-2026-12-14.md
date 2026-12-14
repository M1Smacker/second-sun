# D6-2 same-conjunction pair lane: raw burden count (Claude, 14 Dec 2026, 7:11 pm; `research/stage3/d62_pairs.py`)
Question (decision: adopt Donnie's pass 7 section 2 preregistration and build the 4 to 8 h replay?): how many candidate pairs does the lane start from before its physics and shape filters?
Data: stored Petrova 1.0 dev runs (r1dev_*_seen), SEEN design stars only (FENCE B), G1 untouched. Pair = two primary events, same star-sector, both SNR >= 7, 0.25 d <= dt <= min(12 d, 0.75 P_bin).
| set | arm | events SNR >= 7 | pairs | stars with a pair | pairs with a tier-1 member |
|---|---|---|---|---|---|
| G2 | real | 4,516 | 1,691 | 212 | 18 |
| G2 | upside-down | 2,320 | 580 | 138 | 10 |
| G3 | real | 876 | 324 | 68 | 12 |
| G3 | upside-down | 587 | 158 | 53 | 3 |
Reading: about 2,000 real and 740 upside-down raw pairs on 704 seen stars. Donnie's pass line allows at most 48 cards per blinded variant and 2 h review, so the shape, coverage, held-reason and physics cuts must remove about 97 to 98% of raw pairs while keeping planted pairs. Real outnumbers upside-down about 2.7 to 1, the same asymmetry as eclipse residuals (dips not bumps), so the real-arm excess is not evidence of planets.
Plan change: the preregistration is adoptable only with a burden stage measured FIRST on the upside-down arm: apply the full non-physics cuts (coverage, shape delta chi2 >= 25 each and >= 100 joint, held-reason list, vetoes kept) to the 738 upside-down pairs and require <= 48 survivors before any plant is generated. That is a 1 to 2 h step and the cheapest kill. Label: CONFIRMED (counts), LIKELY (plan change). Decision on adopting the lane stays with Ahmed (big build).
