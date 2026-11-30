CAUSE FOUND

# 039: T170 synthetic pixel-light bias, node 1.5

**Plain verdict: cause found on made-up pixels; ten source issues need resolution or explicit successor rules.** Requested model: gpt-6-astra, medium. Runtime model and effort are not independently exposed. Branch: `astra/039-t170-pixel-light-bias`; no git writes or commits. Cap: 5 weekly points, 1.5 hours, 45 tool calls. Meter unavailable before and after work.

T169 remains stopped. No real pixel, light curve, event, candidate, planet-bench file or `data/t167/` file was opened. No download, pipeline import or original command-line mode was run. The detached sweep started at 07:51 Kuwait on 30 November 2026, with an estimated finish of 08:03 recorded before completion. This report was finalized only after its terminal state was read.

## Completed numerical evidence

CONFIRMED: independent raw-unit ridge fits reproduce the stopped experiment. The new generator preserves the original random draw order, but the ridge calculation and box contrast are independently implemented. Three pure source functions were AST-copied solely for a seed-1 cross-check; the original module, maker, test driver, pipeline and real modes were never executed.

Original source SHA-256: `8a25ab25f828e57ef82b27c1dd674a3eb35ed0d32b1a46a56e2cfa3aacace267`. This pins source identity, not correctness.

| Ensemble | Sign | Median kept (%) | Minimum to maximum (%) | 5th to 95th percentile (%) |
|---|---|---:|---:|---:|
| Seeds 1 to 6 | dip | 101.643048 | 100.805689 to 102.005648 | 100.972815 to 101.987679 |
| Seeds 1 to 6 | upside-down | 101.643042 | 100.805689 to 102.005648 | 100.972814 to 101.986877 |
| Seeds 1 to 30 | dip | 101.483647 | 99.846550 to 102.665777 | 100.353721 to 102.335133 |
| Seeds 1 to 30 | upside-down | 101.483645 | 99.846550 to 102.657286 | 100.353721 to 102.335120 |

These are spreads over synthetic noise/field seeds, not confidence intervals for real stars. All use the original 13-hour injection geometry. The 30-seed extension was specified before running; no seed was removed.

| Seed | Original dip (%) | Original upside-down (%) | Protected dip (%) | Protected upside-down (%) |
|---:|---:|---:|---:|---:|
| 1 | 101.933773 | 101.930563 | 100.013913 | 100.010762 |
| 2 | 102.005648 | 102.005648 | 100.000045 | 100.000045 |
| 3 | 101.474195 | 101.474191 | 100.000143 | 100.000143 |
| 4 | 101.695701 | 101.695688 | 100.000300 | 100.000300 |
| 5 | 100.805689 | 100.805689 | 99.999999 | 99.999999 |
| 6 | 101.590396 | 101.590396 | 100.000000 | 100.000000 |
| 7 | 101.607440 | 101.607440 | 100.000000 | 100.000000 |
| 8 | 100.927345 | 100.927345 | 99.999999 | 99.999999 |
| 9 | 101.730915 | 101.730915 | 100.000000 | 100.000000 |
| 10 | 100.880230 | 100.869601 | 100.000004 | 100.001417 |
| 11 | 101.160903 | 101.160903 | 100.000000 | 100.000000 |
| 12 | 102.665777 | 102.657286 | 100.008368 | 100.000000 |
| 13 | 101.429005 | 101.429005 | 100.000005 | 100.000005 |
| 14 | 101.936615 | 101.936615 | 100.000024 | 100.000024 |
| 15 | 101.243336 | 101.243336 | 100.000002 | 100.000002 |
| 16 | 101.108752 | 101.108752 | 100.000000 | 100.000000 |
| 17 | 101.261188 | 101.261188 | 100.000000 | 100.000000 |
| 18 | 100.115985 | 100.115984 | 100.000000 | 100.000000 |
| 19 | 101.493098 | 101.493098 | 100.000000 | 100.000000 |
| 20 | 101.513075 | 101.513075 | 100.000000 | 100.000000 |
| 21 | 101.883808 | 101.883808 | 99.999999 | 99.999999 |
| 22 | 102.190810 | 102.190810 | 100.000000 | 100.000000 |
| 23 | 100.644289 | 100.644289 | 100.000000 | 100.000000 |
| 24 | 100.796501 | 100.796501 | 100.000000 | 100.000000 |
| 25 | 101.382005 | 101.382005 | 100.000000 | 100.000000 |
| 26 | 102.453216 | 102.453192 | 100.021352 | 100.021352 |
| 27 | 101.966379 | 101.966379 | 100.000000 | 100.000000 |
| 28 | 101.009007 | 101.009038 | 100.003984 | 100.003984 |
| 29 | 101.779187 | 101.779187 | 100.000000 | 100.000000 |
| 30 | 99.846550 | 99.846550 | 100.000000 | 100.000000 |

