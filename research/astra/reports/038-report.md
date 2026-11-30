FAULT FOUND

# 038: review of the 033b dump-reference fix

Codex, runtime model and effort not independently exposed; brief requests gpt-6-astra medium. 30 Nov 2026, 07:27 Kuwait, from Get-Date.

**Plain verdict:** One confirmed defensive access fault needs Claude's review. The reference-choice correction is sound for ordinary manifest rows. No current D2 result error is demonstrated.

**Branch:** `astra/038-review-033b`. No git writes, commits, branch changes, pipeline edits or bench changes. Node 1 throughout. User-requested report name takes precedence over the brief's older name.

## Findings

### 1. A crafted manifest filename can cross the campaign fence

**CONFIRMED. Medium severity, potentially high if present in actual inputs.** `033_inputs.py:38` joins the campaign and host with `r.file`, but an absolute filename replaces the preceding path components. The check at lines 40 to 42 only verifies that the resolved result equals its relative location under DATA. It does not require a basename, the selected campaign, the named host, or an allowed reference population.

The synthetic test supplied an absolute filename pointing to a made-up G1 file inside the test's own simulated DATA tree. It used uppercase directory spelling to avoid the filename parser mistaking the project's lowercase `-sun` for the sector delimiter. Windows path comparison is case-insensitive. The reference was accepted, the extracted frozen dump loader read the synthetic file, and permission was revoked afterwards. No real G1 file was opened.

Evidence: `038_review_checks.py`, result `absolute_manifest_filename_cross_campaign` in `data/astra/038/checks.json`. Ordinary parent traversal, an absolute path outside simulated DATA, and a modeled preexisting symlink were rejected. The symlink test substitutes path resolution; it does not create an OS link. Hard links and a link changed between validation and use were not tested. Resolving again at call time does not revalidate the original expected location.

**Meaning for D2:** conditional access and reference-integrity risk, not proof of a bad current reference. I did not inspect actual manifests or independently reproduce Claude's statement that no selected reference is G1. Claude should check the current selected manifest rows before treating this review as clearance. A proposed future guard should require a plain filename and verify the exact campaign/host path. Do not change the running bench from this report alone.

### 2. The causal mechanism and intended correction agree with the code

**CONFIRMED code mechanism; LIKELY explanation of the historical crash from independently inspected evidence.** Frozen `pipeline/stage2_search.py:110` deduplicates filenames, selects SPOC, and uses the first row per sector, taking its `r.path`. Its `dumps_for`, line 127, reads unmasked time and QUALITY, retains finite times with bit 32, and caches only that array. Old `033_generate.py:43` at `1febfb09^` added the design-star restriction before selecting the first row. Fixed `033_inputs.py:38` removes that restriction. Both generators install the correction after `_init3`, which clears the dump cache through `_init`.

`pipeline/detect_v2.py:280` compares those dump times with an event using strict flag boundaries. An extracted-function synthetic test moved a dump across a boundary: only the flag changed, not the event's other fields. Thus a different reference can change the dump flag without changing the detection itself. `stage3_core.py:70` converts it into `gap_dump`, which affects tiers and later selection.

All three specifically authorized failed-worker logs contain the identity assertion, the authorized supervisor error records worker failure, and the authorized failed-attempt progress file says failed. No raw log text or event details were emitted. These logs establish the failure, not its exclusive cause.

**What would disprove the explanation:** showing identical dump arrays in the original and replay paths for a mismatching event, a difference before dump flagging, or continued disagreement after restoring the same reference with empty caches and clean output folders. The brief reports that the three failures and subsequently the whole threshold-7 stage matched after the change. That is Claude's verification, not my independent rerun. I did not open the restarted run's outputs.

**Remaining equivalence condition:** the fix reconstructs DATA/campaign/host/filename whereas frozen `_init` uses manifest `r.path`. They identify the same bytes only if those fields agree after the intended worktree relocation. Neither Claude's reference test nor mine verifies that condition on the real manifests. Matching host and basename alone is insufficient.

### 3. Permission cleanup works, but it is a whole-file, process-wide grant

