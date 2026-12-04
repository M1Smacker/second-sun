Model/effort: runtime identity and effort unverified; brief requests Sol medium.

# 045f: Recipe K fresh test, amendment 3 qualification

Tree node 1.6. Prepared 4 December 2026 after the 20:09 Kuwait clock reading.

**Plain verdict:** BLOCKED. G3 fully reproduces its 354 eligible choosing trials. G2 stops after 22 completed trials at one untouched-event change to `sap_burst_n`, outside the common/common_n exception. No confirmation seed was drawn or opened. No confirmation run was launched. No qualified execution seal or detached science command is available.

**Branch:** `astra/045f-k-driver`, preserved. No Git writes, commits, switches, merges or pushes. The existing `.codex_run.lock` was left alone. Machine outputs are restricted to `data/astra/045f/`. No access to the other Codex worktree was needed.

## Findings

1. **CONFIRMED, amendment 3 is implemented in the shared reproduction/replay scorer.** `045f_science.py` retains the previous counterfactual requirement: restoring only old common counts must reproduce the entire old untouched record, including B/K acceptance. It recounts both saved states with the frozen `common_moment_n`, then probes its exact window to reconstruct distinct contributing hosts. Only the planted host may enter or leave that set. Other changed inputs, membership changes, invalid saved counts or foreign-host contribution changes refuse scoring. The same scorer is used by the raw replay component, but a complete confirmation runner is not qualified.

2. **CONFIRMED, full choosing reproduction was attempted, with no skipping beyond a refusal.** `045f_reproduce.py g2` and `g3` use saved clean choosing fixtures, both recipes, both signs and unchanged historical reduced-before context. Private evidence: `choosing-reproduction-{g2,g3}.json`, `explained-differences-{g2,g3}.json`, reproduction logs and `blocker-recount.json` under 045f.

| Campaign | Completed trials | B/K/sign comparisons | Recovery disagreements | Explained neighbour differences | Unexplained differences before stop |
|---|---:|---:|---:|---:|---:|
| G2 | 22 | 88 | 0 | 67 | 1 |
| G3 | 354, complete eligible population | 1,416 | 0 | 87 | 0 |

| Campaign | Real/B | Real/K | Flip/B | Flip/K |
|---|---:|---:|---:|---:|
| G2 explained entries | 41 | 41 | 26 | 26 |
| G3 explained entries | 40 | 40 | 47 | 47 |

The recipe columns describe the same neighbour differences separately for each recipe, not additional distinct events. G2 explained counts include any differences checked in the stopped trial before its refusal. That trial is not counted as completed. Counts after its first refusal are unknown. G3 completed its independent campaign job; its measured saved-event scoring section took 145.781 seconds. This is not seven-worker raw throughput.

3. **CONFIRMED, the new blocker is a separate SAP burst count.** `045f_diagnose.py` captures only the already-stopped G2 trial and reproduces the same refusal without waiving it. `045f_recount.py` independently uses plain Python sets and the frozen SAP window literal, without importing the pipeline or scorer. The untouched event's distinct SAP-flip neighbour count falls from **7 to 6**. The planted host is the only removed contributor. `common_n` and B/K acceptance remain unchanged. Restoring common counts leaves `sap_burst_n` different, so amendment 2 item 1(a), retained by amendment 3, is not satisfied. Even a count-only change remains subject to the exact-record rule.

The frozen SAP code counts SAP flipped events separately in `pipeline/stage3_report.py:35`; it writes `sap_burst_n` at line 40. This source explains the saved count, but does not authorize an exception. No lock, threshold, frozen source or verdict was changed. Evidence: `sap-blocker-context.json`, `unexplained-identity-g2.json`, `diagnostic-repeat/`, and `blocker-recount.json`.

4. **CONFIRMED, made-up qualification within its stated scope.** `045f_amendment_checks.py` passes an added contributor, a removed contributor and exact no-plant identity; it refuses four invalid fixtures, including foreign-host changes and an invalid saved count. Strict window boundary and camera checks pass. A mutation of the actual changed-host guard expression makes its foreign-host witness red. This is an expression-level mutation, not a complete driver mutation. `045f_checks.py` plans 4,400 made-up attempts, reproduces paired interval [-100,100] and real-minus-flip interval [-200,200], agrees with its separate scalar calculation, terminates only its own fixture child, resumes it, leaves a second resume unchanged and refuses corrupted completed output. The actual recovery comparator mutation also turns red. Evidence: `amendment-checks.json` and `synthetic-checks.json`. The interrupted-child fixture is not a full science-driver restart test.

5. **CONFIRMED, placebo remains NOT AVAILABLE.** The shared known-window wrapper and delivery/readiness receipts explicitly use amendment 2. No substitute placebo was invented. Known-system windows were not replayed again in this task.