### Causal decomposition and falsification

In raw aperture units the model output is `target + median - training_mean - fitted_slopes`. Apply the same inside-minus-reference contrast to each paired difference. The median term is constant and cancels. This is an exact additive decomposition, checked numerically on every baseline and ablation row. With no predictors at all, an independent scalar calculation gives **101.430569685%** on the old reference and exactly **100%** on the protected reference. It uses no pixels or ridge solver.

| Component added to 100% | Dip median (percentage points) | Upside-down median (percentage points) |
|---|---:|---:|
| Median offset | 0.000000000 | 0.000000000 |
| Daily training mean | 1.430569685 | 1.430569685 |
| Predictor slope response | 0.053077032 | 0.053075220 |

Medians of components need not add to the median of the sum; the identity is tested per row. A disagreement with the independent reference fit, a nonzero median-offset contrast, failure of the additive identity, or persistence of the excess after removing exposed reference days would have contradicted this explanation.

### One-change controls on the original six seeds

| Change | Old contrast dip / upside-down (%) | Protected contrast dip / upside-down (%) |
|---|---:|---:|
| `no_background` | 101.633521 / 101.633521 | 100.000000 / 100.000000 |
| `no_shared` | 101.425328 / 101.425360 | 100.000009 / 100.000009 |
| `no_wings` | 101.642893 / 101.642893 | 100.000000 / 100.000000 |
| `fixed_medians_choices` | 101.643048 / 101.643042 | 100.000094 / 100.000094 |
| `index_predictors` | 101.503654 / 101.503650 | 100.000050 / 100.000050 |
| `ridge_001` | 102.189807 / 102.188787 | 100.000048 / 100.000048 |
| `ridge_10` | 101.437754 / 101.437437 | 100.000020 / 100.000020 |
| `no_photon_noise` | 101.598686 / 101.598686 | 100.000000 / 100.000000 |
| `leak` | 96.964623 / 96.964605 | 97.108665 / 97.108662 |
| Hold training mean fixed in paired contrast | 100.212479 / 100.212472 | Not a production correction |

Predictor ordering changed in **992 positions across 60 signed runs**, which is not the same as membership changing. An additional selection-only check found **zero membership changes on seeds 1 to 6**, agreeing with the earlier T169 note, and **one predictor replacement on seed 10 in the upside-down arm** across all 30 seeds. The frozen-median/choice control on the original six seeds therefore changes predictor scales plus mathematically irrelevant column ordering, not membership. Evidence: `039_predictor_sets.py` and `data/astra/039/predictor_sets.json`. Target median scaling is eliminated algebraically by the independent raw-unit regression, which still reproduces the bias. The `no_shared` control regenerates photon-noise draws because its generator skips the shared-noise draws; it is a distributional control, not a perfectly paired one-factor intervention, and is not used to establish causality.

| Hypothesis | What would have refuted it | Interpretation |
|---|---|---|
| Global median normalization causes the residual excess | Raw-unit fit and zero median contrast still show the excess | Refuted as the remaining main cause |
| Daily training means contaminate the reference | Scalar intercept-only calculation gives no excess, or held-mean contrast removes none | Supported by independent scalar calculation and component subtraction |
| Background step is necessary | Bias remains without background subtraction | Check the no-background row; it is not necessary |
| Predictor choice or injected wings are necessary | Bias remains with index predictors or no injected wings outside the aperture | Check those rows; neither is necessary |
| One ridge strength alone causes the excess | Bias survives the fixed 0.001 and 10 controls | Check ridge rows; do not select a new strength from them |
| Photon noise or shared systematics alone creates it | Intercept-only noiseless model reproduces most of it | Refuted as a necessary cause; slopes/noise affect the smaller residual |
| The measurement reference is the source of inflation | Protected-reference contrast still has systematic excess | Tested on every seed and both signs |

