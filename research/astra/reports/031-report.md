**Plain verdict: D1 fails rule(s) a, b, f, g; it does not qualify.**

# 031 duration-aware notch D1

Codex, runtime model and effort unverified; brief specifies neither. Branch `astra/031-duration-notch`. No git writes or commits. Tree nodes 1.3, 1.5 and 1.6.

## Findings

CONFIRMED as computed by the producer: the fixed 8-hour split was judged on new seeds 2026112201 and 2026112202. No cut or threshold was tuned. Old choosing, fresh and T156 results are exploratory.

| Population | n | B % | N1 % | D1 % | D1 minus B, points (95%) |
|---|---:|---:|---:|---:|---|
| choosing_all | 1098 | 48.105 | 49.942 | 49.480 | +1.375 [-0.656, +3.485] |
| choosing_possible | 968 | 48.404 | 51.343 | 50.365 | +1.961 [-0.213, +4.208] |
| fresh_old_all | 1064 | 51.827 | 53.772 | 52.746 | +0.919 [-0.660, +2.549] |
| fresh_old_possible | 941 | 52.182 | 54.276 | 53.138 | +0.956 [-0.723, +2.711] |
| T156_old_all | 2000 | 24.950 | 24.900 | 25.750 | +0.800 [-0.256, +1.830] |
| T156_old_possible | 1824 | 23.785 | 24.210 | 24.883 | +1.097 [-0.011, +2.200] |
| T156_old_reference | 222 | 34.207 | 31.653 | 29.623 | -4.585 [-8.598, -1.055] |
| fresh_new_all | 1067 | 48.015 | 49.141 | 49.326 | +1.312 [-0.388, +3.041] |
| fresh_new_possible | 956 | 47.191 | 48.364 | 48.333 | +1.142 [-0.791, +3.058] |
| T156_new_all | 1998 | 24.313 | 23.764 | 24.965 | +0.652 [-0.278, +1.537] |
| T156_new_possible | 1814 | 23.300 | 23.232 | 24.176 | +0.876 [-0.119, +1.854] |
| T156_new_reference | 227 | 29.070 | 28.083 | 28.524 | -0.546 [-2.933, +1.708] |

P and R give equal weight to five binary-period bins. Whole-star resampling keeps every trial on the same host together, so repeated trials do not pretend to be independent stars. Intervals use 10,000 draws, seed 2026112230.

| Rule | Outcome |
|---|---|
| a | FAIL |
| b | FAIL |
| c | PASS |
| d | PASS |
| e | PASS |
| f | FAIL |
| g | FAIL |

Untouched tier-1 counts: B {'real': 174, 'flip': 79}; N1 {'real': 165, 'flip': 77}; D1 {'real': 165, 'flip': 80}. New D1 events against B: {'real': 46, 'flip': 23}. Rule (e): -6.900.

TOI-1338 b: B 6/13; D1 5/13, same T109 context and missing-data outcomes.

## Per-bin, per-duration and per-crossing results

The companion `031-tables.md` contains counts and rates. Duration means the median observed crossing duration per planet; T156 has one duration. Bands are half-open. P within a band uses its populated period bins; absent bins are explicit. These splits are exploratory.

## Verification and limitations

CONFIRMED: both original draw designs reproduced exactly before reseeding. Both full endpoint tier identities and twelve adapted-scorer population checks passed. Synthetic tests cover duration-score arrays, normalized candidate ordering, selected step curves and mirror thresholds. Deliberate wrong-order, wrong-curve, wrong-threshold and one-point mutations are detected. The final saved point estimates were recounted directly by bin. Source hashes remained equal; equality proves byte identity, not semantic correctness. These are producer checks, not independent review.

Full endpoint tier identities reused complete stored pre-tier events. The detector endpoint dispatch was exercised on synthetic flux. This is not a fresh raw-light replay of every historical endpoint trial.

Evidence: `data/astra/031/draw-checks.json`, `detector-checks.json`, `identity-checks.json`, `adapted-scorer-identity.json`, `retier-checks.json`, `known.json`, `summary.json`, `verification.json`, per-worker checkpoints and logs.

## What I did NOT check

No fenced-star search, witness-star meter, sky search, frozen release, download, book edit or publication. No independent reviewer has assessed this implementation. The bench does not establish sensitivity across the whole sky.

## STOP SIGNS hit

The failed scientific rules stand as filed. No scientific setting changed.

## QUEUE PROPOSALS

None. Claude decides any adoption after independent recount.

## IDEAS

None outside the brief.

## Disagreements with Claude

None. The actual grid includes 20 hours. The all-N1 endpoint uses a cut above 20 hours; the D1 cut stays at 8.

## Questions for Ahmed

None.

## Usage

Prediction: 60 five-hour / 10 weekly points. Initial meter 1% / 0%. Final model-session usage is in `research/astra/USAGE.md`; background compute does not measure model usage.

Next: Claude independently recounts and reviews this result before any adoption decision; Claude required, review cost unmeasured.