**CONFIRMED. Low immediate severity for the inspected sequential workers; limitation for reuse.** `033_inputs.py:46` to 56 uses `finally` correctly. Normal completion and an exception revoke a newly added permission; an existing design-file permission is preserved. Cache hits do not reread the file. Missing sectors return an empty array. Both deliberate mutations were caught: selecting design references only, and leaving the permission behind.

The grant is to `guard.reads`, not to specific columns or a particular caller. A second synthetic thread could pass the same access check during the grant. The underlying `lk.read` constructs a light-curve object, but the inspected `dumps_for` consumes only time and QUALITY and retains only dump times. There is no observed use of reference flux in this call path. It would be inaccurate to call this a column-level security boundary.

Static caller search across the 033 scripts and tracked ancestor pipeline copies found the operational dump call in `stage2_search.py:189`. Ordinary science loading goes through `S2.load`, SAP/PDC loaders and preparation; those receive explicitly permitted design paths, not `spoc_by_sector` references. Own-SPOC window lookup stays in the target's directory. Neighbor windows come from the shared window database.

`033_run.py:44` starts separate Python processes; its thread pool launches those processes rather than sharing their S2 state. The generators themselves iterate sequentially. No concurrent Python science-loader route was found in a worker. Native-library internals and retained third-party file handles were not audited. Overlapping same-sector calls would not have reference-counted permission lifetime, so future threaded reuse would need separate review.

The wrapper also leaves a prepopulated `S['dumps']` unchanged, reproduced synthetically. **No present stale-cache bug found:** both current callers invoke `_init3` first, and `_init` resets the cache. Reinstalling this helper after loading old references would require cache invalidation.

### 4. Other replay differences checked, with limits

**CONFIRMED static observations; runtime equivalence NOT TESTED here.** Reviewed both complete generators from `astra/033-d2-cap-budget`, the entire `1febfb09` diff, setup lineage, supervisor, relevant frozen functions, and all 12 tracked `harness/sprint027` ancestor copies. The four changed files have no subsequent diff between that commit and the inspected branch.

The tracked ancestor diff is saved privately as `data/astra/038/ancestor-source.diff`. It shows redirected paths, disabled legacy G1 selection constants and a comment change, rather than a changed detector, window rule or mask formula. `030_prepare.py:12` and `033_prepare.py:22` describe copying and redirecting those ancestors. The actual private 030/033 copies and their provenance were not opened, so this is not proof of the running source's bytes.

- **Windows and masks:** `stage2_search.prepare:144` retains the frozen own-SPOC/neighbor-window rule and Petrova masking. `audit_all.py:102` still reads the shared window database. No new window or mask setting appears in the fix.
- **Options and grid:** both generators set `c6,p1` and use `GRID_V5`; the deliberate D2 change is the event threshold override, not a mask change. Baseline uses 7. Replays use saved development group product lists, including SAP suffixes and the same best-product PDC check.
- **Caches and injections:** raw cache keys include SAP/PDC mode and `info`; raw caches clear per star-sector, prepared caches per injection destination. Each injection copies flux before modifying it. SAP and PDC suffixes separate prepared entries. No unintended cross-arm reuse was found statically.
- **Seeds:** the fix changes none. Raw background replay has no new random draw. `033_draws.py:35` reproduces historical designs before making distinct fixed-seed draws and checks repeatability. Those draws are intentionally new, not frozen-run identities; no draw output was opened.
- **Saved output reuse:** `stage2_search.py:176` returns existing groups. `033_generate.py:125` also resumes completed groups without repeating their event identity assertions. Clean restart is therefore material. The brief says attempt 1 was archived; I did not inspect the new directories to verify cleanliness. Planet completion markers similarly trust saved work.
- **Input stability:** `033_run.py:30` fingerprints scripts, copied sources and selected auxiliary inputs, but does not lock campaign manifests, the window database or light files there. The review therefore assumes those shared inputs remain stable. Hash checks alone would establish byte identity, not scientific correctness.

No additional demonstrated normal-input replay fault was found. Full lower-threshold detection, scoring, planet recovery and scientific qualification are outside this review.

