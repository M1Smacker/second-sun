# 055b independent final recount, node 3.2

Codex, runtime model and effort not exposed; neither brief specifies a model. Written 10 Dec 2026, 03:51 Kuwait, following Get-Date.

**Plain verdict: done. G1 has 16 unvetted real-arm tier-1 entries at SNR 7 or more, versus 9 upside-down entries.** This is a lead-hunt count, not a statistical verdict or a planet claim. The private lead sheet is ready for Claude.

**Branch:** `astra/055b-g1-recount`, unchanged. No commits, branch switches or Git writes. The pre-existing `.codex_run.lock` was preserved. Chat's output location `data/astra/055b/` overrides both briefs' older `055/` location.

## Findings

1. **CONFIRMED: finished G1 recounted independently from saved events.** The exact standalone `SEARCH DONE` log line was required before opening its run folder. `STAGE3 SEARCH DONE` was rejected as an intermediate signal. No light curve, search, injection, pipeline import or frozen-code edit was used.

| Quantity | G1 | G2 | G3 |
|---|---:|---:|---:|
| Best-product OK star-sectors | 5,056 | 2,695 | 1,200 |
| Star-sectors with recovered light | 3,451 | 2,381 | 1,152 |
| Stars with best-product OK exposure | 549 | 457 | 313 |
| Search group files | 5,082 | 3,049 | 1,604 |
| SAP group files | 1,420 | 1,672 | 76 |
| Primary events, real / flipped | 4,694 / 1,691 | 1,459 / 959 | 317 / 370 |
| Cross-sector veto, real / flipped | 1,700 / 75 | 57 / 18 | 0 / 2 |
| Recovered events, real / flipped | 3,787 / 1,114 | 676 / 389 | 125 / 129 |

G1 metadata statuses: OK 10,566; no safe windows 21; too little data after masking 34. These are product-file rows, not distinct star-sectors.

Final primary tiers across both light categories, real / upside-down:

| Tier | G1 | G2 | G3 |
|---|---:|---:|---:|
| 1A | 5 / 3 | 32 / 22 | 1 / 0 |
| 1L | 1 / 2 | 3 / 0 | 0 / 0 |
| 1B | 10 / 4 | 18 / 1 | 22 / 15 |
| 2 | 4,673 / 1,681 | 1,387 / 934 | 294 / 354 |
| 3 | 5 / 1 | 19 / 2 | 0 / 1 |

G1 tier-1 SNR splits, including the SAP union:

| Minimum SNR | Recovered real / flipped | Both masks keep, real / flipped |
|---|---:|---:|
| 7 | 4 / 3 | 12 / 6 |
| 8 | 3 / 3 | 9 / 5 |
| 10 | 2 / 2 | 4 / 2 |
| 12 | 2 / 1 | 0 / 0 |

Evidence: each list's `data/astra/055b/<list>/summary.json`, `counts.csv` and `exposures.csv`. Each counts file has 1,760 explicit rows, including zero cells, covering arm, tier, SNR bar, light category, catalogue period bin and Tmag bin. Exposure files split distinct star-sectors and stars by the same catalogue bins. Period bins use the target table's categorical `pbin` labels, not numeric conversion of those strings. Tmag bins are [0,11), [11,12), [12,14), with an explicit outside/missing row. Period labels are 5-10, 10-14, 14-20, 20-27, 27+, matching the supplied table.

2. **CONFIRMED: G2 and G3 reference counts match.** There are 23 comparison blocks per list: exposures; actual and planned group counts; every status; primary, veto and recovered totals; recovered tier-1 totals; both light categories' PDCSAP tier-1 counts at all four bars; all five period cells at every bar; missing-period counts; S3 period rows; SAP-only recovered tier-1 counts; and S2 numerator/denominator. Vector comparisons check every cell, not just pooled sums. Evidence: `g2/verification.json`, `g3/verification.json` and `run.log` under `data/astra/055b/`.

The reference text files do not contain every individual tier or Tmag count requested here. Those additional outputs have conservation checks, not a claimed reference match. Reference/design counts and statistical chances were not re-derived. Filed G2/G3 verdicts stand.

3. **CONFIRMED: a missing group changes a final tier count.** Dropping one search group from a private temporary G2 copy changes real tier 1A from 32 to 31; the other four tier totals remain unchanged. Original inputs are untouched. Evidence: `data/astra/055b/mutation.json` and retained `mutation-copy-*` folders. A first attempt selected a different group of the same star-sector and changed no final tier; that test correctly failed. The final mutation identifies the group containing the selected PDCSAP-only primary event.

4. **CONFIRMED: S2 recomputed with a star bootstrap.** Every resample draws whole stars, keeping a star's event count and exposure together. This preserves the fact that multiple sectors of one star are correlated. Fixed seed 20261114, 10,000 resamples, sorted star order, 100-resample chunks:

| List | Flipped tier-1 / recovered exposure | Per 1,000 | Bootstrap 95% interval | Exposure stars / event stars |
|---|---:|---:|---:|---:|
| G1 | 3 / 3,451 | 0.87 | 0.00 to 2.34 | 543 / 2 |
| G2 | 13 / 2,381 | 5.46 | 2.41 to 9.09 | 446 / 11 |
| G3 | 6 / 1,152 | 5.21 | 0.88 to 10.56 | 311 / 5 |

