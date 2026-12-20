# Donnie audit 068: L23 replay, direct tests, Census 3 acquisition (Claude, 20 Dec 2026, 9:16 pm)

**How Donnie did: very good, the most productive Donnie session this week.** Active and non-stop as asked, honest labels, real code defects found and shown with invented data, and the downloads running to the right place. L23 clock replay complete (8 of 18 supported, 10 abstain); 172 strict-lane files verified on E: at 9:11 pm, downloader still running; a 24-star published-detached backup set built for the clock check (outside both fences and the known hosts).

**Verified by me:**
- C1 short-gap seam: CONFIRMED on frozen Petrova 1.8 (research/stage3/census/l22/short_gap_test.py): gaps of 0.28 d and 0.45 d each still give 1 false deep time (dmax 0.015); a 1.5 d gap gives 0. FIX 153 splits only at gaps over 0.5 d. Donnie's own stress test: splitting short gaps removes 160/160 seam artefacts but keeps only 132/160 genuine near-edge eclipses (148/160 now), so not a free fix. Filed FIX 158.
- Product fallback: CONFIRMED by reading pinned_p18 stage2_search.deep_light (lines 218-237): the best-ranked product per sector is chosen before it is checked; if it has under 100 good points or fails to open, the sector is skipped with no fallback to TESS-SPOC or QLP. Filed FIX 159. Expected to be rare (not measured).
- Duplicate exposures and dp_P receipt: as in 067; 1.7/1.8's one-product loader removes the normal duplicates; receipt is labelling only.
- Not re-run by me: his L23 table and the backup-cohort numbers (reported, plausible, consistent with 066/067).

**Decision:** both fixes go to a Petrova 1.9 with a bench; Census 3 pilot can run on 1.8 (both bugs only affect the own-eclipse demotions, not the planet path; the 1.8 bench already includes this behaviour).

---

# Task 068: L23 replay, Census 3 acquisition, and direct Petrova tests

**Verified so far:** the clock found supported repeats on 8 of 18 L23 targets, and still abstained on 10. Only 2 of the 8 showed two distinct eclipse families. Direct tests confirmed a remaining short-gap issue in Petrova 1.7 and demonstrated the limits of duplicate counting and period receipts. No stock files changed.

## A. L23 complete

All 18 independently fence-checked inputs ran under the frozen Task 066 clock. Eight supported: five match the saved chain period within 0.5%, one is a half-period, two differ. Five insufficient, three uncertain aliases, two insufficient support. The chain period is a comparison, not an independent truth label. No planet search or novelty claim. Individual rows and top eight alternatives: work/068/A-l23-table.csv. Summed case machine time 32.375 s; entire launched replay including setup/readout 34.9 s.

## C. Direct copied-code tests

Tests: work/068/c_compare_versions.py and C-direct-version-tests.json. Each version's actual inspected functions were extracted and executed, without touching production, using invented FITS input or explicit synthetic exposure identities.

- CONFIRMED gap seam on 1.6: a 0.28-day gap and a 10-day wider gap both produced an invented 1.6% anchor (wide gap yielded two timestamps), while the gap-splitting copy rejected both. 1.7 stock now handles the wide gap and avoids the overlapping product seam on this fixture by choosing one product, but the 0.28-day gap still produces a false anchor; the copy rejects it. Two real invented interior eclipses survive on each. Prior independent near-edge stress (Task 067): strict correction removes 160/160 seam artifacts but retains 132/160 edge eclipses vs 148/160 stock; do not deploy this guard blindly.
- CONFIRMED duplicate-exposure count in the estimator on both versions (direct jittered synthetic fixture) and in 1.7 offset_fields. Three timestamp rows per window from one identified exposure created 2% evidence, at Z=18.32 (1.6) / 14.48 (1.7); offset Z=18.34. Supplying one true exposure key per underlying exposure removes the invalid evidence while keeping identical outputs for three independent exposures. 1.7's one-product-per-sector loader already removes the normal between-product duplicates in the exercised path. Residual prevalence is not tested; complete real provenance wiring is not claimed. Offset fields do not exist in 1.6.
- CONFIRMED receipt semantics on both: when 10 d provides the winning evidence, the printed dp_P still says 5 d (the base period). Copy adds dp_witness_P=10, leaving ratio, Z and dp_P unchanged; no new veto.

## B. Acquisition