The changes are diagnostic controls, not candidates selected for a new trial. The wings control removes only the planted signal outside the 3 x 3 aperture; it leaves the unplanted scene unchanged. Held training means are an oracle paired-injection diagnostic, not an implementable unknown-event photometry rule.

### Smallest correction and deliberately broken version

Implementation: `measure(..., protected=True)` in `039_pixel_bias.py`. For each day, reconstruct exactly the extraction training mask. Remove that day from the nearby reference if any training timestamp lies in the known injection support. Preserve the existing 5/20 frame minima: the fixed-geometry harness asserts them; the geometry check records unavailable cases. A reusable successor should return unavailable if they fail. This is a correction to the retention diagnostic only. It uses known synthetic injection support and makes no proposal to use unknown real event times.

- Dip: protected median **100.000000%**, range **99.999999% to 100.021352%**; **30/30** individual seeds within the unchanged 1% tolerance.
- Upside-down: protected median **100.000000%**, range **99.999999% to 100.021352%**; **30/30** individual seeds within the unchanged 1% tolerance.

Mutation: deliberately remove the reference eligibility guard, restoring the original reference windows on the identical fitted arrays. The original-contrast ensemble medians above are rejected by the same 1% check in both signs. This is an executed measurement-path mutation, not a different seed or threshold. The separate leaky-training row supplies a model-path negative control. Neither mutation is a new T169 verdict.

Coverage limitation: the original geometry retains only **21** reference frames, down from 144. The independent intercept-only geometry script checks 5, 8 and 13 hours at four day phases: all 12 remain measurable and return 100%. At 20 hours, three of four phases leave fewer than 20 reference frames and must be unavailable. Those phase checks are analytic, not full pixel fits. The correction does not erase off-dip brightening in the extracted light; its shape and effect on the actual downstream detector remain untested.

### Executed checks and artifacts

- Independent pixel fits: 30 baseline seeds, both directions; six seeds for nine ablations, both directions; baseline plus planted and unplanted fits for each setting.
- Seed-1 reference agreement and per-row component identity assertions; scalar intercept reproduction; nine toy source-audit counterexamples; 16 analytic duration/phase checks.
- Numeric outputs: `data/astra/039/baseline.json`, `ablations.json`, `audit_checks.json`, `geometry.json`, `validation.json`, and the two run logs. Only synthetic data is stored.
- Final static verification: seven new Python scripts parsed; report and script dash scans passed; completed-evidence and predictor-membership assertions passed (`039_verify.py`, `final_checks.json`). `git diff --check` found no tracked whitespace errors; it does not cover untracked files. Read-only git comparison showed no changes to the original T169 script or preregistration. The project-wide fence checker and independent review remain for Claude.
- Reproduce the main sweep: `D:\second-sun\.venv\Scripts\python.exe -I -B research/astra/scripts/039_run.py`. Run `039_audit_checks.py` and `039_geometry.py` with the same interpreter for the independent counterexamples. No original pipeline or real-data mode is needed.

The numerical sweep took 156.6 seconds for baseline and 284.4 seconds for ablations. No healthy-job progress or result file was polled. A single terminal process wait preceded reading completed outputs.

## Cause and proposed correction

CONFIRMED across the synthetic experiment: protecting the dip's own days does not protect the nearby reference days. Those other models can train on the dip. Their fitted training means fall, so subtracting them raises the nearby output. Measuring the dip against that raised reference exaggerates its depth. Predictor slopes add a smaller contribution. This is a time-dependent response, not merely a global median offset.

