# 045c recipe K confirmation build, partial checkpoint

Model/effort: runtime identity and effort not independently verified; brief requests Sol medium.
4 December 2026, prepared after the 18:14 Kuwait clock reading. Tree node 1.6.

**Plain verdict:** PARTIAL. Bounded producer checks pass, but the complete confirmation runner and runtime qualification are unfinished. No confirmation seed was generated or opened. No confirmation outcome was scored. This is not an execution seal or permission to start 045d.

**Branch:** astra/045c-k-build, preserved. No Git writes, commits, switches, merges or pushes. The runner's existing `.codex_run.lock` is untouched. Data writes are confined to `data/astra/045c/`.

## Findings and what was built

1. **CONFIRMED, amended protocol byte check.** `045c_common.protocol_bytes()` checks both LOCK.md and amendment 1 against merged commit `6d2ed6ccdb45ff45cfa8fab48607355f1d311d34`, including exact line endings, and checks reachability from main. The mandatory original `045_verify.py --merged-ref 6d2ed6ccdb45ff45cfa8fab48607355f1d311d34` was launched separately with stdout/stderr redirected into 045c. Its completion is NOT VERIFIED at this checkpoint. Do not treat the smaller protocol check as full input verification.

2. **CONFIRMED, bounded recovery comparator checks.** `045b_score.py` implements the amended half-planted-duration recovery predicate and explicit star, primary, arm and score selection. Event/alarm matching has the separate wider rule and maximum-cardinality/minimum-distance diagnostic. `045c_checks.py` reconstructs the ten literal source edits made by the choosing wrapper and compares the actual comparator on 10 synthetic recovery cases and 160 B-arm coordinate comparisons from six saved, clean choosing trials. These are comparator checks only. They do not reproduce complete choosing recoveries, primary selection or final tiers.

3. **CONFIRMED, metadata and source relocation preparation.** `045c_runtime.py` repeats the pure metadata alias/scene/quarantine assessment before science imports and confirms the same 696 clean hosts. It verifies the sealed byte hashes of 12 existing frozen reference copies, writes path-relocated copies under 045c and records their digests in `runtime-source-receipt.json`. This preparation was run successfully, without importing science packages or decoding raw flux. Frozen originals are unchanged. The raw replay class includes listed-file, byte-hash, header, clock and write guards, but that class has NOT BEEN RUN.

4. **CONFIRMED, bounded planner, inference and refusal checks.** The deterministic synthetic planner produces 2,000 possible, 2,000 T156 and 400 reference attempts, checks host caps and refuses insufficient capacity. A two-host synthetic bootstrap fixture sharing hosts across all five bins gives point change 0 and interval [-100, 100], showing that repeat trials move with their host. Empty denominators remain undefined. Six deliberate gate/resume/capacity faults were rejected. Missing fairness review, eye adjudication, independent recount and Ahmed's approval never become an automatic adoption pass. Evidence: `data/astra/045c/checks.json`.

5. **NOT TESTED, scientific integration.** `EventScorer` extracts the five choosing scoring functions without running the original script and drafts historical/full context and conservative provenance reporting. `045c_inference.py` drafts joint-host inference and named populations. These components are not integrated into a complete background/plant/T109 driver. They have no scientific qualification claim.

6. **CONFIRMED, execution refuses.** `045b_run.py` provides the requested argument names, limits output to 045c, compares a future execution merge against the seven new source files, and requires complete source-matched qualification. Its normal execution path also has an unconditional refusal because the full science driver is not implemented. There is no seed generator in the delivered code. `045c_driver.py` is a deterministic task-planning component, not an operational science driver.

**Engineering concept:** a resume marker is useful only if it identifies both the task and the actual completed output bytes. The helper rejects a changed task, changed output set or corrupted output. This protects interrupted work; it does not prove the science is correct.

## Runtime, throughput and launch status

The only detached job started here is the mandatory original input verifier, launched from this worktree with project Python `-I -B`. The launcher reported PID 10720. Logs are `data/astra/045c/preflight.stdout.log` and `preflight.stderr.log`. No raw replay worker was launched. An estimated completion boundary of 18:55 Kuwait, one hour after preparation, is recorded in `progress.json`; this is an estimate, not an observed finish. The verifier has no scientific output and is read-only apart from redirected logs.

**Measured throughput at two workers: NOT MEASURED.** No runtime time estimate can be derived from the bounded tests. The earlier 24 to 72 hours, reserving up to 96 hours, remains an inherited, unverified planning range. It must not be described as measured by this build.

