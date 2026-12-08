READY FOR CLAUDE REVIEW: the measured raw-work inventory can exceed 96 hours, about 324 hours at the new bounded sample rate. One rehearsal guard refusal remains unexplained.

**Path slip:** a failed qualification probe entered the inherited `data/astra/048j` harness setup and attempted `mkdir(exist_ok=True)` on its existing output, temporary and cache directories before an import refusal. Their creation and directory-write timestamps remained from 8 December. I did not inventory every old temporary/cache file, so I do not claim a complete outside-output byte audit. The successful rerun has a separate outer write fence that rejects qualification writes outside `data/astra/048l2`.

# 048l2: executable K entry, rehearsal and execution qualification

Runtime model and effort are unverified; the brief gives no override. Tree node 1.6. Clock read: 9 December 2026, 01:24:16 Kuwait.

**Plain verdict:** producer qualification and seal delivered, with one unexplained rehearsal refusal retained for review. No real confirmation seed or journal was created, and no confirmation run was launched.

**Branch:** `astra/048l2-k-entry`, unchanged. No Git write command, commit, push, merge or publication. The pre-existing runner lock was preserved. Generated files are under `data/astra/048l2`; the path slip above is disclosed separately.

## Findings

1. **CONFIRMED, the production adapter needed more than removing a refusal.** `048l_loader.py` now preserves the requested output instead of resetting it during runtime loading, connects the defining globals of the exported `open_runtime` function to the new adapter, and publishes source copies/receipts before child dispatch. `048l_preflight.output_boundary` checks the resolved destination while returning the worktree data-junction path required by the inner guard. These defects were exposed by actual adapter failures, followed by a successful raw identity rerun. Scientific scoring and the original unconditional-refusal entry remain unchanged.

2. **CONFIRMED, the RAM admission floor is 3 GiB.** `memory_floor` refuses 2.99 GiB and accepts exactly 3.0 GiB in `test_memory_floor_refuses`. Preparation coordinators wait in their own process, with 120-second rechecks and a three-hour bound, if initial free RAM is below 3 GiB. No actual three-hour wait was needed. The production floor remains a start check, not a promise of a continuous 3 GiB reserve.

3. **CONFIRMED, the rehearsal uses the CLI and real orchestration.** `048l_run.py --rehearsal` substitutes miniature input/Git stores and synthetic light, catalogue and scorer services. It retains the original 696-host planner, all 4,400 attempted slots, parent companions, worker partitioning, transactions, aggregation, 10,000 host bootstrap replicates, inference and decision functions. Miniature authority runs the original lock verifier against its explicitly synthetic package. Production authority rejects a synthetic seal. The final successful rehearsal, `rehearsal/cli-4`, took 123.875 seconds on resume and produced all 31 expected CLI completion receipts. All worker modes ran with seven slots and one numerical thread. An owned worker was actually killed; resume preserved 298 completed markers and identical seed/plan bytes, aggregated 6,400 outcome rows, and reached the expected synthetic verdict `NOT YET, quantitative gates not established`. Peak synthetic process-tree RSS was 0.463 GiB. Evidence: `cli-rehearsal.json`, the fixture seal and per-mode completion receipts.

   **UNCERTAIN, one earlier stronger-guard run refused a trial output path.** `rehearsal/cli-3` failed closed. The only subsequent helper change adds the refused/allowed paths to the error message; no guard condition was relaxed. The next full run passed. I do not claim a functional repair or a known root cause. That guard is rehearsal-only; production uses the existing inherited guards, and the real adapter identity slice passed separately. The failed logs are pinned in the final seal and the unresolved refusal is an explicit seal limitation.

4. **CONFIRMED, refusal checks can fail.** `048l_checks.py` passed 16 authority cases, including wrong merge, changed source byte, an unmerged dependency with an updated private pin, existing seed, existing journal, unseeded/unqualified worker, wrong output, missing qualification, changed protocol, failed original lock and the memory floor. Disabling seed-state refusal made the journal test fail, with one assertion failure and zero test errors. The actual CLI refused the incomplete candidate worker before science/seed access. Evidence: `authority-checks.json`, `authority-checks/baseline.txt` and `authority-checks/mutation-red.txt` under the private output folder.

5. **CONFIRMED within the reviewed Python path, scratch isolation is exercised.** `048l2_isolation.py` passed three open/read/write probes, four directory/rename/removal/scan probes, real seed-callback refusal, and actual rehearsal CLI refusal of `data/astra/045h`. Removing the guard made the audit-only mutation fail without performing OS file I/O. The final rehearsal uses `048l2_scratch_guard.py`. This is a Python audit fence plus source identity checking, not an OS sandbox against arbitrary native code. Evidence: `isolation.json` and its three logs.

6. **CONFIRMED, the new real adapter passed the inherited raw identity slice.** Seven workers, one numerical thread each, completed all 27 predetermined design visits: 41 product groups and 81 final records. All worker exits were zero. Raw and final zero-injection identity checks use the inherited qualification functions. Wall time was 129.781 seconds. The slice uses the same existing sample, not a new confirmation draw. Evidence: `production-probe/measurement.json`, per-worker receipts and logs. The first attempt stopped at an unpinned qualification sample; that existing sample is now explicitly pinned. The subsequent failed attempt exposed the exported-function binding defect and the path slip above.

