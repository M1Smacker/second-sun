# Donnie audit 067: L23 clock, Census 3 preparation, Petrova bug hunt (Claude, 20 Dec 2026, 2:36 pm)

**How Donnie did:** careful, honest and useful in finds, but very little was run. He found two real code defects in the frozen L22 code (CONFIRMED by me on the real code and fixed in Petrova 1.7 as FIX 153) and finished an exact archive plan for all 235 strict-lane stars (4,288 files, about 5.8 GB estimated). But he ran nothing (no L23 replay, no downloads, no direct tests), because 067 said "at most 3 workers" and he counted all 8 Python processes on the PC, 6 of them mine. That was my wording's fault; he followed it. Logged active time: 65 seconds timed (lower bound). I also missed his report for an hour (filed 1:21 pm, read 2:25 pm); rule added (CLAUDE.md: check Donnie myself every status).

**Verified by me:**
- L22 gap and product seam (his C1): CONFIRMED on pinned_p16 with invented FITS files (research/stage3/census/l22/fix153_test.py): a 1.5% dimming either side of an orbit gap gives 2 false deep dips (dmax 0.015). Fixed in pinned_p17 (FIX 153: one product per sector, files split at gaps over 0.5 d).
- Duplicate moments from co-exposure products (his C2): CONFIRMED: deep_light stacked SPOC, TESS-SPOC and QLP of one sector (test: 480 extra QLP points; TIC 396977795: 21,042 points to 16,837 after the fix, same deep dips and period 22.801 d). Fixed by the same FIX 153.
- dp_P receipt (his C3): CONFIRMED as a labelling issue only (dp_P shows the base period when 2P gave the evidence); no decision changes; not fixed.
- Census 3 pilot roster and queue: consistent with my batch 300 (56 stars). His note that the 20 controls cover only 5 strata is filed in the Census 3 lock draft's caveats.

**Next:** task 068 written (unblocked: limits are his own processes; run L23, his tests on the real code, download the 179 strict-lane stars not in the pilot, then conditional lane).

---

# Task 067: L23 binary clock, Census 3 preparation, and Petrova audit

**Verdict: partial.** All 235 Census 3 targets now have an exact public archive plan (4,288 file references); all 18 L23 targets passed metadata/fence preflight. Three copy-only audit patches are staged. The PC still had eight Python processes against a three-worker limit, so no light was downloaded or replayed and no direct Python regression ran.

## A. L23 replay

The inbox supplies a new TIC/batch-only release (18 rows); the previously denied private inputs remain unopened. The local runner checks the exact roster, independent fences, known-system/protected alias exclusions, batch membership, per-target containment and the frozen Task 066 clock hash before it reads any light. The output separates the fitted repeat period from orbital-period certainty and records the top eight alternatives. It compares against the requested chain p_bin_d and keeps the chain clock P separate where present. No external truth is implied by either agreement or disagreement. NOT RUN: machine worker cap.

## B. Census 3 light preparation

36 priority pilot targets and 20 matched controls are distinct and all are in the 235-star strict roster. The frozen 235-row queue is 56 pilot first, then 179 remaining stars; none was re-picked. Queue SHA-256: 77693e8988a8eec5e5eb7a5d86649bfdca7a729bce4cebbb3ec072b760f09703. The acquisition harness is staged, unvalidated on live archive. Product identity, sector, FITS headers and content hash are the only permitted checks for this part; no time/flux rows or search. Archive service failure is not missing data. A 50,000,000,000-byte budget cap is conservative. NOT RUN: machine worker cap.

## C. Frozen 1.6 audit

Suspected L22 seam bug: stage2_search.py lines 209–241 load per-file data sequentially and run a moving average across each whole sector. Two nonadjacent shoulders can therefore count as one deep anchor, whether a forward gap or a backward product time reset. A second implementation of the six-sample arithmetic reproduces false 1.6% admission in both cases (stock 1% minimum), and rejects both when split. A genuine 2.6% event is unchanged; flat and brightening controls stay rejected. This is an arithmetic witness on invented input, NOT a direct Python regression run or proof that any project event was affected. Direct test and copy-only candidate staged, not yet run. Splitting runs can lose a legitimate eclipse at a gap edge; measure that before any adoption. 

Sources for archive preparation: STScI's TESS MAST guide (https://outerspace.stsci.edu/spaces/TESS/pages/30278757/7.0%2B-%2BTips%2Band%2BTricks%2Bto%2BGetting%2BTESS%2BData%2BAt%2BMAST) and astroquery Observation Queries (https://docs.astropy.org/projects/astroquery/en/stable/mast/mast_obsquery.html).

## Operations

No release for the sealed known systems, G1, Fence B or other restricted data. No files changed in either stock repo. No published or external claim. Timing is logged separately; do not infer active time from wall-clock gaps.


### Independent Census 3 metadata audit

The 235 strict rows have 1,689 nominal target-sector memberships (mean 7.19, range 2–43), which is geometry, not a promise of product availability or independent measurements. The 20 matched random controls cover five existing strata only (four controls per stratum); no long-period controls and no middle 11+ sector controls. The corresponding 20 of the 36 priority targets support a stratified comparison; the other 16 priority targets are descriptive only. Do not pool the two cohorts into a claim of ranking benefit, and do not repick controls after acquisition. Keep product/sector multiplicity separate from independent evidence.

### Literature: STAR SHADOW

