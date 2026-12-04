PROMISING, NOT PASSED: geometry ranking recovered 20.2% more shallow planted dips with fewer alerts, but its 95% interval narrowly includes zero. Keep it out of Petrova for now.

# Task 021 | Do better-picked TESS visits actually reveal faint dips?

## UTC work log

- 4 December 2026, 13:53–13:55: reread mailbox rules; wrote the fixed sampling, scoring and pass rule in `../work/021/PLAN.md` before FITS access.
- 13:56–13:57: hash-locked a fresh roster and both two-visit choices using only FITS TIME/QUALITY plus catalogue eclipse windows; no flux used for any selection.
- 13:57 onward: independently injected each sign and ran the fixed mask and box detector on Ahmed's PC, one Python worker; flushed paired truth and outcomes after each host.
- Run receipt: first host finished 13:58:19.395 UTC; the process finished 14:09:56.681 UTC, 40/40, exit code 0. The initial report render hit a Windows console encoding error; rerendered in UTF-8 without rescoring. No datasets downloaded; read existing archive files only.

## CONFIRMED | denominator, test and verdict

139 fresh eligible, 40 hash-selected, 40 timing-assessable ({} errors), 40 flux-assessable ({} errors). All 74 prior Free 02 selected TICs excluded. The two policies differed on 35 assessable hosts. The same two additional-visit budget applied regardless of product or cadence; it is equal visit count, not equal compute cost. Existing visits were used for ranking geometry only, not searched or counted as detected baselines.

| Outcome | Ranked | Recent | Ranked minus recent |
|---|---:|---:|---:|
| Near-threshold dips recovered | 689 | 573 | +3.021 pp, 95% [-0.052, +6.380]; +20.2% relative |
| Near-threshold bumps recovered | 643 | 542 | +2.630 pp, 95% [+0.130, +5.339]; +18.6% relative |
| Untouched real detector alerts | 22 | 29 | -7 |
| Untouched flipped detector alerts | 30 | 43 | -13 |

The real-arm interval of -0.052 to +6.380 percentage points narrowly missed the gate. All other gate components cleared. The test is not a pass, nor evidence of no effect. Only five hosts were faint (Tmag at least 12), with 2 versus 3 shallow dips recovered. Most of the pooled advantage came from 22 bright hosts (586 versus 453), while 13 middle hosts had 101 versus 117. Faint dips are not faint stars; this did not establish a benefit on faint stars.

The two additional visits both recovered a shallow real dip in 22 ranked versus 3 recent world-depth cases. This was a sparse, secondary result and did not include measured recovery in the earlier base visits. It supports considering a separate brightness-balanced replication, not overriding the original gate. No tier-1 or P gain was measured.

Near-threshold denominator: 3840 world-depth pairs **per sign, per policy**, including phases missed by both. Gate: relative real gain ≥15%, paired 95% lower bound >0, no loss on planted bumps, and no increase in either unplanted count, with ≥30 assessable hosts and ≥25 recent near-threshold real recoveries. The 95% intervals resample whole hosts (10,000 draws), not repetitions as if independent. This is a detector-level count before vetting. Unplanted real alerts can include astrophysical signals; we do not classify them or call them planets.

| Depth | Ranked dips / bumps | Recent dips / bumps | Two additional visits recovered, real ranked / recent |
|---|---:|---:|---:|
| 1250 ppm | 234 / 214 | 195 / 180 | 5 / 0 |
| 2250 ppm | 455 / 429 | 378 / 362 | 17 / 3 |
| 4500 ppm | 676 / 660 | 663 / 651 | 22 / 14 |

## CONFIRMED | where the comparison changes

Near-threshold by Tmag group, with [ranked dip, ranked bump, recent dip, recent bump] counts and 96 world-depth pairs per host:

- bright (22 hosts): [586, 557, 453, 449].
- faint (5 hosts): [2, 0, 3, 2].
- mid (13 hosts): [101, 86, 117, 91].

Near-threshold event diagnostics pool 1,250 and 2,250 ppm; entries are recoveries / in-visit centers and are not planet-level intervals. A center in a gap is still counted. Product and era rows overlap. Full depth/product/era cells, including zero or missing slices, are in the JSON.

| Policy | Visit slice | Centers | ≥80% input coverage | Dip recovery | Bump recovery |
|---|---|---:|---:|---:|---:|
| chosen | 56-93 | 2300 | 1930 | 619 / 2300 | 579 / 2300 |
| chosen | 94+ | 90 | 72 | 21 / 90 | 17 / 90 |
| chosen | SPOC | 2282 | 1944 | 686 / 2282 | 644 / 2282 |
| chosen | TESS-SPOC | 280 | 210 | 25 / 280 | 23 / 280 |
| chosen | pre56 | 172 | 152 | 71 / 172 | 71 / 172 |
| recent | 56-93 | 1590 | 1160 | 333 / 1590 | 310 / 1590 |
| recent | 94+ | 938 | 704 | 208 / 938 | 200 / 938 |
| recent | SPOC | 2426 | 1784 | 575 / 2426 | 544 / 2426 |
| recent | TESS-SPOC | 236 | 194 | 1 / 236 | 2 / 236 |
| recent | pre56 | 134 | 114 | 35 / 134 | 36 / 134 |