### 5. What Claude's reference test does not establish

**CONFIRMED by static inspection.** `033_reference_checks.py:25` to 67 independently derives first-row selection with CSV, checks opening before/after five fenced reads, and tests one reader exception. It requires at least six fenced sectors when any exist (`fenced[5]`); it is not a general small-fixture test. The G3 early return skips access/error tests when there are no fenced references.

It does not check `r.path` equivalence, malformed or cross-campaign paths, symlinks/hard links, shared-thread grants, prepopulated caches, exact QUALITY/time extraction, whether another caller could read flux during the grant, or full replay/scoring equivalence. I did not run it because it opens real reference files. My synthetic tests complement it, not replace a full runtime test with Lightkurve.

### 6. D1 rule b could change in principle

**CONFIRMED possible dependency; actual effect NOT TESTED.** `031_generate.py:43` to 51 uses the old design-only reference. The dump flag flows through `031_mixed_score.py:31` and `gap_dump` at line 44 into tier acceptance. Therefore changing reference can change an accepted background event and hence rule b's count. This is a code dependency, not evidence that any particular D1 event crosses the boundary. I made no new D1 count, rerun or verdict and do not reinterpret its filed result.

## Checks actually run

Command: `D:\second-sun\.venv\Scripts\python.exe -I -B research/astra/scripts/038_review_checks.py`.

The final run completed successfully: normal selection/filter/cache/cleanup checks, exception cleanup, preexisting permission preservation, two mutations caught, synthetic dump-boundary change, reproduced whole-file/thread permission and stale-cache limitations, reproduced cross-campaign path acceptance, three path rejection checks, and five authorized failed-attempt file summaries. Uses extracted AST function/class definitions and synthetic text files with a fake reader, not real FITS or a pipeline import. At most two application threads; numerical thread limits set to two within the test process only.

The first test attempt stopped because the crafted absolute path's lowercase project directory confused the sector parser. Changing only the synthetic path spelling exposed the Windows case-insensitive bypass. No production source was changed. No downloads, papers, outside services, real light files, process inspections or prohibited 033 outputs were accessed.

## What I did NOT check

Actual running source copies/provenance, current manifests or reference membership, real symlinks and hard links, Lightkurve internals, fresh-run cleanliness, restarted identity results, ladder counts, alarms, tiers, `scored/`, chosen settings, planet scores or D1 output. No claim of an independent full-science pass. Usage bars were not exposed, so actual consumption and stop-line compliance cannot be measured here.

## STOP SIGNS hit

**Conditional result/access risk:** finding 1 can select an unintended or G1 reference if a crafted or malformed manifest filename is present. Real-manifest applicability is **UNCERTAIN**. Frozen `r.path` versus reconstructed-path equality is also unverified. I stopped at the synthetic reproduction and did not change or stop D2. Claude must resolve these input conditions before using this review as final clearance; this report does not recommend a blind rerun or claim an actual fence breach.

## QUEUE PROPOSALS

FIX, node 1: validate reference filenames as basenames and constrain campaign/host placement, with an explicit check against the frozen manifest path after relocation. Preserve this synthetic cross-campaign regression. Cost: small code/test change; any running-source change remains Claude's decision.

## IDEAS

None beyond the reported guard correction.

## Disagreements with Claude

Agree with the reference-choice correction and code-level failure mechanism. The claim that the guard is exclusively a dump-time capability needs qualification: it temporarily permits whole-file access across the process. Also, current path validation does not enforce campaign containment. Synthetic evidence above supports both qualifications.

## Questions for Ahmed

None. Claude can inspect the relevant input metadata without a new scientific choice.

## Usage

Predicted 10 five-hour / 2 weekly points, cap 2 weekly. Actual NOT VERIFIED because no usage panel is exposed. Runtime model/effort unverified. Lesson: verify exact path containment separately from permission cleanup and first-row equality.

Next: Claude reviews the demonstrated guard gap against current reference metadata before clearing D2, a small read-only check with usage cost unmeasured; no Ahmed decision is needed unless it reveals a scientific disagreement.