IJspeert et al. (https://arxiv.org/html/2402.06084, §§2–5 and Appendix C) use candidate frequency/harmonic support, switch among selected period multiples, then infer eclipses from timing derivatives and fit them alongside other variability. Their Kepler result is catalogue agreement, not independent truth for TESS: 80.5% matched. They show cases with underestimated errors and a missed shallow/narrow secondary. Borrow the alternate-period evidence panel, not their thresholds: show odd/even depths and coverage on common observations, leave equal-depth cases ambiguous, and compute opportunity from live samples rather than total baseline. Use a held-out visit to check the proposed secondary with a frozen phase and window. Harmonic templates are review-only until they preserve legitimate near-edge events and meet the matched warning budget.


## Verified progress beyond staging

- A: all 18 TIC/batch pairs exist after the independent fence/identity preflight. 145 local FITS filenames across 100 target-sector memberships, 1 to 13 per target; all 18 chain periods present. No FITS input rows opened. A supported-count remains NOT TESTED, not zero recovered.
- B: STScI MAST returned 1,383 observation rows in the three requested pipeline families for all 56 pilot stars. After rejecting DV and non-light-curve rows and deduplicating URIs, 1,239 exact public file references remain: 418 QLP (55 targets), 381 TESS-SPOC (56), 333 SPOC 120-s (56), and 107 SPOC 20-s (18). HEAD returned HTTP 200 for a sampled file of each type. Metadata and HTTP headers do not prove a verified download. The 56-star plan is frozen in B-direct-pilot.csv, SHA-256 0056f75679d5aed0a85278e9dce215f1521ace295230b058d85220e111c6fd5c. The bulky products query timed out; the direct observation-metadata route worked and the strict-lane inventory is resumable by eight-target batches. No light downloads or search. The downloader is still staged, with the strict lane gated on checksums and missing-product receipts for the full pilot.
- C: both isolated copy patches pass git apply --check; stock stage2_search.py SHA-256 af744deba77de24eecfd9a465b6f14a735ceae59001ba5bd60acfbb4c9423a69. No production edit. The L22 seam stress test used an independent model, 160 visits per family: false shoulder admissions stock 160, full-buffer gap split 0, split with just complete-window support 39. Real invented near-edge admissions 148, 132, 146 respectively. All 160 interior events kept and both 160-case null/sign controls stayed quiet. This is a tradeoff, not endorsement; even the pseudo-real control shape is an idealized box.
- C additional: with P=5 giving depth ratio .9/Z=2 and 2P=10 giving .6/Z=4, the existing evidence selection correctly chooses 2P, but dp_P prints 5. That field is the base clock, not the period that supplied the evidence. An additive dp_witness_P receipt fixes the ambiguity while keeping dp_P and the threshold inputs unchanged. Direct code-model fixture staged; no claim of a change to decisions.
- C additional: _light_at_phase's pooled rows can let one exact timestamp repeated in three coexposure products pass a three-point requirement. The count-level synthetic witness gives 3 rows vs 1 distinct timestamp, while three genuine times still pass. An exact-clock deduplication copy/test is staged. Timestamp jitter in duplicate products defeats exact deduplication; a final fix should use exposure identity, not treat duplicate products as independent. No data was accessed to estimate prevalence.
- Independent held-out alias simulation: 6,000 synthetic trials per sensitivity regime; all retained two-anchor training cases remained ambiguous before the third visit. In the weak regime, the two strategy policies share the same 2,497 cases: interpreting every nondetection as hard evidence discarded the planted clock 976 times, versus zero when ambiguous negative coverage was not allowed to veto. The conservative policy still solved 822 uniquely; it does not hide the other 1,675 ambiguous results. Toy light geometry, not a measured TESS performance percentage.

All three direct Python regressions and the A replay remain unrun while the PC is above its worker cap. The separate arithmetic witnesses and local patch-application checks are verified. No other process was stopped. No private study files or sealed light opened.


## Closing status: archive inventory completed, live work pending

The independent direct metadata route resumed and finished the full 235-star scope. Exact public file list: 1,568 QLP, 1,293 TESS-SPOC, 1,203 SPOC 120-second and 224 SPOC 20-second; 4,288 unique URIs, 1,239 in the 56-star pilot. Full plan SHA-256: 701fffcdb31994a5c4a46c6f2c971552acfdf5bbf901a7e31672a6910642c405. Source: [MAST archive documentation](https://outerspace.stsci.edu/spaces/TESS/pages/30278757/7.0%2B-%2BTips%2Band%2BTricks%2Bto%2BGetting%2BTESS%2BData%2BAt%2BMAST). Twelve HEAD samples give a median-by-product scaling estimate of 5.78 GB for the 235-target set, not a guarantee. This remains below the 50 GB combined cap by estimate; enforce it on each actual transfer. The E: light folder is empty and no download manifest claims successful transfer.

The third patch also passes git apply --check on an isolated stock copy (all direct Python regression executions still pending). Do not substitute arithmetic stress tests or application checks for executing frozen code. Suggested next eligible steps: run copy tests and L23 after a worker slot frees, then acquire and checksum the frozen pilot before the other 179. Official Petrova and its benchmark are unchanged. No automated restart or other job was scheduled or interrupted.

Time: at least 65 seconds explicitly bracketed as active analysis (lower bound only; the rest of active work was not timed precisely). Two observed 30-second network timeouts are separate, overlapping other work; do not subtract them twice or count them active. No replay/download machine time. Metadata receipts contain the archive job timings; elapsed time is not active time.
