Model/effort: runtime identity and effort unverified; brief requests Sol medium.

# 045e: Recipe K fresh test, amendment 2 qualification

Tree node 1.6. Prepared 4 December 2026 after the 19:54 Kuwait clock reading.

**Plain verdict:** BLOCKED. Found one remaining rule gap in both campaigns: planting can remove a previous common-moment contributor, leaving no planted-host event inside the neighbour's after window. Amendment 2 requires that witness, so the choosing replay correctly stops. No confirmation seed was drawn or opened. No confirmation run was launched. No execution seal or qualified detached science command is delivered.

**Branch:** `astra/045e-k-driver`, unchanged. No Git writes, commits, branch switches, merges or pushes. The existing runner lock was preserved. All machine outputs from this task are under `data/astra/045e/`. No access to the other Codex worktree was needed.

## Findings

1. **CONFIRMED, amendment 2 check implemented in the shared scoring path.** `045e_science.py` reuses the existing choosing/replay functions and replaces only the obsolete untouched-star gate. It compares every untouched event field. For a changed event, restoring only its old common-moment counts and rerunning the existing tier and acceptance code must reproduce the entire old untouched record. This tests whether any changed downstream values actually follow from common counts. Each changed neighbour must also have a primary event from the planted host's changed visit inside its exact common-moment window. The window is tested by the frozen `common_moment_n` function itself, including both signs, same sector/camera, distinct hosts and strict less-than boundary. Event additions/removals on untouched stars, other changed inputs and missing witnesses refuse scoring. This shared scorer also supplies the raw replay component; a complete operational confirmation driver is still absent.

2. **CONFIRMED, full choosing reproduction was attempted and stopped at the first unexplained difference in each campaign.** `045e_reproduce.py g2` and `g3` replay the clean saved choosing fixtures using the historical reduced-before context, both recipes and both signs. They do not skip the failed trial or continue scoring after it. Evidence: `choosing-reproduction-g2.json`, `choosing-reproduction-g3.json`, `explained-differences-g2.json`, `explained-differences-g3.json`, and the final `reproduce3-*` logs under 045e.

| Campaign | Completed trials | Completed B/K/sign comparisons | Recovery disagreements in completed trials | Explained neighbour differences saved | First unexplained differences before stop |
|---|---:|---:|---:|---:|---:|
| G2 | 0 | 0 | Not tested | 0 | 1 |
| G3 | 12 | 48 | 0 | 1 | 1 |

   The single explained G3 neighbour difference occurred under the flipped plant. Its per-recipe counts are flip/B = 1, flip/K = 1, real/B = 0, real/K = 0. These are two recipe entries for one changed neighbour event, not two distinct events. G2 has zero explained entries for each sign/recipe. Full private before/after records, changed fields, witness identities and B/K acceptance are retained. Counts beyond the first refusal are unknown because scoring stopped.

3. **CONFIRMED, the refusals arise from removed contributors.** `045e_diagnose.py` independently reconstructs the distinct-neighbour count with plain Python sets, without importing the scorer or pipeline. It reads the frozen window constant from source syntax. In G2 the saved count changes from 2 to 1; in G3 it changes from 1 to 0. In each case the only removed contributing host is the planted host, no new contributor enters, and no primary event from that host remains inside the after window. The reconstructed counts equal both saved `common_n` values. Neither first refusal changes B or K acceptance, but amendment 2 applies to count differences too. These are physically understandable changes which remain unexplained under the amendment's required after-witness rule. Evidence: `blocker-recount.json` and private `unexplained-identity-g2.json` / `unexplained-identity-g3.json`.

   This also explains why this gate stops earlier than 045d: its old gate compared identities, primary status, tiers and B/K acceptance, while this implementation checks `common_n` even when the final acceptance stays the same. I did not waive count-only differences or permit a removed-before event to satisfy the after-witness requirement.

4. **CONFIRMED, placebo recorded as NOT AVAILABLE.** The shared known-window wrapper and `execution-readiness.json` use amendment 2's explicit disposition. No placebo, shifted window or substitute threshold was invented. The known-window replay itself was not repeated in this task.

5. **CONFIRMED, made-up qualification passes within its stated scope.** `045e_checks.py` ran the inherited synthetic planner/inference and actual interrupted-child fixture using only the 045e output directory. It planned 4,400 attempts, reproduced paired interval [-100,100] and real-minus-flip gain interval [-200,200], matched the separate scalar calculation, terminated only its own fixture child, resumed it successfully, left the second resume unchanged, and refused corrupted completed output. A deliberately wrong recovery comparator turned its witness red. Separate amendment tests pass the explained-change and identical-no-plant fixtures, refuse three invalid cases including a removed contributor without an after witness, and test the strict window boundary and camera requirement. Removing the actual no-witness refusal makes the original removal fixture erroneously pass, demonstrating a red mutation. Evidence: `synthetic-checks.json` and `amendment-checks.json`. These are producer checks, not independent review or complete science-driver qualification.

