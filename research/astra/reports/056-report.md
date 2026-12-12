The fair real-light test is not finished, so it gives no new verdict on the old two-dip engine yet.

# 056 fair two-dip bench, node 1.3, T199 part 1

Runtime model: GPT-6, effort not exposed; brief requested Sol medium. Date: 13 Dec 2026, Kuwait. Launch clock: 00:21:54. Branch: `astra/056-two-dip-fair-bench`. No commits, branch switches, Git writes, pushes or publication performed.

**Status: PARTIAL, background experiment launched.** The portable grader, input qualification, executable benchmark and README are delivered. Real DEV calibration, real easy-plant qualification, weak-plant results, CHECK results and signed alarm gates are pending. A process launch is not evidence that these stages completed.

## Findings

1. **CONFIRMED, grader verification:** 15 tests passed, 0 failures and 0 errors. `056_test_grader.py` saved `data/astra/056/grader-checks.json`. Tests include planted-width time matching, visit identity, sign and host isolation, one-to-one stack attribution, duplicated alerts, zero amplitude, missing hosts, strict threshold ties, and vetted-event calibration before budgeting. The deliberate broken host-credit grader scores 1 where the correct grader scores 0. Matching is compared with exhaustive assignments; exact one-sided intervals are compared with independent SciPy beta quantiles. These are producer tests, not independent review.

2. **CONFIRMED, made-up raw-light integration:** `056_qualify.py` recovered the single easy plant on both signs with measured stock scores 19.7679 and 14.7709 above a fixed synthetic calibration cut of 8.84925. Both scored above 12. Unrelated high-score events earned 0 credit. Zero injection produced identical raw/prepared light and box-score arrays. An independently solved circular geometry recovered the true period among the old engine's aliases. Both isolated copied modules were checked, and the write/fenced-read guards refused their two test accesses. Evidence: `data/astra/056/synthetic-qualification.json`. No real host light was used for these checks. The optional lightkurve `tpfmodel` warning did not prevent this test; no package was installed.

3. **CONFIRMED, pre-light input selection:** metadata qualification retained all 633 hosts in the authenticated 047 timing scope, with no additional rejection. The clean design split contains 696 hosts, 418 DEV and 278 CHECK. Available scoped inputs contain 378 DEV and 255 CHECK. The other 63 clean hosts do not enter this scoped detector comparison. Current target membership, scene quarantine, cross-fence Gaia aliases, nearby denied positions, and the literal known-host exclusions from the pinned upstream identity helper were checked before any science import. Only that helper's source was read, never its other private inputs or entry point. Evidence: `056_prepare.py`, `data/astra/056/preparation.json`, private `scope.json` and `split.json`.

   Split-file SHA256: `1ec2184c0faa15a9de7b5ce894841a19510ea97aed07f39a783b021ebd8866d1`. It was written before light access. An interrupted preparation preserved and verified the identical split, rather than drawing another split.

4. **CONFIRMED, source identity and adapters:** all 16 recorded 047 source pins matched on initial inspection. The scoped stock detector matched its pin directly. The mask matched its pin after LF normalization and in the tracked Git blob. The apparent mask mismatch was line endings, not scientific drift. Exact pinned bytes were copied locally. Engine scoring, aliases and the three geometry function bodies are preserved; the scoped loader's source directory and in-memory catalogue root are redirected. Frozen production files were not edited. Evidence: `data/astra/056/source-pins.json`, `056_prepare.py` and `056_engine/`. Byte identity does not prove mathematical correctness.

5. **CONFIRMED, plan sealed and launch requested; runtime outcome NOT TESTED:** the plan pins 14 source/document files plus its input and qualification evidence. Plan SHA256: `66343bc43ecd9fe93219adcae25d1b5326fff74f8382a0d6747a25ff091a207f`. `data/astra/056/launch.json` records one launched process, 19 Python processes already present, and a planning finish of **13 Dec, 03:21:54 Kuwait**. This is a three-hour estimate from the older workload, not a measured 056 forecast. The worker enforces BELOW_NORMAL, two Numba threads and a 3 GiB free-memory floor. No worker health, real control counts or real recovery result is claimed here. `progress.json` is the terminal status authority; no repeated checks or healthy-log polling were performed.

6. **CONFIRMED, static handoff only:** all 14 sealed source/document hashes still matched after launch, 12 Python sources parsed, and the current branch remained the requested branch. The tracked diff named only the usage ledger; the new scripts and report are left untracked for the runner to collect. Evidence: `data/astra/056/handoff-static-checks.json` and the read-only Git checks. This is not runtime validation of the real benchmark and did not inspect its progress or logs.

## What changed and why

The new grader gives credit only to the event that cleared the event-specific review cut and matches planted truth. A stack needs two distinct correctly matched anchors. A host passing because of another event is insufficient. This distinction prevents the original host-maximum attribution defect.

