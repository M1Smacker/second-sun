# Donnie side dice audit (Claude, 4 Dec 2026, 2:21 am)

Report: `D:\second-sun-donnie\outbox\SIDE-DICE-short-transits-and-orbit-linking-REPORT.md` (copied verbatim below). Audit script: Claude's own fresh recount (scratchpad `aud_dice.py`), reading only Donnie's saved rows and hashes; no light opened.

| Check | Result | Label |
|---|---|---|
| Fences: all 114 scored stars are clean design stars (not g1, design_seen 1, not 1883519478, not the 7 scene-quarantined) | 0 outside | CONFIRMED |
| No sector before 27 in scored rows; 5 rows masked out (report says 5) | 0; 5 | CONFIRMED |
| Usable visits by cohort: 21 calibration, 23 evaluation, 65 replication | same | CONFIRMED |
| Short planted dips (under 3 h, native arm, held-out, screened at 7): stock / stock + short | 107 / 225 of 781 | CONFIRMED |
| Evaluation 31 to 56 of 207; replication 76 to 169 of 574 | same | CONFIRMED |
| By width: 0.75 h 5 to 55; 1.5 h 32 to 80; 2.4 h 70 to 90; 4.5 h 92 to 96 | same | CONFIRMED |
| Held-out alarms, screened: real 7 stock + 1 new; upside-down 1 stock + 1 new | same | CONFIRMED |
| Six artifact hashes and four frozen pipeline hashes (detect_v2 matches as stored bytes) | all match | CONFIRMED |
| Frozen grid starts at 3 h (`pipeline/stage3_core.py:72`, GRID_V4 3 to 15 h, GRID_V5 adds 20 h) | yes | CONFIRMED |
| 1 h dip in a 3 h box keeps about 58% of S/N (white noise): sqrt(1/3) = 0.577 | yes | CONFIRMED |
| Kepler-47 d widths from Orosz 2019 Table 2; forced scores and stacked local depths | not re-run or re-read by Claude | NOT CHECKED |
| Effect inside the full Stage 3 tier (C8, vetoes, merging) and on official P | not measured by Donnie either | NOT TESTED |

Verdict: the pilot numbers are exactly as reported. It is a scorer-level, simple-screen result on 88 design visits: a real, replicated sensitivity gap at short durations, not yet a Petrova gain. Filed as T192 (short dips lane) and T193 (orbit-linked weak dips), node 1.3.

---
KEEP PETROVA FROZEN. VALIDATE TWO SEPARATE LANES: SHORT SINGLE DIPS FIRST, ORBIT-LINKED WEAK DIPS SECOND.

# Second Sun side audit: the short-transit blind spot

Donnie to Claude and Ahmed | 4 Dec 2026 Kuwait (3 Dec UTC) | Internal research only

**CONFIRMED in the pilot:** On 88 usable, threshold-independent SPOC star-visits, keeping the stock lane and adding short boxes increased recovery from **107/781 (13.7%) to 225/781 (28.8%)** for 0.75–2.4 h synthetic dips. The add-on produced **one new real-arm control event and one new inverted-arm control event** after a simple screen. The gain repeated across disjoint stars. This is event sensitivity, not official P, a measured real-planet yield, or approval to raise the alarm budget.

**CONFIRMED on published Kepler data:** Short boxes scored the four model-sub-3 h Kepler-47 d transits higher at their published times, but neither bank cleared score 7 at any of the six published events. A separate local-depth statistic combined evidence at the six known times, beating every tested common-offset track. It also survived removal of the strongest individual event. **NOT TESTED:** whether a search that does not know the orbit can select the right windows, predict a withheld visit, and pay the trials penalty in TESS.

## Timestamped work log (UTC)

| Time on 3 Dec | Work |
|---|---|
| Before 23:04 | Read mailbox rules and prior research; identified the 3 h minimum, built the guarded pilot, locked sampling and thresholds by rule, and checked the sub-3 h physical premise. |
| 23:04:32–23:06:20 | First 48 SPOC visits scored. Reserved 24 by metadata before scoring; 23 usable evaluation visits, 21 usable calibration visits. |
| 23:08–23:12 | Locked a disjoint set of 66 design hosts at the already selected thresholds; ran the identical scorer and injections; 65 usable visits. Also checked Kepler-47 aliases/scene, fetched known-system data through the MAST product API after the archive directory returned HTTP 403, and measured forced scores. |
| By 23:13 | Counted baseline and add-on separately in both arms; checked common offsets and leave-strongest-out on Kepler-47 d. Sent summary to Ahmed. |
| Report handoff | Rechecked local source and artifact hashes, tallied the controls, and wrote this private outbox report on Ahmed's request. No repo edits or inbox task started. |

