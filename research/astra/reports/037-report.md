# 037 T167 pixel trial score (Codex, runtime model/effort unverified; brief requests gpt-6-astra medium; 30 Nov 2026, 06:57 Kuwait)

**Process slip:** the first G2 evaluation took longer than expected because of inefficient bootstrap code. I requested its output twice before 30 minutes elapsed, contrary to the no-polling rule, and did not launch that evaluation with a background log/progress file. It completed. The bootstrap was then vectorized without changing the scores, windows, cuts or selection rule; final G2 runs took seconds. No forbidden data path was opened, and no other job was touched.

**Plain verdict:** found some G2 separation, but none of the three scores removes enough other dips, and coverage is poor. The selected score is frozen and the blind G3 file is complete. No G3 verdict.

**Branch:** `astra/037-pixel-trial-score`, no git writes or commits. **Tree:** node 1.6. Report destination follows Ahmed's chat instruction, `037-report.md`, rather than the longer name in the brief.

## Findings

1. **CONFIRMED: G2 does not establish a useful release check.** The selected empirical score judges 54/91 P, 9/70 K, 35/70 O and 23/50 B items. These coverage rates are 59.3%, 12.9%, 50.0% and 46.0%, respectively. None reaches 80%. Unjudged is not removed and never released. Among judged items, cross-validation retains 48/54 P and removes 8/9 K, 18/35 O and 13/23 B. Other-dip removal is only 51.4%, versus the trial's 70% requirement. These are G2 diagnostics, not application of the G3 verdict rule.

2. **CONFIRMED: three candidates, 268 matching-star groups.** Grouping uses exact magnitude equality and median-image correlation above 0.999, with connected components. There are 256 singleton groups, 11 pairs and one triple. Five folds contain 54, 54, 54, 53 and 53 groups, and 59, 57, 54, 55 and 56 items. No identified group crosses folds. Each held-out fold uses a cut learned only from judged P items in the other four folds. Evidence: `037_verify.py`, `verification-pre.json` and `verification-post.json`.

3. **CONFIRMED: empirical was selected before any G3 item access.** The rule, written before G2 results, maximizes the smaller of the O and B cross-validated removal rates, then K removal, then candidate order. The minima are 48.6%, 48.6% and 51.4% for Gaussian widths 0.8, 1.2 and empirical. This is a narrow lead, not proof that empirical is generally better. Candidate comparison and selection use the same G2 folds, so the selected result is not an unbiased estimate of model-selection performance.

4. **CONFIRMED: freeze preceded the one G3 scoring pass.** `data/astra/037/frozen.json` was written at **2026-11-30T06:56:31.9536863+03:00**, from `Get-Date`. It names `empirical`, cut **0.22571362324366961**, all settings, SHA-256 hashes of all four executable scripts, the G2 input digest, summary digest and test-output digest. G3 was then scored once with only the selected score evaluated. `g3-scores.csv` has 150 unique random item IDs and the requested columns: `id,judged,score,passes`. Post-verification checked file integrity and every cut decision without reopening G3 inputs. Source and freeze hashes remain intact. Hashes establish identity, not scientific correctness.

## G2 rates

Pass rates below are among judged items. Brackets are Wilson 95% binomial intervals. P means planted planet; K known fake; O other held dip; B other held bump.

| Score | Group | Judged / total | Pass % [95% interval] | Cross-validated pass % [95% interval] |
|---|---|---:|---|---|
| Gaussian 0.8 | P | 54/91 | 88.9 [77.8, 94.8] | 88.9 [77.8, 94.8] |
| Gaussian 0.8 | K | 10/70 | 10.0 [1.8, 40.4] | 10.0 [1.8, 40.4] |
| Gaussian 0.8 | O | 35/70 | 51.4 [35.6, 67.0] | 51.4 [35.6, 67.0] |
| Gaussian 0.8 | B | 23/50 | 30.4 [15.6, 50.9] | 26.1 [12.5, 46.5] |
| Gaussian 1.2 | P | 54/91 | 88.9 [77.8, 94.8] | 88.9 [77.8, 94.8] |
| Gaussian 1.2 | K | 10/70 | 10.0 [1.8, 40.4] | 10.0 [1.8, 40.4] |
| Gaussian 1.2 | O | 35/70 | 51.4 [35.6, 67.0] | 51.4 [35.6, 67.0] |
| Gaussian 1.2 | B | 23/50 | 26.1 [12.5, 46.5] | 34.8 [18.8, 55.1] |
| Empirical | P | 54/91 | 88.9 [77.8, 94.8] | 88.9 [77.8, 94.8] |
| Empirical | K | 9/70 | 11.1 [2.0, 43.5] | 11.1 [2.0, 43.5] |
| Empirical | O | 35/70 | 48.6 [33.0, 64.4] | 48.6 [33.0, 64.4] |
| Empirical | B | 23/50 | 47.8 [29.2, 67.0] | 43.5 [25.6, 63.2] |