The fixed DEV workload is floor(3 * DEV hosts / 35) vetted review items per sign for each search, preserving 047's nominal 3/35 workload ceiling. Vetting occurs before calibration. Stock and combined have separate event-score cuts at the same ceiling; no single maximum per host consumes all its review opportunities. Boundary ties can reduce realized counts and must be reported. DEV control cuts are frozen before planted grading and reused on CHECK. Newly alerted unplanted hosts are then judged against the <2% gate with exact one-sided 95% upper bounds, separately on both signs. Lost stock recoveries and alarms are also retained.

The run first processes DEV controls, then six preselected DEV hosts with one timing-safe 3-hour easy plant on both signs. Each must be attributed by stock at the frozen real cut with measured score at least 12. If that fails, the fair test is unqualified and CHECK stays unopened. There is no threshold or amplitude retry after grading. The timing-safe easy centers are selected before their host's control light is read.

Weak plants use independent circular primary-star timing roots, period and mass-ratio ranges from 047B, 2 to 4 events, widths 3 to 24 hours, and requested SNR 3 to 7 relative to the untouched control's box-noise scale. Actual post-processing scores are stored for honest weak-band denominators. Raw flux is reloaded, checked against the control's file hashes and altered before masking, windows and detrending. Both raw injection signs are processed. The original 047B has no additional timestamp jitter; noisy measured timings provide that uncertainty here too.

All machine artifacts are under `data/astra/056/`. New code and documentation are under `research/astra/scripts/`. The engine-independent module and adapter contract are in `056_grader.py` and `056-README.md`, ready for Donnie's adapter work. Per-host truth, alert evidence and alias counts remain private. Completed run outputs are designed to include signed event/host recovery, control alarms and their additions/losses, period/magnitude/product/era bins, and alias counts for credited stacks.

## What I did NOT check

- Real calibration cuts, actual real-background easy-plant recovery, weak-plant recovery and realized SNR-band occupancy, CHECK outcomes, or the signed alarm gates. These require the launched worker's terminal outputs.
- Full production Tier 1, official P or a claim of a deployable Petrova improvement. This experiment uses the old scoped stock primitives plus the documented fixed event vetter, not the full current production retiering, second-product or common-moment chain.
- Pixels, manual vetting, candidate origin, the 63 unavailable hosts, or known-system light. No planet or lead claim is made.
- The original disk-overlap injection shapes: this bench uses circumbinary-like boxes at independently generated 047B-style circular contact times. It is not an eccentric, inclined or limb-darkened population test.
- Original 047 process isolation: this adapter persists forecasts before held reads in one process. The paired untouched controls provide the predeclared amplitude scale; their flux never selects orbit hypotheses.
- A separate real zero-injection pipeline rerun. Zero-depth credit is tested on saved untouched control alerts; raw/prep/box zero identity was measured on made-up light.
- Independence of hosts exposed to common detector effects. The reported binomial interval assumes independent host outcomes. Small bins need not be capable of separately passing 2%.
- Independent review, Claude's branch/session fence review, usage bars, or completion of the background process.

## STOP SIGNS and execution issues

- No frozen-file, fenced-light, K, key-file or outward-action exception was taken.
- The first preparation stopped on the mixed LF/CRLF stock pins after writing the split. The rerun verified the existing identical metadata and recovered exact pinned source bytes; no light was accessed and no split was redrawn.
- Synthetic admission first stopped on an incorrectly typed Windows process handle; explicit Windows ctypes types fixed the priority call. Its initial guard also refused required venv package reads; the allowed interpreter's own package tree is now explicitly admitted. No failed admission opened real light. The subsequent synthetic qualification passed.
- Windows denied CIM memory access. The worker uses `GlobalMemoryStatusEx` instead; no system setting was changed.
- PowerShell refused execution of the launcher `.ps1` under its script policy. The same authorized launch commands were issued inline; execution policy was not changed. The benchmark sources and sealed plan were not modified after locking.
- The project forbids polling long jobs. The handoff therefore remains PARTIAL rather than inventing a result while the background run proceeds. Any `failed` or `unqualified` terminal status must be retained, not erased by a restart.

## QUEUE PROPOSALS

None yet. T199 part 1, Tree node 1.3, remains open until the real experiment reaches a terminal state and is reviewed.

## IDEAS

None beyond the authorized reusable grader.

## Disagreements with Claude

None filed. The previously rejected 047 verdict is not reinterpreted.

## Questions for Ahmed

None.

## Usage

Predicted: 25 five-hour points, 4 weekly points, bounded 65 further calls after intake. Actual: NOT VERIFIED, usage panel unavailable. Lesson: verify mixed newline pins and Windows handle types before launching the science run; a passing synthetic grader is not a real sensitivity qualification.

Next: Claude checks the terminal 056 artifacts after completion, using one short review to decide whether this scoped fair test is qualified; no additional experiment is authorized by this report.
