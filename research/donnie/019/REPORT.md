PART 1: CONFIRMED eclipse-edge loss; do not shrink the catalogue mask globally. The narrower pilot padding did not clear the alarm gate.

# Task 019 | Four jobs

Git review copy: per-source results, exact freezes, planted truth and logs remain private in the mailbox; local links identify mailbox provenance, not Git artifacts.

## Part 1 | Short dips near eclipses (short dips lane)

**Scope note:** The initial manifest preflight missed QLP's underscore filename separator. I stopped that attempt before any science rows were written, kept its receipt, fixed the parser, and regenerated the metadata-only lock. Astropy also warned that it ignored XDG_CONFIG_HOME on Windows. The completed run redirected USERPROFILE, HOME, APPDATA and temps to the mailbox before imports. The initial attempt may have probed the default config location; no personal file was deliberately opened or inspected to follow up. Neither repo was written.

**UTC log, 4 Dec 2026:** 00:12 mailbox and rules read, Python workers counted; 00:13–00:15 scripts and lock written, preliminary manifest error corrected; 00:15–00:16:36 exact mask replay of 60 visits; completed counts independently extracted from JSONL and filed before starting Part 2. No downloads.

**CONFIRMED:** 60 fence-cleared design visits, two hosts per product/era × period bin, 12 visits per product/era. The Task 015 guard rejects protected TIC and Gaia aliases, keeps >=500 arcsec catalogue clearance, and verifies file and header identity. QLP is restricted to same-target same-sector SPOC good windows. Nominal periods assigned nearest 5, 10, 14, 20, 30, 50 days. The selected eclipse for each type is the catalogue clock nearest midvisit; offsets are at zero (inside/core), at the exact stock padded edge including clock uncertainty, and 1, 2, 4 catalogue widths from center on a hashed side. These are *catalogue* phases, not independent measurements of the actual eclipse center. When secondary metadata was absent the injection used explicitly labelled legacy halfway fallback; absent eclipse centers, inadequate input and overlapping masks are separate realities, not hidden losses.

Injected a finite-exposure 3,500 ppm box into the quality-loaded flux **before** `petrova_mask.remove`; reran the stock complement and the same scorer for each plant. “80% kept” is surviving integrated injected exposure versus input support; “finite” means the detector can evaluate a box near truth, not detection; “score ≥7” excludes an unchanged background already matching there. Recorded 2,120 placements at centers falling somewhere in the visit, including inadequate-input refusals; the five rows below each attempted 424 with ≥80% native availability required before measuring mask losses. Out-of-envelope clock types have no injection and are not counted. No multiple-visit population inference.

| Position | Adequate input | Stock ≥80% kept | Stock finite | Stock score ≥7 | Narrower ≥80% kept | Narrower score ≥7 |
|---|---:|---:|---:|---:|---:|---:|
| Inside | 297 | 0 | 2 | 0 | 0 | 1 |
| Padded edge | 299 | 0 | 263 | 117 | 66 | 121 |
| One width | 306 | 84 | 165 | 72 | 113 | 72 |
| Two widths | 298 | 198 | 208 | 123 | 196 | 122 |
| Four widths | 313 | 265 | 267 | 150 | 265 | 150 |

At the edge the stock score ≥7 by planted duration was 10/73, 31/75, 36/75 and 40/76 (0.75, 1.5, 2.4, 4.5 h). Stock finite scores at the edge by product/era were SPOC 67/68, TESS-SPOC 61/68, QLP pre-56 41/47, QLP 56–93 46/56, QLP 94+ 48/60. [Full strata CSV](../work/019/mask-strata.csv) includes offset, width, binary period, product era and primary/secondary, with sparse cells visible. [Truth beside every result](../work/019/mask-results.jsonl), [sample lock](../work/019/mask-lock.json), [decision lock](../work/019/01-LOCK.md), [code](../work/019/mask_bench.py) and [counts](../work/019/mask-summary.log). Source: `petrova_mask.py:75–89,139–175`; `detect_v2.py:33–90,179–219`; `stage2_search.py:46–63,144–170`. Taken together, mask geometry, input gaps, repeat masks and crossings of the *other* eclipse can all matter. No attribution of losses exclusively to catalogue padding at two or four widths.

