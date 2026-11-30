# Tests A to D: where more P could come from (Claude, 30 Nov 2026, 4:09 am)

**Plain verdict: no new route to 75. Test A says stop building linear detectors. B is unclear (no build). C limits all check work to 15.9 points at most. D failed.**

## Test A (A15): the best a linear dip search could do. STOP
- Rule, fixed before any result: under +5.0 points more than the notch, stop. **Result: +0.6 points (95% -3.2 to +4.1).** The verdict uses the notch comparison only.
- The method could even see each star's own unplanted noise, which a real search cannot. The sample was A12's 160 design stars and 1,427 planted crossings. No errors; its frozen and notch scores and alarms match A12's exactly on all 3,111 rows.
- Share detected and clean at equal alarms: frozen 65.5%, notch 70.1%, oracle filter 70.6%. Oracle minus frozen is +5.2 (+1.6 to +9.3). **That is not the rule's number**, and most of this gain is already in the notch.
- My prediction was +2 to +6 over the notch. It was too high.
- Caveat: the notch's upper limit (+4.1) is below +5.0, so the stop does not rest on a near miss. Crossings are not P: P also needs the tier checks.
- Exploratory, no rule: the oracle gains most on 3 to 6 h crossings (61.4% to 69.0%) and is not better than the notch at 6 to 9 h (75.3% against 80.1%).
- **What it does not cover:** non-linear searches, noise that changes inside a sector, binary phase, other stars, and pixels.
- Files: `a15_gls.py`, `a15_summary.py`; output `data/rs040/a15_summary.txt`.

## Test B: is our slow noise worse than in ordinary stars? UNCLEAR, no build
Fast noise is 1.00 times ordinary stars (95% 0.97 to 1.02, 107 stars). Noise at 5 hours is 1.24 (1.01 to 1.52), and the red factor is 1.16 (1.06 to 1.45). 2-minute SPOC light only, not QLP. `testb_noise.py`.

## Test C: what if the checks let planets through? At most 15.9 points
Releasing every blocking check on D1's new planets frees at most 15.9 points (149 planets), and 64 of them need two or more checks released. Its first alarm check failed (+323 real and +193 upside-down, against F4's +155 and +113), and I replaced it after that failure with planet-count checks. **My reason (the missing depth cap and second-product check) is LIKELY, not tested.** Use only F4 for alarm prices. `testc_holds.py`.

## Test D: does the sky background show which held dips are fake? FAIL
It removed 7 to 29% of G3 held dips and 10 to 26% of bumps (70% needed), and 21% of planet crossings also crossed its cut (limit 15%). `t167/testd_background.py`.

## What is still open
D2 (the lower threshold with the depth cap) and T167 (pixels). Both have their rules fixed. Neither result is known.