7. **CONFIRMED measurements, UNCERTAIN full-run forecast.** Synthetic process-tree peak on the earlier successful rehearsal was approximately 0.46 GiB RSS. The real seven-worker raw slice peaked at 3.555 GiB summed worker-tree RSS and 3.227 GiB private memory; minimum free RAM was 1.638 GiB. The raw measurement excludes its coordinator, full injected-trial context, aggregation/bootstrap and other jobs. Seven is the largest tested count and fitted that measured machine state. At only 3 GiB starting free, this measured RSS budget does not fit: simple proportional budgeting gives five workers, but that is an untested resource estimate, not a qualified five-worker configuration or full-context safety guarantee. The sealed launch surface retains seven slots; it must not be described as safe merely because the 3 GiB admission test passes.

   The measured rate is 27/129.781 = approximately 0.208 visits/second. Applying it to the inherited inventory gives 12.83 hours for background alone and 324.04 hours for the upper raw-work scenario. The earlier 137.21-hour scenario also exceeded 96 hours. Neither scenario is an expected full-run wall time or confidence interval. Geometry, differing parent depths, trial-context scoring, repeated child preflights, I/O contention and full-run memory remain unmeasured. Completion within 96 hours is **NOT ESTABLISHED**. No rule, threshold, population or verdict was adjusted to make the forecast fit.

8. **CONFIRMED, original-pin refusal exposed newline-only drift.** The real original lock verifier initially refused. `048l2_pin_check.py` found 17 original source/input mismatches, all newline-only, with zero content changes. They are 14 earlier scripts and three fence-catalogue CSV files, all inside `research/astra`. The three CSV representations also conflicted with the predecessor execution pins. Under the existing run-only text-restoration authorization recorded in RESUME, `048l2_restore.py` restored exact original-lock bytes; `048l_prepare.py` derives the three replacement execution pins from that restoration receipt. No original lock, package or frozen filter pin was changed. All 17 restored files match Git HEAD after CRLF-to-LF normalization. Independent CSV parsing also found identical rows and fields in all three catalogue representations. Default `git diff --check` flags the deliberately restored CRLF script lines; command-local `core.whitespace=cr-at-eol` passed with no output. Evidence: `original-source-pin-check.json`, `eol-restoration.json`, `catalogue-representation-check.json`, and the read-only Git comparison. Do not normalize those working bytes away to silence the default whitespace check. `048l2_restore.py` can restore the same original pinned representations after a checkout, refusing any content difference.

9. **CONFIRMED bounded preservation checks.** All 112 inherited named execution sources and 32 inherited evidence files still byte-match the predecessor. All 12 frozen filter files match the original package. Sixteen preparation Python files parse, and all 128 candidate named source pins match current bytes. The current candidate has 638 conservative Python pins and 56 separate caller-restricted dump references, with zero original-package overlap. These are producer byte/inventory checks; they do not establish independent semantic correctness. Evidence: `static-verification.json`.

**Engineering concept:** exporting a Python function copies a reference to the function, not its defining namespace. Changing the exported adapter name left the function calling its old global adapter. The raw run exposed this; correcting the defining global fixed the actual route while retaining the guards.

## Final execution evidence and launch line

**CONFIRMED, full validation passed before the diagnostic-only helper change.** The actual original lock verifier accepted its original merge reference. The full original verifier took 1,030.719 seconds; original verification plus candidate input/evidence hashing took 2,069.094 seconds, or 34.48 minutes. All 36,957 candidate general pins and the 32 inherited evidence files matched. The original package contains 36,270 pinned files totalling 17.525 GiB. Dump references were excluded from general hashing. Evidence: `validation-full.json` and `validated-candidate.json`.

**CONFIRMED, the final validation is incremental over that full run.** Exactly one expected hash changed afterward: diagnostic text in `048l2_scratch_guard.py`. All other 36,956 input pin mappings, protocol pins and dump-reference pins are identical. A fresh run checked every one of the 638 Python byte pins, all 508 original source/input pins and all 128 named source pins. The original data scan was retained, not repeated after that helper change. `validation.json` records this scope explicitly and points to the pinned full-validation evidence. Current helper bytes were exercised by successful `cli-4`; the refusal and isolation tests were rerun afterward. Do not read this as a second full data scan or as production merge verification.

**CONFIRMED, producer seal issued from evidence.** `048l2_seal.py` derived all five new flags from passing receipts. The final artifact is `data/astra/048l2/execution-seal.json`, status `QUALIFIED_AWAITING_CLAUDE_MERGE`, with 128 named sources, 36,957 general pins, 56 separate dump references and 46 evidence files. Post-seal annotations add failure evidence and limitations without changing any qualification flag. All 128 named source hashes and 46 evidence hashes were checked again after annotation. The actual qualified CLI worker refused an invalid merge reference, before worker/seed access. Root seed/journal existence checks were negative in all five relevant output locations. Evidence: `delivery.json` and `qualified-wrong-merge-refusal.txt`.

