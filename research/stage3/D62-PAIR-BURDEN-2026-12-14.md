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

## Burden stage part 2, coverage and shape cuts (7:15 pm; `d62_shape.py`; seen stars' own searched product, upside-down arm on 2 - f)
Per member: T14 coverage >= 0.7, >= 2 points in transit and on each side within one duration, fixed-centre box delta chi2 >= 25 against a local linear baseline (+-2.5 durations); joint >= 100.
| set | arm | flag-cut pairs | pass coverage + shape |
|---|---|---|---|
| G2 | real | 90 | 13 |
| G2 | upside-down | 28 | 9 |
| G3 | real | 19 | 6 |
| G3 | upside-down | 13 | 3 |
Totals: real 19, upside-down 12, well under the 48-card cap; real exceeds upside-down by 7 pairs (not significant; eclipse-residual asymmetry expected).
Positive control (TIC 172900988 S21 QLP, Kostov et al. 2021 times and durations): coverage 0.92 and 0.74, delta chi2 1,369 and 1,308: PASSES (second transit coverage close to the 0.7 line). Load failures 0.
Verdict of the cheapest kill: the lane SURVIVES; without any physics filter the review burden is about 31 cards over 704 seen stars (about 2 h at Donnie's pace), and the real known planet passes every non-physics cut. The physics stage (orbit ensemble, both assignments, foreground roots) is the remaining 4 to 8 h build and would only cut further. Recommendation for Ahmed: adopt the D6-2 preregistration with this burden stage added as step 0; build after the Census list (it serves the Census search, not 1.1). Label: CONFIRMED (counts), LIKELY (recommendation).

## Correction (7:30 pm): the S21 control does NOT pass the flag cuts under the frozen c5
The census-runner control run (research/stage3/census_runner/KNOWN-CONTROL-2026-12-14.md) shows the SNR 15.7 transit carries c5, because frozen Stage 3 places the secondary at phase 0.5 (FIX 114) and the transit sits at phase 0.509 on an eccentric binary. My part-1 statement used T109's flags, which did not include c5. So: under Donnie's never-override list with the frozen c5, the lane loses its own positive control. The preregistration must compute c5 from the true secondary phase (the clock's phs). Burden counts above used the frozen c5 and may change slightly with the true phase (not re-run).
Re-run 8:01 pm with c5 from the measured secondary phase (`TRUE_PHASE=1 d62_burden.py`): pairs passing the never-override list G2 real 88 (was 90), upside-down 27 (28); G3 real 18 (19), upside-down 12 (13). Burden essentially unchanged (upside-down 39, cap 48); the true-phase c5 is safe to require in the preregistration and keeps the S21 control.
