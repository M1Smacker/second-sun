SEALED: all 18 revised qualification stages and the finalizer completed. Qualified execution seal produced; no seed opened or confirmation launched.

# 048j: dump-only references, qualification and seal

**Scope slip, first attempt:** I left the inherited byte scanner outside the caller guard. Two completed scans each directly hashed the 56 dump-only references, 112 opaque byte reads outside the approved dump-time caller. No flux was parsed or reported by that scanner. I rejected that attempt, repaired the validator and fixtures, and restarted every qualification stage. The first attempt's receipts are retained under `data/astra/048j/attempt-1/`.

**Archival mistake:** a runner-owned log blocked the initial archive move. Chained preparation continued despite that failure and overwrote the first candidate JSON. Its scan, runtime and cleanup receipts survived, but the original candidate JSON is not preserved. No first-attempt result is used to qualify the delivered seal.

**Worker-limit deviation:** I executed the inherited seven-worker, one-thread raw qualification without enforcing AGENTS.md's six-worker maximum or its lower limit when other jobs run. Six Python processes were present before launching the revised coordinator. The seven-worker raw measurement completed in 54.953 seconds, but its success does not excuse the operational limit violation. Claude must review this deviation before accepting the delivered seal.

Tree node 1.6. Branch `astra/048j-k-seal`, unchanged throughout; no commit, branch switch, push or other explicit Git write command. Runtime model and effort are unverified; this brief names no override. Clock read: 8 December 2026, 15:18:59 Kuwait. Task data stays under `data/astra/048j/`. Pre-existing `.codex_run.lock` and runner-owned files are preserved.

## Delivered seal

Private artifact: `data/astra/048j/execution-seal.json`

SHA256: `f5f378aa34bf6e13f07254faf7305dc9969800148eacbf3ad311aa5dce8cb382`

Status: `QUALIFIED_AWAITING_CLAUDE_MERGE`. This is producer qualification, not independent review, adoption, permission to open the seed, or a filter freeze. The production CLI retains its unconditional pre-seed refusal.

## Findings

1. **CONFIRMED: separate, narrowed permission sets.** The candidate has 36,939 general entries with zero fenced per-star entries, plus exactly 56 `dump-only-references`. All 56 original reference pins match the 048h originals. All 36,918 other retained inherited general pins are unchanged; the one general-pin exception is `APPROVALS.md`, updated for Claude's appended amendment 7. The listed experimental visits contain zero fenced paths. Evidence: `048j_recount.py`, `manifest-recount.json`, `preparation.json`, and the separate terminal comparison with the original reference map. There are 112 execution-source pins, including twenty task helpers.

2. **CONFIRMED: caller restriction and requested mutations.** A listed made-up path passes only with both dump frames; another caller is refused; an unlisted path is refused even from both frames. Deliberately bypassing the caller check makes the denial test fail. The made-up files do not exist and their digest is substituted, so these tests isolate permission behavior. Real existing dump-file opens that bypass successful-return instrumentation are refused. Evidence: `048j_dump_guard.py`, `048j_guard_mutation.py`, `dump-mutation.json`. The unchanged frozen dump function returns only its finite TIME/QUALITY-derived dump times; its flux is not searched, planted, masked, plotted or scored.

3. **CONFIRMED: byte verification now obeys that same boundary.** The revised scanner hashes only the general set. Its initial 36,939-entry scan found fourteen newline-only mismatches. `restore_pinned_eol.py` restored all fourteen, zero failures; the second general scan found zero mismatches. In isolated campaign processes, all 56 dump-only references were then byte-verified by the read guard while the actual `stage2_search.dumps_for` via `033_inputs.dumps_for` opened them. That check was repeated at finalization. G2 accounts for all 56 restricted references; G3 has zero in this separate set. Total final byte matches: 36,995. No inherited science pin was repinned or normalized for acceptance. Evidence: `manifest-before.json`, `manifest-rechecked.json`, `eol-restore-receipt.json`, `dump-pin-verification.json`, the four `dump-pin-<campaign>-<before|final>.json` receipts and `delivery.json`.

