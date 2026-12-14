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

## Burden stage part 1, flag cuts (7:12 pm; `d62_burden.py`; no light opened)
Both members must pass Donnie's never-override list (not mirror/flipmatch, not burst/common moment, not c5 eclipse bank, not orbit repeater, not eclipse overlap, no momentum-dump flag); ramp, step and gap edge may hold.
| set | arm | raw pairs | pass the list | and neither 'dominated' |
|---|---|---|---|---|
| G2 | real | 1,691 | 90 | 62 |
| G2 | upside-down | 580 | 28 | 12 |
| G3 | real | 324 | 19 | 16 |
| G3 | upside-down | 158 | 13 | 3 |
Upside-down after flag cuts: 41 (15 without 'dominated'), already under the 48-card cap before any shape or coverage cut. Real: 109 (78), so the shape/coverage cuts must still halve the real arm. Positive control: both TIC 172900988 S21 transits are held only by gap edge, step and ramp (T109), 4.93 d apart (cap 14.7 d): they pass the flag cuts (burst and common moment were not replicated for that star, stated in T109).
Reading: the lane's burden is not the blocker it looked like at 2,000 raw pairs; the cheapest kill did not kill it. The remaining cost is the physics and planting machinery (4 to 8 h). Upside-down pair list saved to data/d62_flip_pairs_<set>.csv (private, not committed). Label: CONFIRMED (counts).
