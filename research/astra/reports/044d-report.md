# 044d short dips lane, 4 Dec 2026

Model/effort: runtime identity unverified; brief requests Sol medium.

**Plain verdict: NOT YET.** Normalized input seal and lane-disabled raw-light
identity passed. Paired science execution is BLOCKED by a reference-denominator
conflict, not a KILL verdict for the short lane.

**Branch:** astra/044d-t192-science. No branch switch, Git writes or commits.

## Findings, node 1.3

1. **CONFIRMED, input seal.** The 044d rule compares tracked merge inputs after
   replacing CRLF with LF. PREREG.md still matches the merged Git blob exactly:
   `c41e7606650ea846ee3ff14960d5ccf20d8963e7` at merge
   `4a33391f97389037e64006eac7ebf8dada080aff`, reachable from local main.
   All 59 original raw source locks and six raw artifact locks also match,
   as do inventory availability, canonical paths, sizes and file membership.
   Exactly 25 tracked inputs differ only by line endings. Three deliberate
   non-line-ending faults were rejected. No execution input was normalized on
   disk. Evidence: 044d_verify_package.py and normalized-seal.json. Package SHA256:
   `03072366918d29fa162508e7d111d98ab53a18f4a4e69a3c030ae2a063a4adbb`.

2. **CONFIRMED, bounded runtime qualification.** A new subclass adds a separate
   effective-width queue to the path-adapted frozen Prod, with stock priority,
   threshold 7 and template deduplication. It leaves the frozen source files
   untouched. A 71-input adapter receipt was sealed before opening raw light.
   Synthetic checks cover disabled delegation, 30-minute duplicates, trapezoid
   integration and six bad FITS header cases. Four code mutations were rejected.
   Static extraction confirms the frozen C8 call forwards the event's width.
   Actual enabled-short C8 and complete enabled-short final-tier behavior remain
   NOT TESTED. This is not a qualified short-lane science engine yet.

3. **CONFIRMED, lane-disabled raw identity.** The existing catalogue fence
   checker plus scene quarantine reconstructs exactly the locked 696 clean hosts.
   Before each selected FITS enters preparation, the wrapper checks canonical
   path, size, TIC/sector headers, sky position against the catalogue, and
   TDB/BTJD clock headers. The read/write audit hook confines outputs to 044d;
   the frozen dump-reference adapter temporarily permits its machine inputs.
   The 36 locked sample rows collapse to 27 distinct host-visits: G2 9 and G3 18.
   Both arms are generated in each frozen group. Complete JSON records match
   for 41 groups, G2 15 and G3 26, including SAP/PDC passes where applicable.
   Frozen final SAP union, common-moment, orbit-lock, phase-veto and tier logic
   also matches in complete event records: G2 34 and G3 47. These 81 sample
   records are NOT population alarms or detections. Evidence: identity-*.json,
   final-identity-*.json, their private logs, 044d_qualify.py and
   044d_final_identity.py. Producer verification, not independent review.

4. **CONFIRMED, reference coverage conflict.** The sealed planets-trials.json
   retains 1,237 trials, including 1,011 fresh and 226 pilot. The completed
   042d clean frozen reference has scores for 1,086 of those exact trials,
   including 881 fresh and 205 pilot. All scored trial keys, hosts and period
   bins match the sealed draw. The other 151 have no row in that reference,
   130 fresh and 21 pilot. This was re-derived in 044d_reference_audit.py without
   importing the pipeline or scorer, or reopening mixed-population journals.
   Saved reference rows contain 521 native-arm successes. Their equal-bin
   conditional rate independently reproduces 48.2012405716%.

   PREREG.md says to retain the 1,237-trial denominator and that availability
   does not filter it, while also requiring unchanged official P. The archived
   023_score.py selects only records with nonempty observed crossings; 023_summary.py
   constructs its denominator from the scored rows. The 042d gate therefore
   cannot establish the explicit 1,237-row denominator requested here.
   The exact cause for each absent trial is NOT TESTED in this job.

   As a diagnostic only, assigning all 151 absent rows a failure would give
   42.0965003542%, a 6.1047402174 percentage-point or 12.6651101610% relative
   decrease. That assignment is NOT authorized and was NOT filed as new P.
   Dropping the rows silently would also change the sealed population.
   Historical P and its verdict remain unchanged. No score-based denominator
   choice, replacement trial, protocol edit or reseal was made.

