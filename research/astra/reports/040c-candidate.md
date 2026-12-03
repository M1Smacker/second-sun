# 040c single candidate proposal, before unseen confirmation

Written 3 Dec 2026, after the 05:52 Kuwait clock reading. Tree node 1.6.
This is the one proposed candidate, K. It is not a preregistered verdict,
production freeze, or permission to expose a confirmation seed to Codex.

**Expected possible-planet gain: +2.67 percentage points, choosing 95% range
+1.37 to +3.99.** Choosing P is 51.07 [46.55, 55.43] versus B's
48.40 [43.89, 52.67]. This is a selection-biased expectation, not a predictive
interval or a guaranteed confirmation gain. No confirmation has been run here.

## Exact combination

Select `V0/cap4 +ramp +gap +eclipse` from `040c_rules.py`, option index 12.

1. Keep frozen Petrova 1.0.0's ordinary box detector at 7 and original mask
   behavior. No M2 timing change, D2 threshold reduction, or notch.
2. Use `033_radii.load` with the existing files, exactly as scored. The cap in
   ppm is `1e6 * min(1, (0.2009 / min(valid_radii))**2)`. With no valid positive
   finite radius, no cap is imposed. Sources: host header, TIC radius, Gaia
   GSP-Phot and FLAME through the existing cross-match. This does not mean all
   four sources exist for every host. Do not extend catalogue coverage silently.
3. After the unchanged tier context and dominated calculation, clear `ramp` and
   `ecl_overlap`. Replace `gap_dump` by `known_interval_overlap OR ('momentum dump'
   in flags)`. This releases gap-edge-only holds while keeping known spacecraft
   intervals and all momentum-dump holds.
4. Require primary product, unchanged threshold 7, unchanged tier acceptance
   `{1A, 1B, 1L}`, and measured depth at or below the available cap. Retain every
   other hold, including C5, step, repeat, orbit lock, phase veto and mirror.
   Apply identical code to both arms. Do not add the secondary-phase proposal,
   alternate-product oracle, step release or event-local eclipse rule.

The executable bench definition is the existing option in `040c_rules.py`;
the prose is a review aid. Guard context remains the scoring harness context.

## Why this combination

On choosing data it meets both observed alarm gates: real 164 [120, 220],
upside-down 73 [48, 104]. New events are 47 [32, 65] and 20 [11, 31], giving
rule-3 excess 1.0 [-27.1, 28.4], below 5 under both matching definitions.
These intervals do not override the count-based limits.

The extra eclipse-overlap release adds 3 possible real catches and 3 bumps over
the four-source C3 stack: +0.32 [0.00, 0.74] points on real, +0.31 [0.00, 0.73]
on flip. K gains 30 possible real planets and loses 4 versus B. Its possible
flip gain is +2.83 [1.49, 4.18]. No context-diagnostic outcome changes for K.

Box at 6 with the ramp/gap releases breaches the alarm budget. The smaller
box-at-6 plus cap and eclipse-overlap release also fits the budget, but gives
no clear gain advantage over K and changes detection. K leaves detection
unchanged. This is a choosing-data engineering choice, not evidence that K's
true gain exceeds that alternative. No historical-fresh scores select K.

## Reference hashes

These identify the reviewed bench definitions, not proof of correctness:

- `040c_rules.py`: `ce44c309ec8e5377c82be188a90d4b690edc1cca9a585216a31d922404471ec9`
- `040c_score.py`: `9ee80f204038d0a4fa03e9a9b890890491c74a462275a50365f363408bd2c438`
- `033_radii.py`: `f722747b0220f9e20770f31e3f4c3f17f504a2c7ab3b30c469c15ab44e2bd5b2`

Input digests are recorded privately in `data/astra/040c/delivery.json`.

## Confirmation handoff

Claude reviews K, locks the production-candidate copy and complete input
manifest, and owns the single unseen confirmation under the approved small-step
rule. Both the official reduced-before-context score and identical-full-context
diagnostic must be filed. Keep the official any-match rule and one-to-one
diagnostic beside it; disagreement must be disclosed, never resolved by choosing
the better score. Preserve both possible-planet and all-observed counts.

Fresh gain, T156/Saturn compatibility, the complete fairness/unchanged-star
identity gates, known-system behavior, eye review of every new real alarm,
independent recount, and Ahmed's final yes remain unestablished for K. The
choosing bin and stratum intervals are diagnostic, not an equivalence proof.
No failed confirmation may be tuned and rerun under this proposal.

Next: Claude reviews this single proposal and its evidence before owning the
confirmation; review usage is unmeasured and no extra Codex allocation is requested.