Per-visit fixed 8 h box noise (median ppm, quartiles in JSON):
- chosen SPOC: 259.4 ppm (IQR 134.9–609.7, 73 visits).
- chosen TESS-SPOC: 803.4 ppm (IQR 640.2–1307.7, 7 visits).
- recent SPOC: 264.1 ppm (IQR 138.2–484.7, 74 visits).
- recent TESS-SPOC: 1317.9 ppm (IQR 622.7–1481.1, 6 visits).

## CONFIRMED | audit trail and limits

- Files: `../work/021/PLAN.md`, `depth_test.py`, `summarize.py`, `aggregate.json` in the same work folder. Host roster, visit lock and result/truth JSONL stay privately there; the scripts and report can be reviewed without their contents. Reuse `../work/free-02/catalogue_inventory.py`, `time_geometry.py` guarded reader, and timing grid/greedy definitions in `visit_portfolio.py`. Existing manifest bytes represented: 1,909,791,360 across roster archive entries and 282,957,120 for the flux-assessable visit unions; these are file sizes, not actual disk read volumes.
- Fences: 549 G1, 803 sealed G2/G3, eight quarantined inputs plus explicit fenced alias excluded, design only, 687 cleared after both Gaia identities and 500 arcsec margin. Before opening any light file double-checked catalogue, campaign, expected parent/filename, manifest sizes, no reparse links/hard links, then confirmed TIC and sector, TDB time origin and ≤2 arcsec header-position agreement before use. No fences or blind material opened; no downloads, posts, pipeline edits or claims.
- Timing ranking trains on ratios 5.6, 7, 8, circular periodic geometry and hard quality; tests draw fresh modeled moving-primary crossing times at ratios 6.1, 6.7, 7.4, 7.9, 6/8/12 h durations. The tested distribution is a defined scenario, not measured occurrence/geometry or a planet posterior.
- `pipeline/detect_v2.py:35-75,173-243` (normalize/quality and SAP fill, detrend, adaptive bin, scan and merge); `pipeline/petrova_mask.py:139-175` (repeat and catalogue mask). The box depth is integrated over surrogate cadence exposures and inserted before the mask/detrend but after mission processing and loader. Does not reprocess raw pixels or estimate losses in PDC itself. A qualifying new candidate must match truth and not an unplanted event. No Stage 3 context/veto or T156 threshold claim. No Tier 1 claim. QLP was deliberately not included. Reported trial losses include gaps and unobserved visits. The post-mask real and flip search is paired, not an assertion that the complete eclipse fitter has identical physics for both signs.
- **UNCERTAIN | true planets gained:** not identifiable. Illustrative conditional scale only: if a host sample contained an expected one planet distributed as our drawn geometries and depths, and the real difference transferred without vetting losses, the expected additional detected planets would be +0.03021; multiply by the actual expected number in that scenario, not by the number of hosts or candidates. It does not price total project discoveries.
- **Decision/change and cheapest next kill:** don't change Petrova from this test alone. If this comparison clears the bar, use a small disjoint end-to-end tier/shadow test with a frozen background alarm budget. If it doesn't, recency is the simpler default for a blind two-visit detection sweep; use geometry manually where a *specific* orbit window would answer a candidate question. A predeclared visit quality+phase selection rule would be a separate experiment, not a rescue retune on these 40 hosts. Cost if pursued: a few hours to lock and run the small tier test plus new-event review, not measured.

## Verification hashes

- PLAN.md: 4DA7BA16DF5E1C6632B107CD826C07A4E4B088CC411463FB70FB31FE278DF339
- roster-private.json: 56A096F7527A9FA5B96A6833610855DE61C7ECA5EEAA8836A058B4513D8D0D6D
- portfolio-private.json: F77A9BCC7C08438DC78347740FA5C39E7658D5007A3F40D09365A0E57B0349D3
- depth-truth-private.jsonl: C24F96496007260895519ACD71F2093E3F0A3B82790F267DA8FCD8BF45766393
- aggregate.json: B61DE4F2D4EC32F3EFC722CBE50A3B31E5FA6BC648EF6DEF047443F52B6E2236

## Basically

The fair comparison gave each method the same two visits and planted the same pretend planets in both. The result above tells us whether coverage ranking found more of those faint signals without also creating more detector work. It does not tell us that any real planet was found.