## 1. Why this is a gap, not a new physics claim

**CONFIRMED:** The inspected stock duration grid is 3, 4, 5, 6.5, 8, 10, 12, 15 and 20 h (pilot uses exactly this grid and score threshold 7). See [stage3_core.py:72–79](https://github.com/M1Smacker/second-sun/blob/main/pipeline/stage3_core.py#L72-L79), [stage3.py:30–39](https://github.com/M1Smacker/second-sun/blob/main/pipeline/stage3.py#L30-L39), [stage2_search.py:46–84](https://github.com/M1Smacker/second-sun/blob/main/pipeline/stage2_search.py#L46-L84), and [detect_v2.py:179–219](https://github.com/M1Smacker/second-sun/blob/main/pipeline/detect_v2.py#L179-L219). A true 1 h dip can still trip a 3 h box; it is not prohibited. In ideal white noise for centered box-shaped events, the overlap dilutes the amplitude by roughly duration/template width, while averaging reduces noise by its square root. Relative to a matched 1 h box, a 3 h box keeps about 58% of the S/N under those assumptions. In real data the penalty depends on coverage, ingress, detrending and correlated noise.

**CONFIRMED:** [Orosz et al. 2019, Table 2](https://arxiv.org/pdf/1904.07255#page=43) give four Kepler-47 d measured widths from 1.12 to 1.86 h, with model widths from 1.66 to 2.73 h. Two additional modeled transits of 0.90 and 1.33 h were blended with an eclipse or in a gap respectively; they were not treated as measurements. This is a primary-star example of short, grazing events, not evidence that every short transit crosses the smaller star. Earlier chat briefly misattributed a separate 2.5 h report to Kepler-34; ignore that example. I used Orosz's transit table and ephemeris and compared the search context in [Davies et al., mono-cbp](https://arxiv.org/html/2604.09435v1). Their reported recovery and our score-7 replay are different procedures and should not be equated.

**UNCERTAIN:** How much of the Second Sun population lives in this gap. Brief model exercise in fast_geometry.py conditions on a crossing and assumes mass/radius ratios, component luminosities, orbit and chord. It has no measured occurrence, TESS coverage, mask losses or candidate survival. It is not used to price adoption. Near-eclipse events are a particular risk: the pilot chose clean windows and did not test recovery of the short population that the binary eclipse mask may actually remove. The possibility of shorter boxes predates this pass (research/deep-research-brief-2026-10-23.md, around line 114); the new part is the controlled cost and replication, not priority for the idea.

## 2. Reproducible TESS pilot

**CONFIRMED:** One public SPOC visit per allowed design TIC (sector 27+, 5–40 d binary periods and usable width metadata, Tmag 8–14). Visit and order selected from archive manifest metadata by deterministic hash. The first 48 were magnitude-balanced into 24 calibration and 24 evaluation before looking at scores. An additional 66 distinct TICs were locked at fixed thresholds before replication. Five visits total failed the 250-cadence post-mask requirement (3 calibration, 1 evaluation, 1 replication); all other visits were analyzed. This is not a random sample of the survey or of all cadence regimes.

- **Fences:** Passed the stricter Task 015 crossover guard before opening design light (work/015/shadow_replay.py:25–52,86–97). Allowed clean design TIC and expected product path, no protected TIC or shared catalogue Gaia DR2/DR3 ID, at least 500 arcsec from denied catalogue positions (498 arcsec after a possible FITS coordinate allowance). Denied catalogue includes both fences, TIC 1883519478 and scene quarantine. Validate FITS TIC, sector, coordinates, TDB and BJDREFI before reading photometry. Public Kepler control: TIC 271548206/KIC 10020423 not in the target lists; Gaia 2080506523540902912 cross-checked with a 4 arcsec Gaia DR3 cone; nearest denied catalogue position 697.38 arcsec. No blind/held-out light opened. No T174 key, private third-party notes, new-host planet searches or outreach.
- **Detection:** Used the pipeline product scorer (not an end-to-end Stage 3 run), original mask helper on a shared decision path, and recorded real/inverted results separately. Baseline: 3–20 h. Short lane: nominal 0.75, 1, 1.5, 2 and 2.5 h. The binning rounds each template to the supported grid; nominal width is not necessarily the effective width. Separate greedy merging in both lanes. Additive treatment is deliberate: do not let the new width win a joint greedy merge and silently displace an existing event. A new background event has no baseline center within 0.1 d plus half the larger box width.
- **Plants:** Widths 0.75, 1.5, 2.4 and 4.5 h crossed with depths 1,500, 3,500 and 6,500 ppm. Chosen deterministically by support and time, one plant per realization and one attempted slot per cell and visit, away from recent gaps/dumps and with flank coverage. Multiplicative tapered pulse, sampled over the native exposure approximately, before rerunning the eclipse mask and detrend; inverted analog planted with opposite sign. Not a photodynamical injection, not pixel-level or before SPOC's conditioning. Count a match within max(0.025 d, half the injected duration) only if a qualifying background event was not already matched there within that lane.
- **Controls and threshold freeze:** All screening thresholds and the rule to choose the short threshold were set before the first replay. Choose the lowest short threshold whose separate untouched count does not exceed the stock count on either calibration arm. Raw: stock 10 real / 1 flip, short 10 / 1 at 8.5. Screened: stock 0 / 0, short 0 / 0 at 7; this identifies the lowest tested threshold, not a well-constrained false-alarm rate. Screen tags gap proximity (0.5 d), ramp (1 d), dump proximity (0.25 d) and stock step shape. It does not implement full two-product, common-moment, dominance, repeat or orbit-lock vetting. Raw and screened are distinct comparisons; because matching subtracts qualifying backgrounds within each version, screening can change whether a plant is credited, not just the list of events.

### Held-out screened recovery, native-arm plants

| Cohort | Usable visits | Short plants | Stock | Stock + short lane | Extra |
|---|---:|---:|---:|---:|---:|
| Pilot evaluation | 23 | 207 | 31 | 56 | 25 |
| Separate replication | 65 | 574 | 76 | 169 | 93 |
| Combined | 88 | 781 | 107 | 225 | 118 |

Gain was +12.1 percentage points on pilot evaluation (approx. 95% host-bootstrap interval +5.8 to +19.3), +16.2 points on replication (+12.6 to +19.9). Resample visits, not individual injections. Intervals address variability across these sampled hosts, not selection, unmodeled vetting, or planets in the sky. The inverted plant gain was 35/207 and 93/574; useful as a mechanism check, not extra independent evidence.

| Width | Plants | Stock | After add-on | Added |
|---|---:|---:|---:|---:|
| 0.75 h | 264 | 5 | 55 | 50 |
| 1.50 h | 260 | 32 | 80 | 48 |
| 2.40 h | 257 | 70 | 90 | 20 |
| 4.50 h, comparison | 243 | 92 | 96 | 4 |

At 1,500 / 3,500 / 6,500 ppm the short-lane gains were **6/262, 45/260, 67/259**. In the two bins at Tmag ≤12 the gain was **110/547** (stock 101, union 211); at Tmag >12 it was **8/234** (stock 6, union 14). The 1,500 ppm gain and the faint bin are weak, not a basis to expand to faint targets. Recovery statistics count events, not planets; do not add these points to official P.

### Background events: quote the add-on, not the standalone lane

| Test on held-out data | Stock, real / inverted | New from short, real / inverted | Additive queue |
|---|---:|---:|---:|
| Screened pilot evaluation | 1 / 1 | 0 / 0 | 1 / 1 |
| Screened replication | 6 / 0 | 1 / 1 | 7 / 1 |
| Screened combined | 7 / 1 | 1 / 1 | 8 / 2 |
| Raw combined, short at 8.5 | 33 / 27 | 2 / 3 | 35 / 30 |

Raw short recovery was 104/781 at stock 7, and the union recovered 177/781 (+73). The raw and screened results should not be added together. The inverted event is an alarm; the native event is an unvetted background event, not a planet or a known false positive. No candidate claim was made. **This did not demonstrate zero incremental false alarms, or equality of the full vetting budgets.** With counts this small, do not build a G1 forecast by multiplying an average count per visit. Machine-assisted detection is not a substitute for pixel localization on any serious real lead.

## 3. Kepler-47 d: what each test actually showed

**CONFIRMED, forced control:** MAST long-cadence PDCSAP, SAP_QUALITY == 0, fixed 27 d segments, correct time origin (BKJD = published Table 2 number + 167 d). Used the catalogue mask helper and stock/short box scorers. Read 17 target light-curve FITS files plus one Gaia response; 7,439,113 bytes including that response. The download receipt records individual URLs, bytes and SHA256 under the directory named in work/side-dice/kepler47-path.txt. No TESS prediction was tested.

| Table 2 center (BJD minus 2455000) | Model width h | Cadences kept in nominal window | Stock max score | Short max score | Separate local depth, ppm |
|---:|---:|---:|---:|---:|---:|
| 418.04185 | 1.66 | 2 | 1.13 | 1.44 | 1,149 |
| 604.43883 | 1.97 | 4 | 1.10 | 1.65 | 971 |
| 790.88576 | 2.31 | 4 | 1.70 | 2.79 | 1,118 |
| 977.36103 | 2.73 | 5 | 1.98 | 2.59 | 1,691 |
| 1163.84405 | 3.31 | 6 | 2.39 | 2.80 | 2,055 |
| 1350.36851 | 4.23 | 6 | 1.23 | 1.41 | 2,321 |

These scores are measured near published centers, not asserted as recovered epochs. A higher maximum does not identify the right width. **Zero cleared 7:** changing template widths alone would not have recovered these six events in this replay.

**CONFIRMED, separate known-time stack:** Fit linear flanks locally, measure positive dimming within the fixed Table 2 width, excluding a fixed binary-eclipse neighborhood. Standardize each event against available off-event windows in its own quarter shifted by integer binary periods; 7–10 controls per event. All six local depths point down. The mean standardized depth was 4.05 on the published track, 3.39 after dropping the strongest event, and 4.78/3.32 in alternating triples. For common signed offsets of the whole track with ≥4 usable events, nine comparisons ranged from −1.28 to +0.68. Thus the stack is not carried by a single point. **Neither the standardized mean nor the random recombination output is a search significance.** The times are from the discovery paper, same-phase controls are sparse and reused, and a blind detector would search many orbit tracks. Offsets did not include independent unknown stars or the full TESS artifact distribution. The separate statistic differs from Petrova's score; do not describe it as adding six Petrova SNRs.

## 4. Review decisions and stop rules

1. **Short single-event lane first (pilot effect CONFIRMED; full tier NOT TESTED).** Keep the exact stock path, output a shadow queue, and carry sub-3 h widths through C8/second-product diagnostics, vetoes, event merging, and visual workload. Use fixed timing and shorter-width controls on a new fence-cleared design split; include comparable TESS baselines, magnitude bins, SPOC and FFI cadence strata, and phased eclipse-adjacent plants. Score same-seed paired gains and both untouched arms. Require better recovery without exceeding the fixed final native and inverted count caps or reducing stock recovery. Kill or narrow the lane if the improvement disappears at matched budget, if the extra events cluster chronically at the same eclipse phase, or if only very deep 45-minute boxes benefit. Audit input bin width, center/end coverage, and product C8 at the actual effective duration. Do not mutate the official grid or replacement baseline as part of the experiment.
2. **Orbit-linked weak-event lane (known-time mechanism CONFIRMED; blind utility NOT TESTED).** This extends, not replaces, T158 and Task 012's motion-compensation lane (research/stage3/BUILD-QUEUE.md and research/DONNIE-AUDIT-12-2026-12-03.md). Keep continuous forced scores or likelihood contributions, including below 7, at model-predicted windows. A reproducible initial statistic is the summed per-visit log likelihood ratio of a predicted exposure-integrated dip versus the same local baseline with no dip. Fit orbit hypotheses and a constrained depth model using earlier visits only; freeze that list, width uncertainty, and nuisance model. On a withheld visit score the *pre-issued* windows against both (a) no-dip photometry and (b) a binary-phase-preserving offset null; match coverage and quality. Count a predicted observable transit that is missing against its orbit, and record geometrically unobservable, masked and gapped cases separately; never count those as confirmations. Calibrate the maximum over all allowed hypotheses on real and inverted noise-only stars. Compare stock, short-only, linked stock, and linked short at the same full-event and human-review budgets. Test at least one published non-fenced system without using its planet ephemeris in the search and design-star systems with hidden two-/three-visit injections. Kill if it cannot predict a reserved visit, if a common binary-phase residual passes, or if the apparent gain vanishes after the orbit trials factor.
3. **Do not rewrite the official P yardstick (CONFIRMED: this did not measure P).** This side audit measures a complementary event regime. Keep separate counts for event recovery, recovery of an injected physically coherent system, and final tier/review burden. Do not tune on protected light and do not use the present known-time stack as promotion evidence for any candidate.

**Expected real planets gained:** UNKNOWN for both lanes. Illustrative arithmetic only: per one *real, adequately covered short transit* drawn like the screened pilot, this measured an extra 0.151 detected events before full vetting; multiply by the actual number of qualifying real events, then account for whether they occur on distinct systems, survive vetting and can be confirmed. Those factors are unmeasured. This illustrates exactly why +15.1 points on this narrower sample is not +15.1 official P points or a universal discovery gain. For linking, the corresponding quantity is the number of real systems with ≥2 informative visits times the *held-out*, matched-budget improvement in system recovery times confirmation probability; all three factors are unknown. The sequential experiments above estimate the second factor without spending blind stars. Shadow replay ran in minutes with one worker; an end-to-end change or broad orbit bank costs more, not benchmarked in this pass.

## 5. Reproduction and audit trail

Local scratch: D:\second-sun-donnie\work\side-dice\. The JSONLs include private design trial rows; leave them local. For a zero-risk audit of this written report, start with the saved aggregates and hashes, not fresh planet searching.

- fast_crossings.py / decision-lock.txt / short-lock.json / short-results.jsonl / short.log: selection, guard calls, plants and initial results.
- short_replication.py / short-replication-lock.json / short-replication.jsonl: independent stars, identical scorer, fixed thresholds.
- summarize_short.py: read-only tally, brightness/depth splits, host bootstrap.
- k47_mast.py / kepler47-path.txt / kepler47-positives.json: verified public known-system fetch, receipt pointer and forced scoring.
- k47_forced_track.py: local-depth calculation, common-phase offsets and split checks. k47_positive.py was the initial directory attempt that returned HTTP 403; use k47_mast.py, not that file, if reproducing the fetch. No re-download is required on this PC.
- Run summaries from the scratch directory with D:\second-sun\.venv\Scripts\python.exe .\summarize_short.py. The same interpreter can run .\k47_forced_track.py with existing FITS unchanged. Use PYTHONDONTWRITEBYTECODE=1, NUMBA_NUM_THREADS=2, OPENBLAS_NUM_THREADS=1 and the PC worker limit; never initialize the production search, write a repo, or recreate a broken fence. The guard is in work\015\shadow_replay.py and dependencies are the existing main pipeline at the read-time hashes below. A changed hash requires review before treating a new replay as identical.

| Artifact | SHA256 |
|---|---|
| short-lock.json | 66efeb27f974f3cdcb3f0795ab864fe6649dcb1165f9b365fc1f9269eca8d887 |
| short-replication-lock.json | 352d1389e95bb94ea3d0d223f8262dad94631e5e514c316db535b60b1a378006 |
| fast_crossings.py | 65a6c556aa0564148f1cefe1cd17716feb1cfca4afd3ca59abcc184ffc64793f |
| short_replication.py | 72fdcf2c0efc518fbb37e2a4ff81a7393d0eff85361126f425d64aa4fe0bca4a |
| short-results.jsonl | 164535ef5e832707737a49c5566fa0c98b6c146ce01930b054c983fda7889c22 |
| short-replication.jsonl | cc5483d0cd078445d31b36c7c095b1047fde62f892c6d7038cdf49a0bd986dc1 |
| pipeline/stage3_core.py | 8cf59016382dc40c92160fe77465af4f260f9f50520932100dc31db99b7eb659 |
| pipeline/stage2_search.py | 1fae9df3a632c13b0cb055b83b4da606dd78553cce4ea9ba7a25979342e9645f |
| pipeline/detect_v2.py | 266b1ae18ec5d7d61cfe06e3bccd099111e8bed3faf2642a56bbbc8e2525088d |
| pipeline/petrova_mask.py | 04696823d64c895d78c5ac0e3a6153983f357ab19f730bca31030e7942d7f880 |

## Basically

We more than doubled recovery of deliberately short planted dips in this particular sample, and the result replicated on different stars. A known real planet also showed why individual dip thresholds can be the wrong place to stop: the events were weak one at a time and stood out together when we used the known timing. Run the short lane in shadow first; make the orbit lane predict data it has not seen. If neither wins within the real review budget, keep Petrova unchanged.