The on-disk G2/G3 reference files predate the bootstrap correction and contain event-based intervals. Their numerators, exposures and displayed rates match; the new bootstrap intervals are additional results. Coverage of these bootstrap intervals is NOT TESTED, especially with only two event-bearing G1 stars.

5. **CONFIRMED: private lead sheet saved and checked.** `data/astra/055b/g1/leads_private.csv` contains 16 real primary tier-1 rows at SNR >= 7, with the requested event fields and count of upside-down tier-1 events at equal or higher SNR in the same catalogue period bin. Saved row count, SNR floor and duplicate event keys pass checks. No event identifiers, times, depths or individual lead details are in this report. No lead was vetted.

## Implementation and checks actually run

`research/astra/scripts/055b_recount.py` independently implements best-product selection, PDC/SAP union, common-moment flags, final tiers, c6 orbit lock and p1 cross-sector veto. It imports no project module. The old SAP burst flag is superseded by the recomputed common flag in every final primary tier. The catalogue width file is pinned as a readout dependency; widths do not enter the c6 period list, which comes directly from the chain target table. p1 uses saved event ephemerides, not a newly loaded catalogue.

Commands, sequentially with the approved interpreter:

```powershell
& D:\second-sun\.venv\Scripts\python.exe -B research/astra/scripts/055b_recount.py --verify --wait-g1 *> data/astra/055b/run.log
& D:\second-sun\.venv\Scripts\python.exe -B research/astra/scripts/055b_checks.py
& D:\second-sun\.venv\Scripts\python.exe -B research/astra/scripts/055b_validate_outputs.py
```

The final recount command exited 0 after waiting in one light process, with automatic log checks every 600 seconds. It did not reach the two-hour deadline. Free RAM was checked against 3 GiB throughout group scans and bootstrap chunks. No worker pool or numba was loaded.

Runtime checks: 46 reference comparison blocks; one final-tier group-removal mutation; 10 synthetic boundary checks; all saved count-table dimension sums, tier sums and monotonic SNR counts; exposure conservation; current input SHA256 pins; and private lead-sheet structural checks. The exact completion-line refusal is exercised on a synthetic log fixture. These are producer verification of this counter, not independent review of its implementation.

Development corrections: catalogue `pbin` is categorical, so an initial numeric conversion made every period cell missing. The reference comparison failed, and the implementation was corrected before the final run. The initial completion predicate was tightened from substring matching to exact-line matching before any G1 group access. Missing second-product scores are numerically treated as NaN, as at readout, rather than misclassified from JSON null.

## Input SHA256 pins

Best-product tables:

- G1, `research/audit-2026-10-23/best_per_star_sector.csv`: `a83feb45c33b4f0a38ad1bed6c0d71993b9f268dfccd453d39bb59445c6fd2df`
- G2, `data/g2/audit/best_per_star_sector.csv`: `e4d5b44105f2fe8a0cd7bbe72a701f5d61e3ef214110f44db0f434364dd8769d`
- G3, `data/g3/audit/best_per_star_sector.csv`: `b33c98c53db57b75c1eadb76d90544983974f237fbcc38b6eebcb5b644df9d0d`

Targets and catalogue dependency:

- `targets/g1_targets.csv`: `11b3d02461a25e9f7ce40df90bc3e8f33adb222252464664d428a35238a48b74`
- `targets/g2_chain_targets.csv`: `019df833097b2c2db261fd4ba70792235080299d180bec209616f3bf1245acd2`
- `targets/g3_chain_targets.csv`: `b3d78147cae204a67b1ccd3f239604dd2e509fd5ef205a29657aa50b0b84256d`
- `targets/r1_targets.csv`: `774f3cc505a8988e0d82dbb96f1f3a8fed2265a4d5f1fbfd2fb2b313d25acda1`
- `data/xmatch/ebs.csv`, G1/G2 readout width dependency: `933e635c0370ee436fafbca250869e13067ddad22b13aecfd1d9e44f1e5d4087`

Hash equality establishes byte identity, not catalogue correctness. Group-content digests are in the private summary files.

## What I did NOT check

No light curves, new searches, injections, pipeline imports, frozen edits, K data or seed, credentials, downloads, outside services, publication or Git writes. No interpretation of possible planets, no scene/pixel vetting, no new scientific verdict. No reference Tmag/full-tier tables exist in the named readouts to compare those new splits against. No independent second reviewer examined this counter. G1 was not compared with a separate producer readout.

## STOP SIGNS hit

None requiring unfinished authorized work. G1 stayed closed until the exact final signal. Tier-1 entries remain unvetted and private; no possible-planet conclusion was drawn. No folder or path slip occurred.

## QUEUE PROPOSALS

None new. The two missing-input/completion issues in 055 were resolved by this brief and its exact completion condition.

## IDEAS

None.

## Disagreements with Claude

None remaining from 055. The final-view reconstruction reproduces the available G2/G3 counts.

## Questions for Ahmed

None.

## Usage

Predicted 15 five-hour / 2 weekly points, bounded 35 further calls after initial inspection. Actual NOT VERIFIED: no usage panel is available in this runner. Lesson: test exact completion messages and real table schemas before opening a newly finished hunt. One long blocking tool wait avoided model-driven monitoring while G1 finished.

Next: Claude reviews the delivered recount and private lead sheet before using the entries for vetting; this needs Claude, at a small review cost, with actual usage unmeasured.