The separate cuts are 0.2999193964208238, 0.21269623867527426 and 0.22571362324366961. Each is the linearly interpolated empirical tenth percentile of judged P scores. **Exactly 10% is impossible with 54 judged P:** this convention fails 6/54, or 11.1%, rather than exactly 10%. This convention was set before G2 results and is frozen; ties pass. No magnitude, cadence, duration or group-specific cut exists.

[Full G2 tables](037-g2-tables.md) give every candidate, all four labels, judged and total counts, pass counts, and intervals, both ordinary and cross-validated, for 30, 10 and 3.3 minute spacing, lengths <=6, 6 to 12 and >12 hours, and saturated versus other stars. These are reporting splits, not tuned cuts.

For empirical, ordinary P/O pass rates by spacing are 80.8%/53.8%, 92.9%/44.4% and 100%/46.2%. The separation is therefore not confined to differences between spacings, although small cells have wide intervals. At 30-minute spacing, 4/5 judged B items pass, a clear weakness. The one judged saturated P passes the full-G2 cut but fails its held-out fold cut; the saturated O and B items are unjudged. Saturated performance is **UNCERTAIN**, not a measured population rate.

Final-score Pearson correlations with spacing and frame count:

| Items | Spacing | Frame count |
|---|---:|---:|
| All judged | -0.0022 | -0.0555 |
| P | -0.3091 | +0.2563 |
| K | -0.2418 | +0.6289 |
| O | +0.0435 | -0.1390 |
| B | +0.0265 | -0.1098 |

Near-zero pooled correlations do not establish absence of dependence. In particular P has a cadence trend, and K has only nine judged items.

As a dependence check, 2,000 whole-group bootstrap draws give selected-score cross-validated pass intervals of P [79.6%, 96.4%], K [0%, 36.4%], O [32.4%, 65.0%], B [23.8%, 63.6%]. All candidates' bootstrap intervals are in `g2-summary.json`. These resample fixed predictions, not the entire fitting/selection procedure; neither they nor the binomial intervals include all calibration uncertainty.

## Method and checks actually run

All three scores compare a target template plus a constant/x/y spatial plane against the plane alone. The score is the fraction of weighted residual difference-image energy explained by the target, bounded by 0 and 1. A smooth change should be absorbed by the plane; a target-shaped change should add explanatory power. Squaring the projection treats both signs alike. It does not distinguish a planet from another change in the target's own light.

Event frames are within half a supplied length of the centre; flanks run from 0.75 to 2 lengths on each side. Only zero-quality, wholly finite frames are used. Each window needs at least three frames, 70% expected coverage and no internal or boundary gap longer than 2.5 cadences. Isolated missing frames can be tolerated; missing essential event/flank coverage cannot. The event mean is compared to the two flank means interpolated to its mean time. Metadata determines frames, pixels and expected noise, never an added classifier feature.

Noise uses flank adjacent-frame differences, robust MAD scatter, a photon floor from the median image and spacing, and a quantization floor. Pixels lie within radius four of the supplied position. Gaussian templates have widths 0.8 and 1.2 pixels. The empirical template subtracts a spatial plane fitted outside radius three from the median image, clips negative residuals to zero and truncates at radius 2.5. No official pixel-response file was used. Templates and noise do not use event sign or labels.

G2 exclusions were 136 window-gap failures and 23 windows with fewer than three usable frames. There were 122 frame-usable items; one additional empirical template had no usable residual shape, leaving 121 judged for that candidate. These omissions remain in the denominators. No relaxed settings were tried after seeing this poor coverage.

Runtime evidence:

- `037_tests.py`: synthetic target scores [0.99987, 0.86529, 0.99531]; smooth background [0.03704, 0.03142, 0.03400]; neighbour [0.02802, 0.03428, 0.02212]; pointing [0.00055, 0.00152, 0.00095]. These test cases were specified before the G2 score evaluation.
- The same target dip and reflected bump agree within 1.23e-15. Missing event, left flank and right flank each produce unjudged items. Selected-only evaluation reproduces its corresponding candidate score.
- Deliberately replacing target templates with zeros makes the target test fail. Restoring the original function passes. This is an actual runtime mutation, not a claimed hypothetical test.
- Independent full design-matrix least squares agrees with the projection formula to 1.12e-16 on synthetic data. `037_verify.py`, which imports neither scorer nor pipeline, re-fits all 122 usable G2 difference images, checks opposite signs algebraically, and matches available candidate scores within 3.91e-14. It separately reconstructs every G2 calibration cut, fold cut and label count.
- `037_verify.py --post` validates 150 unique output rows, unjudged handling, finite bounded scores, every frozen-cut decision, output checksum, freeze checksum and unchanged source hashes. It does not read G3 labels or re-score G3.

These are producer checks and an independent numerical method, not review by an independent person or agent.

Final static checks: all four scripts parse; their frozen hashes still match; both report files contain no en/em dashes; the G2 appendix is byte-identical to the generated table. `git diff --check` exited zero for tracked changes only, so it does not check the new untracked files. Evidence: `data/astra/037/static-checks.json`. The pre-existing `.codex_run.lock` was left untouched. Git emitted permission warnings for its global ignore file; no git write command was run.

## Files and reproduction

Scripts: `research/astra/scripts/037_score.py`, `037_trial.py`, `037_tests.py`, `037_verify.py`. All data and machine outputs are under `data/astra/037/`. No download. One Python process at a time, numerical libraries limited to one thread per process.

Safe verification command from this worktree:

```powershell
& 'D:\second-sun\.venv\Scripts\python.exe' -B research/astra/scripts/037_verify.py --post
```

The synthetic command is the same interpreter with `research/astra/scripts/037_tests.py`. Design, freeze and G3 commands reject repetition after their guards are present. Do not remove the guards or edit the frozen scripts. `g3-started.json` prevents a silent retry even after a failed run; `g3-complete.json` records completion and digests. The private per-item G2 output is `g2-results.json`; aggregate evidence is `g2-summary.json`, `tests.json`, and `verification-*.json`.

## What I did NOT check

- G3 truth, any G3 group guess or verdict, identities, external matches, raw cutouts, response files, unrounded items, original light curves, event tables or the planet bench. No G1 or held-out G2/G3 light was opened. The supplied trial items are authorized design-star data.
- The matching rule cannot prove that visually different sectors of the same unnamed star have been grouped. It is the required proxy, not an identity catalogue.
- No claim about all possible pixel scores, optimal windows, absolute noise calibration, non-Gaussian systematics, full-bench gains or real planet discovery. The synthetic shift is an idealized derivative-shaped change, not every possible pointing artifact.
- No literature claim was used as evidence. I read the supplied preregistration, all three amendments and Claude's RS-048 background notes; I did not independently read the cited papers and do not claim to have done so.
- Usage-panel values and the actual runtime model/effort were not independently exposed. No fabricated meter values. Full session-log fence review remains Claude's responsibility; I did not execute the checker with its broader data scan.

## STOP SIGNS hit

No scientific fence stop or accidental forbidden-file opening. The process-handling slip is disclosed at the top. The unavailable usage meter prevents verifying the weekly cap from the panel. The nominal 10% calibration has the explicit integer-sample limitation above. No score or setting was changed after freeze.

## QUEUE PROPOSALS (Claude files them)

None. Node 1.6 already has the trial and its fixed decision rule. Poor G2 coverage is a result of this trial, not permission to relax the frozen rule or start another download.

## IDEAS

None proposed in this bounded brief.

## Disagreements with Claude

None. G3 remains for Claude's one-time keyed verdict.

## Questions for Ahmed

None.

## Usage

Predicted before implementation: 30 five-hour points / 5 weekly points, cap 6 weekly points. Actual: NOT VERIFIED, meter unavailable through the exposed usage tools. Lesson: vectorize cluster resampling before running it, and treat an unexpectedly long evaluation as a background job rather than polling it. Account-wide historical meter values in RESUME were not reused as this session's readings.

Next: Claude reviews this handoff and applies the preregistered keyed verdict to the existing G3 score file, a small local recount with usage not measured; no new scoring or Ahmed decision is needed for that authorized step.