The proposed smallest correction is to the synthetic depth audit: retain reference frames only on days whose training excludes the entire known injection support. Keep the original 0.5 to 2 day reference bounds, 5 inside frames, 20 reference frames and 1% tolerance. If too few frames remain, return unavailable. This does not correct or hide the extraction's off-dip response; both the old local contrast and the protected contrast must be reported. It cannot rescue T169 or authorize real pixels.

## Read-only source audit, all node 1.5

Line references below are to `research/stage3/t169/pixel_light.py` unless stated otherwise. CONFIRMED means a code path or synthetic counterexample is established, not that a real trial suffered the consequence.

1. **High: PRF helper has unrelated data and output side effects. CONFIRMED, static.** Lines 312 to 319 execute the entire prefix of T167's `build_items.py`. That prefix reads T167's plan at its line 27 and fixes its output root to T167 at line 23. T169's lines 326 and 331 can then create/download PRF resources in that root. This is not an isolated PRF library. No such code was executed here. Extract pure geometry and pass a new task's explicit cache path; validate its PRF stamping separately.
2. **High: a stopped synthetic test is not an enforced real-data gate. CONFIRMED, static.** Lines 525 to 535 dispatch each real mode independently; no passing-test record or hash is required. Lines 483 to 490 mark measurement only after all work finishes, allowing a failed/interrupted measurement to be started again. A new task needs a fail-closed source-bound gate and an explicit started/completed/resume policy.
3. **High: injection amplitudes are not guaranteed to represent the same physical dip. CONFIRMED algebra, real impact NOT TESTED.** Lines 383, 404 and 430 inject a fraction of estimated target-star flux into pixels but a fraction of normalized product flux into current light. Aperture throughput, contamination and any product dilution correction are not reconciled. In the toy equal-star-plus-contaminant aperture, identical noise gives a ratio of 0.5 solely because one arm gets twice the normalized signal. The preregistration acknowledges blends, but the code does not establish equal physical injection units. Either calibrate both signals consistently or explicitly preregister the asymmetry and its interpretation. This report does not claim which correction any real product needs.
4. **Medium: the reported best current product may not be best on the boxes finally compared. CONFIRMED counterexample.** Lines 410 to 412 choose a product on its available boxes; lines 443 to 447 can compare a smaller subset afterward. Toy SNRs (100, 1, 100) win over (20, 20, 20) on three boxes, but lose 10 to 20 in geometric mean on the first two. The resulting ratio can be inflated relative to the actual best comparator on the final subset. Different products can also supply different moments at lines 403 to 408. Freeze a common comparison domain and an exact product-selection rule.
5. **High if catalogues overlap: star independence is enforced by campaign-star pair, not physical star. CONFIRMED logic; actual overlap NOT TESTED.** Lines 237 to 246 and 254 to 255 can place the same open star from two campaigns in different groups. The toy pair check passes while the unique-star check fails. The row bootstrap at lines 505 to 507 would then not be a bootstrap over independent stars. The global fence exclusion at lines 203 to 205 is a useful existing protection and is not the fault. Deduplicate physical stars before choosing groups.
6. **Medium: 3 GB is not a hard transfer or disk cap. CONFIRMED counterexample.** Lines 282 to 296 check the old total, then read and save the entire next response. A 2.99 GB total permits another 0.09 GB and reaches 3.08 GB. Retries and the separate PRF helper further complicate accounting. Bound streaming transfer, validate bytes and include every resource in the task's budget.
7. **Medium: same output timestamps do not guarantee the same exposure support. CONFIRMED counterexample; real effect NOT TESTED.** Lines 388 to 399 bin already-prepared current light but accept half a frame's expected samples. Eight surviving 2-minute samples pass a nominal 30-minute bin requiring 7.5 samples, while a pixel frame covers the full exposure. A partial mask or gap can therefore differ between arms despite identical timestamps. This is broader than nearest-frame matching. Specify minimum coverage, exposure integration and how masks propagate before real use.
8. **Medium: sparse tuning winner; low: rounded tie rule. CONFIRMED counterexamples.** Line 475 checks whether any setting has four usable stars, not whether the winning setting does. A setting with one ratio of 2 can win over four ratios centered at 1.5. Line 477 also rounds before comparing, so 1.1996 can beat 1.2004 as a supposed tie. Require a declared common usable tuning sample, sufficient winner coverage, and the intended exact tie rule.
9. **Medium: kept-depth denominator starts after background subtraction. CONFIRMED algebra.** Lines 39, 68 and 80 compare against the background-subtracted plain aperture. If background subtraction removed 20% of a planted signal identically from both arrays, the reported retention would still be 100%. Keep a raw injected-aperture reference and report background loss separately. The synthetic wing/background ablations address this experiment, not NASA PRF wings on real stars.
10. **Medium specification gap: real measurement has only the downward arm. CONFIRMED, static.** Lines 429 to 447 plant one sign. Only `run_test` supplies the opposite sign. The comparison section says both directions run, while specifying agreement on made-up light. A new task must state explicitly where both signs are required and implement it; no real sign-symmetry result exists.