| Reference binary period, d | Locked trials | Scored trials | Native successes | Absent rows |
|---|---:|---:|---:|---:|
| 5 to <10 | 241 | 234 | 95 | 7 |
| 10 to <14 | 246 | 225 | 102 | 21 |
| 14 to <20 | 250 | 221 | 90 | 29 |
| 20 to <27.4 | 250 | 187 | 96 | 63 |
| >=27.4 | 250 | 219 | 138 | 31 |

These are historical reference counts, not T192 gains or recovery fractions.
The reference draw has no under-5-day bin.

## What I did NOT check

No paired short-plant science trial was executed, and no enabled-short real-light
result was examined. The 582 fresh hosts and 114 pilot hosts remain the planned
science population, not completed science trials. No new P, paired change,
gains/losses, 10,000-host bootstrap intervals, width/depth/brightness/product/era/
period/cadence/adjacency/history science splits, workload, untouched population
alarms or chronic phase-clustering verdict was computed. These are NOT TESTED,
not zeros. Original T156 and planet trials were not rerun; 042d saved reference
rows were independently recounted only. Enabled-short qualification, the paired
science driver, placement/support accounting and final analysis remain unfinished.
Native-exposure integration was checked on synthetic arrays only. FITS content
hashing and full-population header/scene/clock validation were not performed.
No original pilot score journals, fenced photometry, outside service, downloads,
usage panel or independent reviewer was accessed.

## STOP SIGNS hit

The baseline denominator conflicts with the sealed execution requirements.
The [auditor skill](../../../.agents/skills/second-sun-auditor/SKILL.md), section 7,
requires stopping when "a decision number changes by more than about 10% under
your re-derivation, in either direction". The diagnostic denominator sensitivity
is 12.67%. PREREG also explicitly assigns missing baseline reproduction NOT YET.
Claude must reconcile the official observed-trial P denominator with the locked
attempted-trial population and explicitly account for the 151 absent rows.
Any protocol change needs the reviewed seal process. Codex has not chosen a
scientific interpretation or weakened a gate.

Two pre-light preparation corrections were made: NumPy here provides trapz rather
than trapezoid; the locked manifests use rows and author keys. Initial local
adapter receipts were preserved privately before resealing these corrections.
The sealed adapter and qualifier were not changed after raw-light identity began.
The first G2 PowerShell wrapper returned exit 1 after treating native warnings as
NativeCommandError records, despite its completed JSON and final success line.
G3 uses a subprocess log wrapper and returned exit 0. Both completed JSON records
and finalizers were checked; no healthy long-job logs were polled. A trailing CR
on the new usage row was corrected after git diff --check flagged it.
The pre-existing .codex_run.lock was preserved. Read-only Git warned that its
global ignore file was inaccessible; it was not opened directly.

## QUEUE PROPOSALS

FIX, node 1.3: reconcile the 1,237 retained reference trials with the 1,086-row
observed reference before qualifying T192. Evidence: 044d_reference_audit.py and
reference-audit.json. This is a protocol/reference harness issue, not evidence
against the short-lane configuration. Claude files the entry.

## IDEAS

None beyond the authorized task.

## Disagreements with Claude

The normalized seal method works. The remaining scientific execution gate does
not follow from the 042d saved-score pass: it covers 1,086 planet rows while the
new protocol explicitly retains 1,237. The script and table above are the case
for review. No historical verdict is disputed or reinterpreted here.

## Questions for Ahmed

None. Claude can first reconcile the denominator through the existing review
process. No runnable science resume command is claimed: its paired driver and
enabled-short qualification remain unfinished. Read-only reproduction of the
blocking count is:

```powershell
& D:\second-sun\.venv\Scripts\python.exe -I -B research/astra/scripts/044d_reference_audit.py
```

## Usage

Predicted 30 five-hour / 5 weekly points, cap 6 weekly. Actual NOT VERIFIED:
the usage panel is unavailable. Work stopped at a mandatory scientific gate,
not a claimed measured cap. Lesson: a successful observed-row replay does not
prove identity of an attempted-trial denominator.

## Normalized input SHA256s