Final execution-seal SHA256:

`5cd3b251fceb6aede0fc6b962eca0a985b057c156c7f08b1f7d71cff3ed2da54`

The original full verifier alone took 17.18 minutes. Production also checks committed execution sources and repeats both seal verifications in every process. That overhead is additional to the raw-work scenarios, with concurrent I/O effects unmeasured. The forecast is in `forecast.json`; there is no honest established full-run expected finish within 96 hours.

The following is the exact **future background launch line**, for Claude after source/merge, fence, unresolved-refusal and resource review. It resolves the full local `main` SHA at launch. It sets numerical thread variables only in a child shell, starts hidden and retains logs under this brief. It was not executed. `--workers 5` is not a supported substitute for the sealed seven-slot partition.

```powershell
Start-Process -FilePath 'cmd.exe' -ArgumentList @('/d','/c',('set NUMBA_NUM_THREADS=1&& set OPENBLAS_NUM_THREADS=1&& set MKL_NUM_THREADS=1&& set OMP_NUM_THREADS=1&& D:\second-sun\.venv\Scripts\python.exe -I -B research/astra/scripts/048l_run.py run --merged-ref '+(git rev-parse main).Trim()+' --execution-seal data/astra/048l2/execution-seal.json --seal-sha256 5cd3b251fceb6aede0fc6b962eca0a985b057c156c7f08b1f7d71cff3ed2da54 --workers 7 --output data/astra/045h')) -WorkingDirectory 'D:\second-sun-astra' -WindowStyle Hidden -RedirectStandardOutput 'D:\second-sun-astra\data\astra\048l2\production.stdout.log' -RedirectStandardError 'D:\second-sun-astra\data\astra\048l2\production.stderr.log' -PassThru
```

Primary executed entry points, each with `D:\second-sun\.venv\Scripts\python.exe -I -B research/astra/scripts/<name>`: `048l_prepare.py`, `048l_checks.py`, `048l2_isolation.py`, `048l_static_verify.py`, `048l2_pin_check.py`, `048l2_restore.py`, `048l2_runtime_probe.py`, `048l2_validate.py`, `048l_rehearse.py`, and `048l2_seal.py`. The delta verification, CSV parser comparison, seal annotations and final qualified-worker refusal were bounded inline Python checks; their scope and artifacts are recorded above. Repeating full validation on the final bytes is possible through `048l2_validate.py` after preparing an incomplete candidate, but the delivered evidence explicitly retains the first full scan plus the helper-only delta.

The future launch line passed static PowerShell parsing with zero syntax errors. It was not executed. The final CR-aware Git whitespace check passed, and the branch was verified unchanged.

## What I did NOT check

- No real confirmation seed/draw, confirmation outcomes, full confirmation run, G1 light or new sealed-star design experiment.
- No full-trial-context peak RAM, measured five-worker configuration, full-run duration, 96-hour completion guarantee or concurrent-fresh-launch race test.
- No actual three-hour low-memory wait or passing adoption branch on real outcomes.
- No new source/merge equality check can complete before the runner commits and Claude reviews/merges this work. Every production process must still enforce that check and both seals before seed/science access.
- No independent review or project fence scanner was performed here; Claude's required review/scanner remains outstanding.
- No complete audit of the inherited temporary/cache subtree after the disclosed failed setup.
- No established root cause for the earlier rehearsal-only guard refusal. The successful diagnostic-only rerun does not establish a repair.

## STOP SIGNS hit

The incomplete seal blocked execution. The real original-lock mismatch blocked final sealing until exact pinned newline representations were restored. Unsealed qualification metadata and the wrongly bound adapter were refused. The stronger scratch guard also refused one rehearsal before a later successful run; no cause is claimed. The 96-hour forecast, minimum-start-memory risk and unexplained rehearsal refusal are explicit review constraints, not silently waived gates.

## QUEUE PROPOSALS

Node 1.6: keep the duration and full-context memory question attached to the existing K launch review. No new filter rule or separate build is proposed.

## IDEAS

None outside the brief.

## Disagreements with Claude

None requiring a scientific decision. The old 5.4-hour background figure was never a full-run forecast; the measured inventory cannot support a promise of completion within 96 hours.

## Questions for Ahmed

None. Claude's technical/source/resource review remains required before any real launch.

## Usage

Predicted 30 five-hour / 5 weekly points, bounded 85 calls; the work and waiting exceeded the estimate. Actual bars are NOT VERIFIED because no usage panel is exposed. Several short completion waits were used before a blocking wait, exceeding the intended no-polling pattern without reading healthy worker logs. Later waits used one blocking orchestrated wait with automatic status notices. Lesson: qualify the actual loader globals and verify the original lock as well as the successor seal; do not turn a raw-sample memory measurement into a full-run guarantee.

Next: Claude reviews the sealed source, evidence and stated resource/refusal limits before any launch; review usage is unmeasured and requires the first key.