6. **CONFIRMED, static delivery only.** `045e_delivery.py` parsed six new Python sources and compared all 12 frozen originals against their sealed byte hashes. It wrote `delivery.json`, `execution-readiness.json` and terminal `progress.json`, all explicitly `BLOCKED_NOT_AN_EXECUTION_SEAL`. Hash equality establishes unchanged bytes, not scientific correctness. Final `git diff --check` exited 0 for the tracked usage changes. That command does not check untracked additions; the new sources were parsed separately. No full project fence-check tool was run.

**Engineering concept:** a cross-star count can fall because an old event disappears. Checking only for a newly present event covers additions, but does not cover removals. This is a rule-definition issue before the seed, not evidence for or against K's scientific performance.

## Unfinished work and execution boundary

The explicit stop prevents successful complete choosing qualification. Full orchestration, parent-result aggregation, complete radius provenance, protected era/product reporting, inference/verdict integration, runtime read-set closure and final-driver seven-worker timing remain unfinished or unqualified. No final execution seal can honestly be issued. The private readiness file is a refusal receipt, not a candidate authorization.

No qualified detached confirmation command is available. The existing 045d entry point remains an unqualified development refusal. No launch command is represented as ready and no seed-generating code was added here. Claude's merge alone must not be treated as successful qualification while these receipts say blocked.

**Seven-worker final-build throughput and wall-time range: NOT MEASURED.** This task ran saved-event qualification, not a raw replay timing slice. The previous 045d measurement of 20.875 seconds for 27 visits is inherited evidence only, not a measurement of this build or a complete-run estimate. I stopped before another raw timing run because it cannot resolve the required identity refusal.

## Development corrections and process disclosures

The first implementation incorrectly restricted common-window witnesses using the recovery selection and planted sign. The common-moment pool actually includes both signs without that SNR selection. I corrected the check to use the frozen common-moment pool and reran the same choosing path; both refusals persisted even with that complete pool. Numeric field equality also accommodates integer/float representations and paired NaNs without permitting changed measured values. Failed development logs are retained, not counted as passing.

The saved failure records were initially shared between campaigns. I separated their output names and reran the same stopped fixtures to preserve each campaign's evidence and explained counts, without advancing past a refusal. The first independent diagnostic assumed a completed-prefix file existed; G2 had completed no trial, so it failed on the missing file. The diagnostic now handles an empty prefix. Reproduction now records a terminal stopped status even for that case.

One short session retrieval occurred before the sequential saved replay finished. A later single blocking retrieval obtained completion. This was an avoidable early progress check; no healthy logs were inspected during the wait. Detached reproductions were waited on before reading their terminal logs. The appended usage row initially had a CRLF whitespace error, corrected only on the new row before the final check.

## What I did NOT check

No complete choosing reproduction, raw zero-injection replay on this build, fresh raw plant run, complete background alarm accounting including explained neighbours, full driver interruption/resume, parent aggregation, complete radius provenance, protected result aggregation, final inference/verdict integration, complete read-set seal, final seven-worker timing or measured complete-run range. No repeat of the full raw-input verifier, known-window replay, fresh confirmation, seed access, independent scientific review, full fence-check tool or usage-panel reading. Missing work is not an adoption verdict or a failed fresh test of K.

## STOP SIGNS hit

- Amendment 2's after-window witness is absent at the first unexplained difference in each campaign. Scoring stops there.
- Missing complete qualification and read-set closure prevent the requested execution seal and qualified launch command.

## QUEUE PROPOSALS

Node 1.6, existing Recipe K fresh-test build: retain BLOCKED. Claude should review the saved removed-contributor evidence and decide how the pre-seed identity rule should treat removals. Do not silently accept them, ignore count-only changes, skip failed trials or draw a seed under the current qualification.

## IDEAS

None outside the brief.

## Disagreements with Claude

No lock or amendment was edited. The script demonstrates a case not covered by the amended witness condition. Resolving its wording belongs to Claude before any seed; no alternative rule was adopted here.

## Questions for Ahmed

None. No new human authorization is needed to inspect the evidence; the next rule review belongs to Claude.

## Usage

Predicted before work: 25 five-hour / 4 weekly points, cap 5 weekly, bounded 60 further tool calls. Actual NOT VERIFIED: the usage panel is unavailable. No claim that the measured cap was reached. Start and completion rows are in `research/astra/USAGE.md`. Lesson: causal checks for a shared event pool must consider both added and removed contributors before the execution seal.

Next: Claude reviews the removed-contributor evidence to resolve the pre-seed rule gap; one review, usage cost unmeasured, requires Claude.

BLOCKED, both campaigns stop under amendment 2 because a removed contributor leaves no after-window witness; complete qualification and the execution seal remain unavailable.