Delivery checks: eight new Python files parsed; nine new public files were
scanned against the actual catalogue identifiers, with zero matches. All 71
pre-light adapter/source/artifact locks still match. git diff --check exited 0
after the usage-row correction; it covers tracked changes only. These are
producer static checks, not independent review or additional runtime science.

These are SHA256 after CRLF-to-LF conversion in memory, for every source input.
Tracked merged inputs have identical normalized hashes. Untracked machine inputs
also passed their stricter original byte locks. Hash equality proves byte/text
identity, not semantic correctness or scientific validity.

| Input | Normalized SHA256 |
|---|---|
| `data/astra/003/design.json` | `2952bbd022a3697e242700fad1283ee3785ca4b60e53dd822e973d2b47549eff` |
| `data/astra/006/planet-design.json` | `b287143607370c18df520b84c9e0d2ffb8a5a926a8c05282b983baa27b75674f` |
| `data/astra/042b/source-manifest.json` | `ed2dcbaebee36dd023d6592a1dd2d82ea2d3efdd4e32f6acfddeb204ef45b4b4` |
| `data/astra/044/pilot-roster-provenance.json` | `d8d9fc6f6164d3fc0c777c3199fa1fa0f99985fa43b37f4258059ea5d86a7345` |
| `data/astra/044/pilot-roster.csv` | `4d20c53d0cee7544a41b24ecc39702a293633c75eae0d5282eaf31c2cb0861a6` |
| `data/astra/044/preparation-final.json` | `6417a97a36049136510f46dd8e9843d9a46e87eb83930ad60e956d9bd3c5a1c8` |
| `data/g2/audit/audit_all.csv` | `7cfc03c25556a0f68ed55e04f11a038948167abc1961e04ef0faf3fce86649a8` |
| `data/g2/audit/best_per_star_sector.csv` | `eb30005095f1d2d461bcdad71a1a204272a356a5465089a9c8d504fe4326100d` |
| `data/g2/audit/spoc_windows.pkl` | `24f471dd6d422e5501a760e14d2a0f1f97df368720478d8dc46f7d5139a10680` |
| `data/g2/manifest.csv` | `eb9a3ceebe265a410f35f3a02bb2f5122046c46babc461d649b7af44c8a05afc` |
| `data/g3/audit/audit_all.csv` | `0cc9585bd838cdb30a505d5f0d8cf6282ed0f7000afb67a8178a52fb14433a83` |
| `data/g3/audit/best_per_star_sector.csv` | `38f9164f6bf413cfea922faa94491edffb29f57aae76e9de838971139f173d48` |
| `data/g3/audit/spoc_windows.pkl` | `44ee934dbe61927a63b540342ba1f4fb2162a59817937f620579c9429211f57f` |
| `data/g3/catalog_ttc/table3_new_ebs.txt` | `e197c05c167225bf9d5ca1bb3a5b9e672d76b9b938168b7a44c7382768fd0fb6` |
| `data/g3/manifest.csv` | `d3b572048389a60fb81354812969672a1aea5f2d4ee3a207b3449326eff46a1a` |
| `data/xmatch/ebs.csv` | `933e635c0370ee436fafbca250869e13067ddad22b13aecfd1d9e44f1e5d4087` |
| `pipeline/audit_all.py` | `38792be0e288590e291d722d609f46be2bf1c81f9428af88b17f7f531a439738` |
| `pipeline/audit_paths.py` | `36ef6c98abf2482ba20c6ce5372d437d84535ddc41bb07ade404639a8b7e6128` |
| `pipeline/common_time.py` | `edd7c2b11a1b2d0612ee4d3402b4da43601f04d1a64b1c2f65f58807e44c2f91` |
| `pipeline/dataset.py` | `bcac56c214dac2d5d311562757cfadc2a2a0431063572c00c06a827f5801ec7a` |
| `pipeline/detect_v2.py` | `5b7477436728d7be9a4e14b8d22e54218e1cae7366397be84e3681e4dcd73245` |
| `pipeline/petrova_mask.py` | `04696823d64c895d78c5ac0e3a6153983f357ab19f730bca31030e7942d7f880` |
| `pipeline/sap_twin.py` | `b9619e07dc8d442664baf7e27e92d167f1c095a36b152886095bc05db24179dc` |
| `pipeline/stage2_search.py` | `1fae9df3a632c13b0cb055b83b4da606dd78553cce4ea9ba7a25979342e9645f` |
| `pipeline/stage3.py` | `e58a415d6374510412d45cee2236709005b698a9627841c26be2d257ba24be8e` |
| `pipeline/stage3_core.py` | `8cf59016382dc40c92160fe77465af4f260f9f50520932100dc31db99b7eb659` |
| `pipeline/stage3_report.py` | `a22e8e3c5fb9c1c5088369e9f3deb261e85c3e12ee0a8cbc24cf03c997bd51e9` |
| `pipeline/vopts.py` | `9ec8e5b707a0201ec96dc225756025729e4bc6005eb48bd09f024b5f3a85837d` |
| `research/astra/petrova-next/candidates/baseline/audit_all.py` | `6d3910dff11cc9aa34f60845b8e92a62f43e67945d5482dd37b04a38dd2d931b` |
| `research/astra/petrova-next/candidates/baseline/audit_paths.py` | `af2569c17760100918fac1a164740518a49d1439da935a066b5c981bbdbb18d3` |
| `research/astra/petrova-next/candidates/baseline/common_time.py` | `edd7c2b11a1b2d0612ee4d3402b4da43601f04d1a64b1c2f65f58807e44c2f91` |
| `research/astra/petrova-next/candidates/baseline/dataset.py` | `953b1f5be6c138adecfdbbd4f989f4aadd0cc260e227c8e50236ce69c4f75123` |
| `research/astra/petrova-next/candidates/baseline/detect_v2.py` | `5b7477436728d7be9a4e14b8d22e54218e1cae7366397be84e3681e4dcd73245` |
| `research/astra/petrova-next/candidates/baseline/petrova_mask.py` | `c22861511b674e65496da12cdc986fb9239e9f5735f40f1182c021be4b266c9c` |
| `research/astra/petrova-next/candidates/baseline/sap_twin.py` | `b9619e07dc8d442664baf7e27e92d167f1c095a36b152886095bc05db24179dc` |
| `research/astra/petrova-next/candidates/baseline/stage2_search.py` | `325e98f79175000cf77d7d9edafc20d08dc83c913b979df21a8899ee1fcb5719` |
| `research/astra/petrova-next/candidates/baseline/stage3.py` | `3c1f779a01a159304c3a10290fefc5c9f45619e54e2c8bb847b462e1e5d6bfef` |
| `research/astra/petrova-next/candidates/baseline/stage3_core.py` | `ef89f24cf596f4cdb5e945379e5df0535eab9b511c2b7269d281647fc9522916` |
| `research/astra/petrova-next/candidates/baseline/stage3_report.py` | `a22e8e3c5fb9c1c5088369e9f3deb261e85c3e12ee0a8cbc24cf03c997bd51e9` |
| `research/astra/petrova-next/candidates/baseline/vopts.py` | `9ec8e5b707a0201ec96dc225756025729e4bc6005eb48bd09f024b5f3a85837d` |
| `research/astra/scripts/003_design.py` | `0038d38653709dbf9c5cc77120f1d345cea983285b2415b24d64b773b96ec8a3` |
| `research/astra/scripts/023_inputs.py` | `e2c3895c1fb341260407560d3151e4b7842a05f7db162784064aa2238af2dc64` |
| `research/astra/scripts/023_outputs.py` | `b9828c0b2371595f54d2c1d0977970da4cbf75c0bede937f0a9d8601819a8067` |
| `research/astra/scripts/023_score.py` | `6099a51d93a98d0a3614df5354c22482ece9f7d77917544badbe543d1994da92` |
| `research/astra/scripts/023_scoring_rules.py` | `3be9fd5bdf63c67059ee25fda26e13146e8a2d7322899e9d201cc82353da3a9d` |
| `research/astra/scripts/033_harness.py` | `8ed523e1d572b20d02873c0fa9f32ca28df485724fe0ea9c87b248b91054858e` |
| `research/astra/scripts/033_inputs.py` | `e7ae73129f15fa2a52173f72fd58a33fd91b1b5df16489ee41edd36b71f135c2` |
| `research/astra/scripts/042d_bench.py` | `0514d3a97a1e0d71757698a27d40f39efd04104c74cd4398695982a611348e1b` |
| `research/astra/scripts/044b_package.py` | `49c8ae45dcaa400ea3fb1aeea4ecfff0c1ab6aefdcb24327a21955f95bdbedbd` |
| `research/astra/scripts/044b_verify_package.py` | `7c82879c54f575cae3bccfcaff5d5a50705fc2b2a46a290f2743758cf7a74c74` |
| `research/astra/t192/check_contract.py` | `06f38d33831262e3571980d06cf08bd8e01a206d2bb78eacacb4582683f2aabe` |
| `research/astra/t192/lane_contract.py` | `825f26176bb45227fd1fdc05e076e778e9ebf2096abbc66fa2665ebe80c4cc79` |
| `research/astra/tools/fence_catalog/r1_crossmatch_2026-12-03.csv` | `c6ddd93a8731f39429c39e2d080d77e15ec510181caefbf0b478e08d8ff1ef1d` |
| `research/astra/tools/fence_catalog/scene_quarantine_2026-12-03.csv` | `ab63120cb1b3d460b6d5de5c64a1ec6c0ecf3c08a6d1bef325ef67c370d5687a` |
| `research/stage3/rs028/known_events.csv` | `8dbd49ba0e356b48d9f74a3fac999e9dc6fed835cd6bbf58cbbddfd7ca6e11b9` |
| `targets/g2_chain_targets.csv` | `237a5c9728f223a7606a07641e249ddd7ee8245ffadb8e3cac79bd766952135a` |
| `targets/g3_chain_targets.csv` | `7fbbb7dbf14783afe1f6f0bb0d63fe38fcd51671f09663b1ff9ca47750d5a087` |
| `targets/host_radii_g2_g3.csv` | `5e45189d67a6b1521b39a7fa65edf863bbb026dd7793693fe876bd5db28db3c0` |
| `targets/r1_targets.csv` | `01d6d71a5b709cb68360acc409cfb5c04259fee3e680070b1662934941a0e0de` |