4. **CONFIRMED: every scheduled revised qualification stage completed with exit zero.** These were guard mutation, saved choosing recount, choosing-manifest regression, G2 paired plants, G3 paired plants, known-system diagnostic, known-system context, closure/receipt mutations, input guard, amendments, synthetic checks, integration, driver, raw identity, G2 full-context identity, G3 full-context identity, sky scan and metrics. The finalizer also returned zero. The fixture repair adds the separate reference map to miniature test manifests and preserves the catalog, lexical and wrong-hash red witnesses. Evidence: `qualified-remaining-stages.json`, per-stage logs, `mutation-checks.json`, `input-guard-checks.json` and `delivery.json`.

5. **CONFIRMED: bounded runtime evidence, with exclusions.** Saved choosing catches recount G2 732/732 and G3 354/354, with zero B/K mismatches on both signs; this is a recount of the existing completed replay, not a new full reproduction. Both campaigns' bounded raw plants completed on both signs. Raw zero-injection qualification completed 27 new visits, 41 groups and 81 final records, seven worker exits zero, no resumed visits. Measured raw-worker wall time was 54.953 seconds, not a full-confirmation timing. Both full-context identity receipts passed. The sky scan checked 21,640 files and retained 21,638 after exactly the two previously approved exclusions. Evidence: `verification.json`, `bounded-plants-g2/g3.json`, `qualification-runtime.json`, `throughput.json`, `full-zero-g2/g3.json`, `sky-check.json`.

6. **CONFIRMED: known-system diagnostic completed without new windows.** TOI-1338 has thirteen sealed windows: nine observed and four predicted. One observed window is missing. In observed windows, real catches change from three for B to four for K, one gain and zero losses; predicted windows remain three for each recipe. Both window kinds have zero upside-down catches, gains or losses. Placebo remains unavailable under amendment 2 because the sealed source defines none. This is a diagnostic, not an adoption gate. Evidence: `known-context-qualification.json` and `known-windows-qualification.json`.

7. **CONFIRMED: successful-open receipts cover all 56 restricted files.** The delivered attempt records 615 successful API open returns: 492 runtime `builtins.open` returns and 123 guard byte-verification `io.open` returns, across 56 distinct dump-only paths. Every logged caller contains both required dump frames. Per-process private JSONL ledgers are pinned in the seal's evidence map. The guard refuses real uninstrumented dump opens; no other fenced reference was admitted. These are producer API receipts, not an independent operating-system trace. Evidence: `dump-opens-*.jsonl`, `delivery-check.json`, `048j_dump_guard.py`.

8. **CONFIRMED: terminal cleanup and seal consistency.** The revised coordinator ran from 13:56:50 to 15:17:16 Kuwait and ended after its synchronous children. All fourteen newline rewrites were restored to exact HEAD bytes after proving normalized text equality. `k_dump_delivery.py` independently repeats the local byte comparisons as a separate producer checker: fourteen HEAD restorations, twelve frozen originals, twenty task helper hashes, seal SHA256, all qualification-evidence hashes and every logged dump caller passed its assertions. No seed exists in this attempt's output, and none was opened. Evidence: `controller.json`, `workcopy-restore-receipt.json`, `delivery-check.json`. Read-only Git diff showed only the usage note among tracked changes; new helpers and this report are untracked for the runner to commit.

**Engineering concept:** a manifest grants permission, not just a list of bytes to hash. Validators must use the same restricted access path as the work they validate. Matching hashes establish byte identity, not scientific correctness or safety.

## First attempt and intervention record

The first coordinator ran from 13:14:31 to 13:53:29 Kuwait. Seven stages completed; stage eight, `mutations`, failed because both catalog fixture arms exited one when their miniature manifests omitted the new field. Its terminal producer checker verified fourteen HEAD restorations, twelve frozen originals and twenty then-current helpers. Its open ledger recorded forty valid-caller API returns across eight restricted files. The direct hash reads described at the top are separate and were not in that runtime ledger.