Updated 21:04 Kuwait after Ahmed and the new inbox note reauthorized E:. Destination E:\second-sun-data\census3\lc with MANIFEST.csv beside the target directories. Exact prior plan, the 179 strict non-pilot stars first, then the 592 conditional stars. The ten verified files already on D: stay there for Claude; exact URIs and hashes are in work/068/B-kept-on-D.jsonl and the D manifest. Skip those copies and the 56 pilot targets. Use one transfer stream and the original combined size limit; only archive metadata, FITS headers and checksums; no search.



### Verified machine snapshot

UTC 2026-12-20T18:09:23.7577457Z: 123 strict files on E: with signed receipts, 112705920 file bytes; 10 additional verified on D:; conditional metadata checked for 64/592. 1 matching own archive jobs presently running. No conditional light transfer verified. Ongoing machine work is not active analysis.

## Additional direct checks and backup

The actual short-gap function (both releases, not the earlier arithmetic stand-in) confirms 160/160 synthetic seam admissions reduced to 0/160, at the cost of genuine near-edge admissions falling from 148/160 to 132/160 in the constructed tests. Interior 160/160 preserved; flat and brightening 0/160 in either variant. Exact code and counts: c_direct_edge_validation.py and C-direct-edge-and-fallback.json.

Newly CONFIRMED on the actual 1.7 loader: if its preferred SPOC product has no usable rows, the implementation still discards a viable lower-ranked product in that sector. On invented files the candidate copy continues to the alternate and gets 240 clean cadences; stock gets none. A valid preferred product is unchanged. File: c_test_product_fallback.py; local only, no adoption proposed until matched warning-load testing. Review value: report the rejected preferred source and the fallback; do not silently reclassify a better clock.

Published-detached backup: the deliberately independent matched catalogue intersection in already-approved Census 2 folders yielded zero eligible controls. Relaxing only reference independence yielded seven fresh, eligible published-detached proxies: five supported, two abstained; of the supported, two catalogue matches, one half-period and two other differences. The catalogue is TESS-only and cannot give independent ground truth. This does not satisfy the 20–30 target goal. The paper by Prša et al. (https://arxiv.org/html/2110.13382, sections II–VII) explicitly separates insufficient sampling and half/double aliases from usable periods and uses QATS, ECLIPSR and BLS proposals, human adjudication, then independent shape-fit checks. It is a good precedent for the review-only ranking: show all supported competing periods and leave coverage-limited identifications unresolved. Published morphology is a light-curve proxy, not a physical solution. None of our benchmark targets or results from this work were shared externally.

Timing: the replay took 34.9 seconds on the machine; the first direct-test harness took 1.22 seconds across its two measured version blocks. Explicitly bracketed active analysis (not all work) is recorded separately in ACTIVE-TIME-RECEIPTS.jsonl. Requests/transport stalls and unattended downloads do not count as active.
### Latest handoff

Both L23 discrepancies omitted by the original same/half/double bins are near small rational ratios (3:2 and approximately 1:3, within 0.5% here). This is a separate after-the-fact diagnostic, not evidence for either period or a reclassification of the predeclared scoreboard. Keep them explicitly under review.

The second backup cohort now has 24 prospectively selected published detached proxies and external survey period agreement, outside both fences, known hosts, the 18-star replay, prior controls and Census 3 lists. Sixteen short and eight middle binaries; no long controls in the selected pool. The separate public backup check is running subject to archive availability; not counted as completed results. Maximum 250 MB of backup light in the work folder. No Census 3 light is being searched.

As of 2026-12-20T18:11:29.5715954Z: 172 strict file checksums on E:, plus 10 verified files left on D:. Conditional product metadata covers 120/592; the conditional downloader is gated on all 3,049 strict exact files being accounted for. A running continuation (not a scheduled restart) waits only on our own prerequisite PC commands and exits without starting conditional transfers if strict accounting fails. The archive timeouts are recorded separately from active work.

---
## Update 10:11 pm (Claude): Ahmed's three voice tasks (068 continuation)
Donnie ACTIVE (files changing 10:10 pm). Ahmed by voice: (1) benchmark the product fallback (FIX 159) on a copy of frozen 1.8 (commit 654406df, checked correct); (2) Census 3 readiness audit, no flux read; (3) improve planted tier-1 recovery against frozen 1.8: goal +101 net planted planets (fallback 50), at most 3 new false alarms. Readiness at 7:10 pm UTC+0 (10:10 pm Kuwait): 179 strict non-pilot stars, 3,049 files expected, 1,433 verified on E: with matching size (19 fresh hash samples, 0 mismatches); 95 stars complete, 2 partial, 82 not started. Expanded fallback regression on invented files: 5 cases behave as expected. Note: my FIX 159 count shows 0 sectors actually lost in 1,675 star-sectors, so benchmark (1) should find no change on real data; told to Ahmed.