**CONFIRMED standalone padding candidate failed.** Locked rule changes 1.5→1.2 only on catalogues with both secondary phase and width, retaining timing uncertainty and the repeat lane. The 66 additional ≥80%-intact edge plants bought a net four additional score-7 edge recoveries, while untreated native candidate counts went 34→40 and inverted 30→31 (3 and 1 respectively without a stock temporal counterpart). This exceeded the native pilot bar. Native/reversed alarm counts at this scorer stage include unvetted background events; not final tiers or claims. **Decision:** do not block the short dips lane on padding, do not enable this shrink, and do not treat in-eclipse incompleteness as fixed by shorter boxes. The priority for a separate near-eclipse rescue is a timing-certified, eclipse-subtracted lane with a separate alarm budget. **Gain:** 0 adopted; real planets gained unknown, since in-eclipse occurrence, usable exposed light, and tier survival remain unmeasured. **Cheapest kill test:** inject both signs about one independently timed eclipse in each era, include real no-plant controls, and stop if equivocal centers or overlapping residual eclipses consume the added recovery at matched tier/review budget. No duplication of Codex's full SPOC short-lane experiment.


## Part 2 | Pixel check

**PART 2: CONFIRMED useful for review, unsafe as an automatic veto.** Wrong-source decisions occurred even though the rule could abstain.

**UTC log:** 00:17–00:19 selected eight clean design scenes from the fixed header inventory; fetched Gaia and pixels; large archive requests that did not fit their bounded reads were replaced with safer 11×11 or 7×7 cuts for the same fixed stars. 00:19–00:23 ran fixed registered scene fitting, original control, and subpixel stress; no cases were tuned or swapped on flux. Verified receipts and saved all truth rows.