Private artifacts, also checked against their original raw locks:

| Input | Normalized SHA256 |
|---|---|
| `T156-trials.json` | `1291781e507b9aca87831ce8779746d57de89503fbbba92bc135ad49c9906b06` |
| `hosts.json` | `1f03d4519dd71405029743491e790548e16095b51cfebafae18861ec721849e7` |
| `identity-sample.json` | `9b6a919b2d1a1e37326d6366d3ebdf6255742f7460985b61e2a9ac613305f7db` |
| `planets-trials.json` | `4e3daa68f4cb59eb3126ff3bc8b010ec411238c87686d892f70fddf560d48dea` |
| `short-trial-plan.json` | `ea25e5b115269b016780b7d3d966d9cccaea9c731d84bff80e6bea64958570cd` |
| `visits.json` | `a7a3d3e0df2cbdf1eadb0268a65b58ea12787e7316dae23f3200a9f2d4e3de31` |

New delivery source SHA256s:

| Source | SHA256 |
|---|---|
| `research/astra/scripts/044d_adapter_checks.py` | `84e96664a6df316c1f484dd54744f7f96a45871d2a517da249d6641bd9fa7de0` |
| `research/astra/scripts/044d_final_identity.py` | `731e6e43d85efb6517ca4f3c1ed12f6d17bc321b387d56b10956068aafef6848` |
| `research/astra/scripts/044d_identity_job.py` | `57e2c5ef37df8a625848109fe94bded7507e35fcf95c936e363f48e3ffa04a40` |
| `research/astra/scripts/044d_qualify.py` | `c06a91cf648f5d892e627d9f2158e543613f7310cb414fdd2a24a983120e104f` |
| `research/astra/scripts/044d_reference_audit.py` | `26620457bd88fc45decab7644c49d2f1bd006d8d0c5b533afd514ce57009fc2f` |
| `research/astra/scripts/044d_report.py` | `2e4b2a1e00a445c254c0f2782241da729d010c32d5d37d83426e427e24b6fe3b` |
| `research/astra/scripts/044d_verify_package.py` | `fd67e63f69c663f9be3380698529aedc6e130a1320fb3e25327f7840819aeb25` |
| `research/astra/t192/runtime_adapter.py` | `782269747c3acbfe2708641d218e06ea792ab5c235cd302d004f61af12cf26a4` |

Next: Claude reconciles the reference denominator so a later runner can follow
one unambiguous rule; small unmeasured review usage, requires Claude.

BLOCKED, the reference covers 1,086 of 1,237 locked planet trials; choosing a denominator would require scientific review.