The summary's four main threshold expressions at lines 511 to 518 match the original four pass rules, including strict bootstrap lower bound above 1.05 and missing-cadence UNCLEAR handling. This static correspondence is not a runtime test. Its validity still depends on the preceding sample, metric and unit issues. Lines 509 to 510 use whichever depth shares exist per duration without reporting their counts; a new task should declare and expose these denominators. The source also lacks explicit positive-finite noise guards before SNR division. NASA PRF orientation, normalization against actual images and the 15,000 flux calibration remain NOT TESTED here; no paper or external calibration was used as evidence.

## What a new preregistration must settle

- Define central retention, local contrast and off-dip response separately. Freeze the reference eligibility calculation, seed ensemble, phases, durations, missing-reference rule and mutation before any new result. Keep T169's outcome unchanged.
- Resolve the ten source-audit items above, including physical injection units, a common comparison domain, globally disjoint stars and source-bound gates. Name the allowed cache, data sources and hard download budget explicitly.
- Specify PRF validation and exposure-integrated planting, positive-finite SNR checks, both-direction scope, tuning coverage, per-duration counts and failure/resume behavior. Demonstrate the final synthetic gates on the final source before any real pixel.
- State what the experiment can conclude about photometry and what a later planet/alarm bench would still need to test. This report offers no view on whether pixel light works on real stars.

## What I did NOT check

No real data, pipeline loading/detrending/box search, original `--test` or any real-data mode, actual NASA PRF file, download, real catalogue overlap, real product flux calibration, planet recovery or false-alarm rate. Read all 536 source lines, all T169 preregistration amendments/outcome and the RS-049 note; also read the relevant PRF helper source through its check routine. No paper was read or relied on directly. This is producer verification, not an independent review of these new scripts.

## STOP SIGNS hit

No frozen or original source changed. T169's stop remains binding. The sandbox's existing launcher lock is unrelated and preserved. Usage meter and exact runtime model/effort are unavailable; readings and compliance with a measured bar cannot be invented. `rg` was unavailable, so subsequent inventory used PowerShell. One final bookkeeping command had a shell-quoting SyntaxError before its Python body ran; it was replaced with a standalone verification script. No git write was attempted.

## QUEUE PROPOSALS

Node 1.5, FIX: file the ten source issues above as prerequisites to any successor pixel-light task. Claude files the queue entries; none were edited here. No new real-data run is proposed as authorized work.

## IDEAS

None beyond the requested diagnosis, correction proposal and prerequisites.

## Disagreements with Claude

The remaining excess has a demonstrated training/reference mechanism; a global median shift is not sufficient to explain it. This does not dispute or reinterpret T169's stopped verdict. The equal-physical-injection assumption needs evidence before describing its SNR ratio as a fair comparison.

## Questions for Ahmed

None needed to complete this synthetic audit.

## Usage

Completed 30 November 2026, 08:04 Kuwait. Predicted 30 five-hour / 5 weekly points; actual unavailable. One numerical worker with at most two BLAS threads; no subagents. The detached job was not polled. Lesson: a protected target interval can still be measured against an unprotected reference interval.

Next: Claude reviews this report and the synthetic evidence before deciding any successor rules; short review, usage unmeasured, Claude owns the action.