After identifying the validator defect, I attempted to stop only the owned process tree. The exact parent-process query was sandbox denied before any termination:

```powershell
Get-CimInstance Win32_Process -Filter "ParentProcessId=19064" -ErrorAction Stop
```

The escalated request failed with `approval request failed`. I did not substitute another termination mechanism. The process ended naturally, its cleanup was verified, and the repair was applied only afterward. This historical process id is not a command to rerun. The launcher process and actual interpreter child had different ids, as recorded in the private receipts.

Early terminal transport checks were too frequent, despite using a single shell process wait and leaving healthy logs unread. Later waiting used one long tool continuation with automatic status messages, without model decisions or progress/log inspection. The second shell wait allowed two hours and actually lasted over one hour, exceeding the standing one-hour-per-wait limit. These process-management deviations did not change the science settings or seal inputs.

## Reproduction and receipts

The delivered helpers are already pinned. Do not run preparation over the delivered artifact: preparation deliberately rebuilds a candidate. The safe terminal verification command, with no science import or light read, is:

```powershell
& D:\second-sun\.venv\Scripts\python.exe -I -B research/astra/scripts/k_dump_delivery.py
```

Preparation used `048j_prepare.py` followed by `k_dump_revision.py`, then task-helper pin refresh, the separate metadata recount, focused mutations and fixture checks. The revised `048j_launch.py` ran a full general scan followed by `048j_control.py finish`; that command restored pinned newlines, rechecked bytes, verified restricted references through the dump caller, reran all eighteen stages, finalized and restored work-copy bytes. All runtime outputs and logs are under this task's data folder. No first-attempt receipt is used as passing evidence for the delivered seal.

Cleanup intentionally restores HEAD line endings, so fourteen work-copy files again differ from their execution pins. A future authorized execution must restore pinned newlines and repeat its required byte checks. The delivered seal JSON and its evidence remain unchanged.

## What I did NOT check

- No independent review, full project fence-check run, seed, confirmation draw or production confirmation.
- No new full choosing reproduction; only the saved replay was independently recounted by the standalone local checker.
- No new known-system windows, placebo definition, thresholds or recipe changes.
- No measured full-run duration; the small warm-cache raw measurement is not a reliable full-run forecast.
- No exhaustive independent test of every third-party low-level I/O API. The guard refuses existing reference opens outside its instrumented APIs.
- No full manifest rehash after intentional HEAD restoration. The fourteen restored targets, twelve frozen originals, twenty task helpers, seal and evidence were checked instead.
- No original first-attempt candidate JSON survives the archive mistake; do not claim its byte identity from the retained receipts.
- No usage-panel reading or budget-compliance claim.

## STOP SIGNS hit

First-attempt caller-boundary violation, fixture failure, sandbox-denied process inspection, failed escalation and worker-limit violation are disclosed above. The first attempt was rejected; natural termination allowed verified cleanup and repair. Every delivered qualification stage was rerun on the revised pinned sources. Independent Claude review remains required, particularly of the initial scope slip, operational deviations and approval-document pin exception.

## QUEUE PROPOSALS

No new unresolved implementation proposal. The validator-boundary and miniature-fixture repairs are delivered in task helpers for Claude's review. They are not changes to the frozen filter or an adopted new version.

## IDEAS

None outside the brief.

## Disagreements with Claude

None. No reference star, threshold, window, scoring rule or scientific verdict was substituted.

## Questions for Ahmed

None.

## Usage

Predicted 20 five-hour / 3 weekly points, 55 calls. Actual usage and remaining budget are NOT VERIFIED because the panel is unavailable; the call estimate was exceeded. No budget-compliance claim. Lessons: place byte verification behind the access boundary before a full scan, run miniature-fixture compatibility checks first, stop command chains on errors, exclude runner-owned files from archives, and use one bounded terminal wait rather than repeated model turns.

Next: Claude independently reviews the delivered seal and the disclosed first-attempt deviations before accepting it; one bounded review, usage unmeasured, requires Claude.
