# T184: known-planet test windows for Petrova (draft registration, 3 Dec 2026)

Claude, from Donnie pass 7 section 5 (`research/DONNIE-AUDIT-7-2026-12-03.md` line 126 on). **Status: DRAFT.** Nothing below is frozen until the open checks at the end are done. No flux of any window below has been opened for T184.

**Plain line:** test Petrova on real circumbinary planets, kept in two separate piles: (a) transits that already happened and are published (detection tests now), (b) transits forecast for future sectors (registered before the data exist, scored when they arrive). Direct planets gained: 0 by design; it measures whether Petrova sees real ones.

## (a) Known events, testable now
| System | Sectors | What is known | Status |
|---|---|---|---|
| TOI-1338 b (design star, `targets/r1_targets.csv` line 1045) | S89, S93, S96, S98 | Wang and Liu 2024 Table 1/3 times; Donnie 012 replay: 6 of 9 fitted transits seen natively, tier 1 at S6, S34, S37 | scored before in T109 (`T109-known-planets-2026-11-14.md` lines 10 to 39); reuse, do not re-tune |
| TIC 172900988 b | S21 (S44 to S47 as negatives) | Kostov 2021; Petrova found both S21 transits, held at tier 2 | scored; feeds D6-2 pair lane |

## (b) Forecast windows (Kepler-47, TIC 271548206; not on any of our lists, Donnie checked `targets/*.csv`)
Donnie's single N-body solution, BTJD (TDB). Widths are engineering tolerances, not probability bounds. Primary-star (A) events are the test; secondary-star (B) events are diagnostics only.
| Sector (dates) | Planet / star | Nominal BTJD | Model T14 (h) | Centre window |
|---|---|---:|---:|---|
| S119 (Jul 2027) | b / A | 4593.78822 | 4.79 | +-1 d |
| S119 | c / A | 4600.39706 | 6.33 | +-2 d |
| S121 (Aug to Sep 2027) | b / A | 4642.89824 | 4.81 | +-1 d |
| S126 (Jan to Feb 2028) | b / A | 4786.21538 | 3.78 | +-1 d |
| S127 (Feb to Mar 2028) | b / A | 4834.41916 | 11.28 | +-1 d (edge may clip) |
B diagnostics: S119 c/B 4597.80653, 4598.82235, 4602.68680; S126 b/B 4787.94342; S127 b/B 4834.30227 (grazing). S120 on chip with no nominal event (a blank, not proof of none). Kepler-1647 b (S120) is G1, FENCE A: excluded.

## Scoring (draft, from Donnie)
- Blind route: frozen Petrova once over each full sector; seal its output before joining it to the windows. Score per window: tier 1 / found but held / not recorded, only where the window is evaluable (at least 70% clean points inside the template and baseline on both sides).
- Forced route (separate, never mixed with blind): fixed time grid and durations 0.7, 1.0, 1.3 times the model T14, calibrated on at least 99 matched control families (399 if feasible); no claim if the calibration is too thin.
- Uncertainty clustered by conjunction. Product order fixed before data: SPOC 2-min first, then TESS-SPOC, then an approved alternative.

## Open before freezing (NOT TESTED)
1. The forecast times are NOT CHECKED against Orosz et al. 2019 (Table 10) or any second orbit solution. Must be checked by full reading of the paper plus an independent integration.
2. Identity and proper-motion fence check for TIC 271548206 at the time of the first read.
3. Camera schedule snapshot for S119 to S127 (dates can move).
4. Signed code and hashes for the orbit and window builder.
