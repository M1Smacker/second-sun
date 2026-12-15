# Census 1 complete (Claude, 15 Dec 2026, 2:43 am): all 9 batches, 415 binaries, Census Petrova 1.1
Plain verdict: 1 lead under check (not checked yet); everything else traced.
| Batch | Real tier-1 | Upside-down tier-1 | Outcome |
|---|---|---|---|
| 1 | 9 | 11 | all traced (eclipses, scattered light, variability) |
| 2 | 3 | 0 | 3 single events, tracing open (TIC 71300039 x2: wrong-period eclipse; TIC 358543427: scattered-light edge) |
| 3 | 0 | 1 | |
| 4 | 9 | 1 | all traced |
| 5 | 2 | 1 | the lead (one star, two dips, 1,111 d apart); details private in data/census/ |
| 6 | 0 (after FIX 131b) | 2 | |
| 7 | 0 | 2 | |
| 8 | 0 | 5 | guard: 0 problems |
| 9 | 0 | 0 | guard: 0 problems |
Lead checks passed so far: two pipelines in S19, transit shape, not binary phase, unique dips in all light, upside-down clean, centroid on target (difference image 0.1 px), only bright neighbour excluded, not a TOI, Gaia RUWE 1.045. Open: orbit plausibility, third transit search, two keys.
Tuning note: batch 8 has 5 upside-down tier-1 and 0 real; to mine for the mechanism (what lets upside-down bumps through).
Batch 8 upside-down mining (2:45 am): all 5 upside-down tier-1 sit in short, close binaries (P 5.3 to 6.1 d, eclipse width 0.17 to 0.22 of the orbit, secondary at 0.50) at phases 0.18 to 0.32, i.e. near quadrature between eclipses, 9,000 to 179,000 ppm. Mechanism (LIKELY): the brightening humps of close binaries (ellipsoidal/reflection, plus detrending pulled down by wide eclipses) become deep "dips" when the light is turned upside down; real light has no matching dips there, so the control arm is inflated, not the real arm. Tuning idea filed: test a quadrature-hump guard for wp > 0.15 binaries on the dev bench (real vs upside-down, known planet) before any adoption; NOT adopted.
Batch 2 traced (3:05 am): TIC 71300039 S63 = unmasked 43% secondary eclipse of an eccentric P 22.44 d binary (clock refused; FIX 131c filed); S100 = slow ~3,000 ppm wobble on a wavy QLP baseline (variability); TIC 358543427 S2 = QLP data gap, PDC shows only ~600 ppm (noise). None a planet. Census 1 final: 1 lead under check, all else traced.