**Exact detached 045d science launch command: NOT AVAILABLE.** The reserved interface is not a qualified runnable confirmation. Do not start it, manufacture a qualification receipt, remove the refusal, or draw a seed. Claude's source merge alone cannot make these incomplete components qualified.

After the current verifier completes successfully, the following is an exact detached command for the BOUNDED QUALIFICATION ADAPTER, not for 045d. It repeats full input verification and then runs at most two raw-identity workers. It does not run a complete confirmation, establish all qualifications or draw a seed:

```powershell
Start-Process -FilePath 'D:\second-sun\.venv\Scripts\python.exe' -ArgumentList '-I','-B','research/astra/scripts/045b_run.py','--qualify','--merged-ref','6d2ed6ccdb45ff45cfa8fab48607355f1d311d34','--workers','2','--output','data/astra/045c' -WorkingDirectory 'D:\second-sun-astra2' -WindowStyle Hidden -RedirectStandardOutput 'D:\second-sun-astra2\data\astra\045c\qualify.stdout.log' -RedirectStandardError 'D:\second-sun-astra2\data\astra\045c\qualify.stderr.log'
```

This command is supplied for review, NOT claimed as launched or qualified. Count existing Python jobs before starting it, and retain the two-worker ceiling. Complete the missing science driver and runtime qualifications before creating an execution seal.

## Checks actually performed and exclusions

Performed: instruction/state/source inspection, read-only Git branch/status/diff checks, exact amended protocol comparison, physical metadata assessment, sealed-copy hashing/relocation, synthetic recovery/event/provenance/gate/resume/planner/inference tests, saved choosing comparator comparisons, and Python parsing. The final static receipt records delivery-file hashes and whitespace checks.

NOT performed: completed full merged-input verification; raw FITS decoding; zero-injection runtime/final-tier identity in all cells; K zero-injection replay; full saved B recovery reproduction; T109 windows/placebo replay; actual background or planted runs; full attribution journal qualification; 10,000 random whole-host resamples; complete protected product/era/radius reporting; two-worker throughput; execution-source merge; confirmation seed access; independent review; complete fence-check execution; usage-meter reading. No downloads, external writes or access to the other Codex worktree occurred.

## STOP SIGNS and process disclosures

The unfinished verifier prevents a positive full-input seal claim. Missing runtime qualification and the missing complete driver prevent seed access and 045d launch. This checkpoint uses the project's permitted handoff boundary while a detached job runs, rather than claiming that the brief is complete.

I retrieved the waiting verifier session repeatedly before switching to an automated completion wait. Those model-side retrievals violated the no-polling discipline. No healthy verifier log or fresh scientific outcome was inspected. The verifier's initial foreground tool wrapper was replaced by a detached process with redirected logs. Its completion and durability are still unverified.

Development corrections: the first metadata-only check failed because the CSV reader did not skip comment lines; that was corrected and the check passed. A newly appended usage row initially had CRLF whitespace flagged by Git; only that new row's line ending was corrected. After tightening inference interval validation, the expanded bounded checks were rerun and passed. Final static delivery checks parsed eight Python files and verified all twelve frozen originals against their sealed byte hashes. `git diff --check` passed. These checks do not establish full runtime correctness.

## QUEUE PROPOSALS

Node 1.6, existing K confirmation item: retain build status PARTIAL. The continuation must finish the driver, complete both-arm background and planted replay, T109, full B choosing reproduction, final-tier identity and protected inference, then measure two-worker throughput and prepare a genuinely executable detached command. No new science idea or relaxed gate is proposed.

## IDEAS

None outside the brief.

## Disagreements with Claude

No new protocol disagreement. Amendment 1 is implemented in the bounded predicate. Incomplete implementation is not a scientific verdict on K.

## Questions for Ahmed

None. No additional human authorization is needed to continue the authorized build after input verification.

## Usage

Predicted before work: 25 five-hour / 4 weekly points, cap 5 weekly. Actual NOT VERIFIED, panel unavailable. No claim that the cap was reached. Lesson: keep an input-verification wait separate from qualification and never present comparator agreement as complete recovery reproduction. See `research/astra/USAGE.md`.

Next: Codex continues the authorized build after successful input verification, because the operational driver and runtime evidence remain missing; remaining usage is unmeasured and needs to stay within the brief's cap.

PARTIAL, bounded components and checks delivered; full driver, completed input verification, runtime qualification, throughput and a qualified 045d launch remain unfinished, with no confirmation seed drawn.