6. **NOT TESTED, continuation drafts for the unfinished driver.** `045f_run.py` drafts seven-worker background/trial stages, parent replay reuse, aggregation, source/input checks, a project-read guard and inference dispatch. `045f_results.py` drafts radius inputs and selected-radius receipts checked against K's actual cap, parent population collection, actual-product mapping, protected alarm slices and historical/attributed inference. These are preparation, not completed scientific implementation. Explained-neighbour changes are not yet integrated into every alarm gate; complete aggregation/provenance/read-set closure and the proposed authorization path remain unqualified. The CLI contains an unconditional source-level refusal before seed handling and before worker execution. Editing a private receipt cannot bypass that refusal.

7. **CONFIRMED, bounded delivery checks only.** `045f_delivery.py` parses all **15** new Python sources, checks their whitespace and forbidden characters, and compares all **12** frozen originals to their sealed byte hashes. An actual `045f_run.py run` subprocess exits nonzero with the documented no-seed refusal, before source-seal or seed processing. No seed or seed-journal file exists under 045f. `delivery.json`, `execution-readiness.json` and terminal `progress.json` all say `BLOCKED_NOT_AN_EXECUTION_SEAL`. Their source hashes identify this delivery; byte equality is not scientific correctness. `git diff --check` exited 0 on tracked changes before report creation; the final check after report and completion-row creation also exited 0. No full fence-check tool or independent scientific review was run.

**Engineering concept:** the event pool contains more than one shared count. Proving that common-moment changes are explained does not prove that a separate SAP burst count is unchanged. Exact-record comparison caught that distinction before any fresh test.

## Execution boundary and unfinished work

No final execution seal can be issued under the current qualification. `execution-readiness.json` is a refusal receipt, not a seal. **Qualified detached science command: unavailable.** The source-level refusal must remain until Claude resolves the pre-seed rule gap and a new reviewed build passes qualification. No command is represented as ready to launch.

Still unfinished or unqualified: complete G2 choosing reproduction; explained-neighbour alarm-gate integration; full orchestration and parent aggregation; radius, era and product provenance; complete inference/verdict wiring; full-driver interruption/resume; runtime read-set closure; final-build seven-worker timing; measured complete-run wall-time range; execution seal.

**Seven-worker final-build wall-time range: NOT MEASURED.** No new raw timing run was made after the choosing stop. The 045d timing is inherited evidence only and is not reused as a measurement of this build. The five prepared wrappers for raw identity, full-context identity, plants, known windows and metrics were parsed but not executed here.

## Development and process disclosures

The first made-up check invocation failed because copying its module names also changed the pure inference import to a nonexistent `045f_inference`. That import was corrected to `045d_inference`, and the check then ran successfully. The missing module was an internal source import, not a missing installed package; no installation was attempted.

Two premature tool retrievals during the short same-trial diagnostic returned no output before terminal completion. They were unnecessary progress checks; no healthy logs were inspected. The terminal retrieval then obtained the refusal and independent recount. Full choosing jobs were waited on before their terminal logs were read. No process belonging to another job was stopped.

## What I did NOT check

No further G2 scoring after the refusal, fresh draws, confirmation seed, confirmation outcome, adoption, full raw-input verifier rerun, raw zero/plant replay on this build, known-window replay, full background alarm accounting, full-driver runtime qualification, full scientific population recount, seven-worker timing, complete execution read closure, independent review, full fence-check or usage-panel reading. Draft code is not a completed fix or qualified execution package.

## STOP SIGNS hit

- Amendment 2 item 1(a), retained by amendment 3, fails on the saved G2 SAP count. Scoring stopped there.
- Failed choosing qualification and the remaining unqualified driver prevent an execution seal and any seed access.

## QUEUE PROPOSALS

Node 1.6, existing Recipe K fresh-test build: retain BLOCKED. Claude should review the saved SAP-burst evidence and decide the exact pre-seed identity requirement. Do not ignore a count-only difference or expand the exception silently. Once resolved, complete the listed implementation and qualification on a reviewed build before any seed.

## IDEAS

None outside the brief.

## Disagreements with Claude

No decision was silently changed. The saved trial demonstrates a separate shared count not covered by the current amendments. Its disposition belongs to Claude before any seed, with Ahmed deciding any disagreement.

## Questions for Ahmed

None. The next review belongs to Claude; no new authorization is needed to inspect the delivered evidence.

## Usage

Predicted before work: 25 five-hour / 4 weekly points, cap 5 weekly. Actual NOT VERIFIED: the usage panel is unavailable in this session. No claim that a measured cap was reached. Start and completion rows are in `research/astra/USAGE.md`. Lesson: test every shared derived count under planting before treating exact untouched-record identity as qualified.

Next: Claude reviews the SAP-burst blocker to resolve the pre-seed rule gap; one review, usage cost unmeasured, requires Claude.

BLOCKED, G2 changes an untouched SAP burst count outside amendments 2 and 3; the driver remains unqualified and no seed or launch occurred.