Method and reproducibility: [frozen rule](../work/019/02-LOCK.md), [sample](../work/019/pixel-lock.json), [scorer](../work/019/pixel_final_bench.py), [paired truth & decisions](../work/019/pixel-final-results.jsonl), [full three-way counts, including depth × separation × magnitude](../work/019/pixel-final-summary.log). Eight allowed design scenes passed, one SPOC target pixel file and seven TESScut stamps. Guard verifies catalogue ID and both Gaia IDs, WCS pointing, sector/BTJD, footprint and distance to every denied catalogue position before reading pixels. Catalogue Gaia positions propagated to observation epoch. Fit all plausible Gaia sources jointly on out-of-event pixels with the interpolated [MAST SPOC PRFs](https://archive.stsci.edu/missions-and-data/tess/data-products), and a small astrometric shift; no TGLC needed for the model by definition. Fixed 2.5 h core, baseline on both sides, quality zero, ≥75% core support. Use a difference image after projecting background and pointing-gradient nuisance space. Retain centroid direction as a diagnostic, not a criterion. Label only above SNR 5 and best-vs-runner-up Δχ² ≥9; these are decision cutoffs, not calibrated publication probabilities. Fit noise from first half of frozen clean windows, score later half (by frozen hash partition). Loss at neighbors matched to 500/1,500/3,000 ppm of **fitted target** contribution, not fractional neighbor depth. Fit and injection share the calibrated PRF family but injections include small subpixel offsets; scatter is not a comprehensive PRF error bar.

| Actual source | n | ON TARGET | OFF TARGET | UNRESOLVED |
|---|---:|---:|---:|---:|
| Target at 500 ppm | 96 | 2 | 3 | 91 |
| Target at 1,500 ppm | 96 | 32 | 3 | 61 |
| Target at 3,000 ppm | 96 | 54 | 1 | 41 |
| Real catalogue neighbor at 500 ppm | 84 | 1 | 17 | 66 |
| Real catalogue neighbor at 1,500 ppm | 84 | 0 | 77 | 7 |
| Real catalogue neighbor at 3,000 ppm | 84 | 0 | 83 | 1 |
| No planted loss | 96 | 1 | 3 | 92 |

A correct OFF TARGET report does not necessarily name the actual neighbor. Named neighbor was correct in 173 of 177 OFF decisions; target injections mislabelled OFF 7/288. Neighbors at 1–2 px: 47/72 correct OFF, 25 abstentions. At 2–3 px: 130/180 correct OFF, 49 abstentions, one miss labelled ON. Absolute Gaia G magnitude contrast ≤1 / 1–2.5 / 2.5–4 produced 25/36, 55/72, 97/144 correct OFF. These repeated injections reuse eight real stamps and are not independent sky-wide rates. Three no-plant OFF and one ON false labels matter more than a generous absolute threshold.

**CONFIRMED subpixel stress, not a real Gaia neighbor sample:** Adding a hypothetical competitor at 0.35 px with identical 1,500 ppm apparent loss gave just 9/96 correct OFF against 86 unresolved, while 5/96 planted target dips were mislabelled OFF. At 0.70 px and 3,000 ppm, 75/96 neighbor injections were correctly OFF, 21 unresolved; same trial target loss correctly ON in 52/96, wrongly OFF in 2/96. The hypothetical source changes the differential model, not the actual stamp photon noise, and no independent synthetic magnitude population is asserted. Quote the measured label, margin and coverage, not a false absolute error.

**L5 positive exclusion control**, separate prior measured evidence not newly searched: the known wrong-source case was off L5, with independent SPOC maps on three events pointing closer to the neighbor (about 0.35–0.49 px versus 1.27–1.30 px to L5); the crude centroid alone chose the wrong side once. See `research/DONNIE-AUDIT-16-2026-12-03.md` independent check and [report 016](016-settle-l5-then-four-studies-REPORT.md). Do not apply this to another lead without its own depth-matched local controls.

**Decision and cheapest falsifier:** ship the *protocol* for serious-queue human review, not an automatic veto. For any claimed ON/OFF require on-target and alternate-source injection confusion from the same scene/cadence, no-plant controls, acceptable astrometry, and where practicable another independently observed event or product. Mark inconsistent, crowded and low-information data UNRESOLVED and do not claim one star. Repeat with a second PRF model or deliberately shifted astrometry to quantify localization systematics before deciding a hard ceiling. Zero real planets gained claimed; true eventual benefit and harm unknown. The benchmark demonstrates reduced ambiguity in sufficiently separated deep scenes and a measured risk of discarding correct targets if automated.

**Downloads, successful stored payloads:** 106,478,058 bytes total, receipt records script/API URL, bytes and SHA per object in `data/019-pixels-20261204T001825Z/` (pointer [here](../work/019/pixel-data-path.txt)): SPOC and ESA Gaia metadata 44,627,292; 11×11 TESScut 18,781,522; 7×7 archive caps fallback 35,675,330; static official PRFs/indices 7,393,914. Bounded unsuccessful initial requests and local FITS extraction are not included in that stored-download total. No data sent outward.


## Part 3 | Orbit-linked dips: alias table

**PART 3: CONFIRMED working timing tool in its declared domain; not approved to forecast real leads.** On the nine usable design scenarios, two labelled events kept the true orbit but left a median four period families. A third usually narrowed the timing enough for a focused follow-up.

**UTC log:** 00:23–00:26 derived continuous period bounds and exact cycle enumeration, froze the sample, implemented and ran known/plant checks; 00:26–00:27 ran a broader Kepler prior stress, round-trip and brute-grid audits; filed before starting timing requalification. No downloads.

[Tool](../work/019/orbit_alias.py), [bench](../work/019/alias_bench.py), [lock](../work/019/03-LOCK.md), [results with full planted truth](../work/019/alias-design-results.jsonl), [validation log](../work/019/alias-summary.log). CLI takes binary period, epoch, mass ratio M2/M1, optional binary eccentricity and argument (radians); 2 or 3 increasing times with positive timing error bars in one time system; explicit period bounds; and named visit start/end pairs. Programs should use the same TDB zero point for every input. The pilot CLI refuses requests with a real target TIC field and is not authorization to use candidate dips.

**Method.** A projected primary motion changes the effective barycentric clock via an arcsine displacement. Convert each timing bound to an epoch bound after subtracting integer cycles. For each allowable cycle tuple, intersect all pairwise epoch inequalities as continuous functions of period. The code refuses regimes in which the projection and monotonic inequalities are not certified; enumerates all admissible tuples *within* certified model and period domain, not all physical orbits. Eccentric binary motion uses Kepler's equation and the specified primary reference; planet orbit is circular, coplanar, primary crossings only with no precession/width prediction. Geometric future windows use piecewise conservative bounds from period/epoch endpoints; visit rank counts pairs of aliases separated by distinct window signatures, including no geometric window, breaking ties by less scheduled time. This is not a probability of observation or a matched-filter threshold. Require separate aperture, real schedule, quality and coverage checks before interpreting a non-detection.

**CONFIRMED algorithm controls:** 60 simulated eccentric-binary truth tuples retained their exact periods and cycle counts, with five independently sampled dense inequality scans agreeing. The test uses an in-model truth population, so is about bookkeeping, not robustness to dynamics outside the model.

**Kepler-47 d supervision:** Used only the first two or first three of the measured midtimes in [Orosz et al. 2019 Table 2](https://arxiv.org/pdf/1904.07255#page=43) as inputs, using three times each quoted error plus a 0.03 d modeling allowance. Binary geometry from their [orbital parameters](https://arxiv.org/pdf/1904.07255#page=51); next three published cycles are the scored truth. The three fixed 27 d proxy visits are **Kepler-era time boxes, not real conditional TESS schedules**. First prior around 100–350 d admitted one family and all three held times, using circular or eccentric binary. Widening to 45–350 d left **four** aliases with either two or three early labels; all three later events remained in their forecast windows. No proxy visit separated those four by window signature. In the eccentric branch the total window widths at the three held visits shrank from about **0.53/0.82/0.83 d to 0.30/0.48/0.67 d**. Thus an extra timing may narrow the practical window while leaving period ambiguity. Previously published timings are not a blind discovery; the exercise measures retention after chronological input withholding. [Frozen predictions](../work/019/kepler-alias-predictions.json), [wider-prior predictions](../work/019/kepler-alias-broad.json).

| Design replay | Admitted | True period retained | True late center covered | Median alias families | Median union time in last visit |
|---|---:|---:|---:|---:|---:|
| Exact earlier labels, two | 9 | 9 | 9 | 4 | 1.67 d |
| Exact earlier labels, three | 9 | 9 | 9 | 1 | 0.135 d |
| Earlier labels measured on injected light, two | 9 | 9 | 9 | 4 | 1.67 d |
| Earlier labels measured on injected light, three | 8 | 8 | 8 | 1 | 0.120 d |

Twelve bright allowed design histories were locked by hash from 018 validation. Nine yielded a geometry-positive planted model by the fixed search cap; no late flux was used to assess the alias forecast. True continuous period and epoch, mass ratio, eccentricity, argument, early and held crossing, depth and duration are stored beside each trial. Native plant depths 3,500 or 6,500 ppm, width 1.6–3.2 h, eclipse mask rerun before scoring. Local profile fitter was given a neighborhood around each planted event and withheld measurements below its score gate; fixed ±0.045 d timing allowance. Eccentric **binary** values in these tests were supplied exactly. This is **conditional on having a credible set of identified windows**, not a discovery/recovery rate from a blind search, not a test of all orbital priors, and not a replacement for the zero held-out blind recovery in 018. Compare both timing cases on the same nine oracle samples; the flux third-label comparison has one refusal.

**Decision:** use sandbox-only as an alias and observation-information table; show remaining period bands and whole feasible exposure, not a single best-fit actual target date. Before pilot application, inject mismatched eccentric planets and perturbed binary priors into new design scenes, run exact coverage masks, and reject the plan if held truth drops out or the union windows do not shrink at matched false-control budget. Real planets gained unknown, no adopted changes. At least one third timing may be worth more for this use than adding weak events to a blind global search.


## Part 4 | Timing test v2 requalification

**PART 4: CONFIRMED PASS at the unchanged engineering gate, 18/20 fresh controls.** The frozen 17/20 result stands. No permission to launch the independent timing draw or change the default filter is implied.

**UTC log:** 00:27 reviewed old lock, reader and three failures; 00:27–00:29 added exact-column eligibility and ran all old plus new fixtures; an initial scratch freeze stopped on a missing helper alias before cohort scoring, corrected and logged. Locked 20 fresh cases before running the fitter at 00:29:45; separately recounted qualified controls, fit outcomes and stored truth. No new downloads for Parts 3 or 4. No new marks on any protected star, no candidate claim.

**Old failure diagnosis, CONFIRMED from exact raw/FITS cadence counts and saved scores:** S86 SPOC old control A secondary had 331 raw core rows and zero QUALITY=0; old control B primary 146→0; old control C secondary 219→0. For old control B secondary the core had 162→0 and the old fitter separately reported competing center rather than accepting an offset fit. Both selected evaluation PDCSAP and alternative SAP are absent *after the same QUALITY=0 rule* in those cores within the original same SPOC file. So “not enough finite PDCSAP” was the real reader outcome, but it was not solely missing PDCSAP; just falling back to SAP within those exact files would not repair the lost cores. Independent reference-product positives are still valid in their own product. [Old counters](../work/019/t189-old-failure-cadences.json), [count script](../work/019/old_t189_counts.py), [original failure score](../work/016/t189-control-scores.json).

**Fix only the tested failure:** change qualification, not the optimizer, to verify exact frozen evaluation-column finite samples at QUALITY=0 around the catalogue primary and secondary, deduplicated, with required core, flanks, shoulders and outer support before freezing. Keep a predetermined product order and permit an alternate distinct-family pair only *before* freeze if support is unavailable, never after a bad score. A continuous timestamp/alternate SAP fixture passes the old metadata-style coverage and fails as soon as the exact evaluation secondary becomes unusable; duplicates cannot make it pass. Re-ran all 13 incumbent fitter fixtures, including flat light, slope-only, inverse, missing shoulders, competing centers and invalid time, plus the exact-column refusal. The optimizer is byte-identical to Work 016. Core signed evidence, capture window, uncertainty and original scoring tolerances unchanged. [Preregistered rule](../work/019/04-LOCK.md), [proposed isolated harness diff](../work/019/timing-eligibility-proposed.patch), [fixtures](../work/019/timing-fixtures.log), [runner](../work/019/timing_requalify.py).

**New control set:** 134 eligible-by-metadata stars after excluding old 20 and hosts already used in 019 mask/orbit work; froze exact evaluation paths, columns, independent-product SAP reference centers, cycle labels and code hashes under the unchanged 10 SPOC / 5 TESS-SPOC / 5 QLP quotas. Among attempted configurations the qualification logged nine actual-column support refusals and ten independently certified reference refusals. Refusal counts are attempted configurations, not stars. Evaluation before lock used only the usable-time mask, never fitter scores or a reference-centered fit. Held products were not swapped after freeze. Freeze SHA256 e03c5a876bf4fb4c5654ea6efa5a864a39fdde9a0cd24a0c4dab719ced52fd9a.

| Product | Hosts passing |
|---|---:|
| SPOC | 9/10 |
| TESS-SPOC | 4/5 |
| QLP | 5/5 |
| Total | **18/20** |

39/40 centers measured, 37/40 anchors satisfying every fixed gate. All 39 measured centers were within timing tolerance; maximum absolute center error 413.81 s. S17 TESS-SPOC failed both uncertainty bounds: 900.0075 s half-cadence floor versus 900.000 s fixed cutoff, although measured displacements were 53.84 and 20.83 s. No rounding exception was applied. S88 SPOC secondary refused unresolved shoulders/flanks or a central gap after fitting despite catalogue-window eligibility; suppression is the correct behavior, not justification to remove the guard. Retain both failures. [Freeze](../work/019/t189-requalify-freeze.json), [scores](../work/019/t189-requalify-scores.json), [independent verifier](../work/019/final_verify.py), [verifier result](../work/019/final-verify.log).

**Decision:** the exact revised test harness cleared its gate; send the eligibility approach for independent review and freeze any new timing trial before using it. This is sample qualification on known eclipses with independent alternate-product reference, not a 90% population estimate or a declaration that the original fit failure is fixed everywhere. Real planets gained unknown and zero claimed. Cheapest falsifier: reserve another clean design split with 30-minute boundary and gappy secondary examples, verify the exact product/column before its lock, and ensure real flat/inverted and duplicate cadence negatives still refuse without walking the original gate back. The results should not be used to authorize blind searches.

## Basically

1. The current eclipse mask strongly clips short dips near catalogue eclipses. Shrinking it indiscriminately was not worth the added alarms.
2. Pixel localization helps with well separated signals. Its mistakes mean a serious dip needs scene-matched injections and human review, not an automatic rejection.
3. The orbit tool keeps alternate periods and windows. A third measured dip narrowed the design follow-up interval, not always the period aliases.
4. The timing qualifier reached **18/20** after fixing what counts as observable in the exact input column. One coarse-cadence boundary and one uncertain secondary still failed honestly.

No repo, Petrova settings, frozen records or protected samples changed. The final verifier re-derived the timing gate and confirmed truth fields are present on all 2,120 mask placements, 1,404 pixel trials and nine orbit scenarios. Task 019 requested artifacts and reports stay in the private mailbox.

