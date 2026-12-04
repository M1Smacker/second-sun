Model/effort: runtime model and effort unverified; the brief requests Sol medium.

# 045g: Recipe K fresh test, driver and qualification checkpoint

Tree node 1.6. Prepared 4 December 2026 after the 20:46 Kuwait clock reading.

**Plain verdict: PARTIAL.** The three-count identity check is implemented. G3 completes all 354 eligible choosing trials with zero B or K recovery disagreements. At the single 30-minute state check, G2 had completed 74 of 732 trials with no reported refusal. Complete qualification is waiting for G2. No confirmation seed was created or opened, and no confirmation run was launched. No final execution seal or qualified launch command is available.

**Branch:** `astra/045g-k-driver`, unchanged. No Git writes, commit, switch, merge or push. The existing `.codex_run.lock` is untouched. All successful machine writes are under `data/astra/045g/`.

**Process disclosure:** several premature retrievals of an already-blocking terminal wait returned no output. They were unnecessary early checks under the no-polling rule. No healthy logs were inspected. A later state check was made after 30 minutes; it explains why this turn ends with the detached qualification chain still active, as AGENTS.md section 7 permits.

## Findings

1. **CONFIRMED, amendment 4 is implemented in the shared scorer.** `045g_science.py` restores all three old counts, reruns the existing flag, tier and B/K acceptance code, and requires the complete old untouched record. Each changed count is recounted before and after with the frozen function or its extracted count expression and exact pool/window. Only the planted host may change membership. Added/removed untouched events, another host changing contribution, a wrong saved count, or another changed input refuses scoring. The Stage 2 burst pool is the unchanged machine-input pool; its count cannot be excused merely because a trial changed a different event pool. No fourth count was added. Frozen originals were not edited.

2. **CONFIRMED for G3, incomplete for G2: full choosing reproduction.** Both campaign jobs were started, using both recipes and both signs. The completed G3 receipt reports 354 trials, 708 B comparisons and 708 K comparisons, zero disagreements, 140.312 seconds in the saved-event scoring section. It explains 87 neighbouring-event entries: 40 real-sign and 47 upside-down-sign common-count changes. Each appears for B and K separately; these are not additional distinct events. G3 has zero unexplained changes, zero changed SAP-count entries and zero changed Stage 2 burst-count entries. Evidence: `completed-g3-summary.json`, `choosing-reproduction-g3.json`, `explained-differences-g3.json` under 045g.

   G2's 20:45 checkpoint is 74 completed of 732 eligible, status running, no reported refusal. Its final disagreement and explained-field counts are **NOT TESTED to completion**. I did not read its healthy logs or judge its partial outcomes. The G3 elapsed time is not a measurement of raw seven-worker throughput.

3. **CONFIRMED, made-up causal checks.** `045g_amendment_checks.py` exercises exact no-plant identity, added and removed common/SAP contributions, both strict window boundaries, and six invalid fixtures, including corrupted values for each of the three counts and a foreign contributor. Mutating the actual executed changed-host guard lets an invalid neighbour through before the later record refusal, making its acceptance assertion red. This is an executed causal-check mutation, not a full scientific-driver mutation. Evidence: `amendment-checks.json`.

4. **CONFIRMED, made-up full orchestration and filesystem aggregation.** `045g_driver_checks.py` runs the actual `045g_run.run` stage controller with made-up science producers and explicit replacements for authorization and seed callbacks. It creates 4,400 attempt markers and 2,000 parent rows, kills only its own child before one marker, resumes while preserving completed markers, repeats a resume unchanged, and refuses a corrupted completed outcome. It reaches the actual collector and inference/verdict path. No seed is drawn and the fixture cannot establish adoption. Evidence: `driver-checks.json` and the private `driver-qualification/` tree. This qualifies orchestration with a made-up backend, not every real seven-worker stage.

5. **CONFIRMED within component scope, aggregation, alarm and inference wiring.** `045g_integration_checks.py` independently exercises the collector on 6,400 made-up rows, refuses an incorrect parent depth, carries a changed untouched neighbour into total, new and protected alarm counts, and checks an exact made-up 100-point gain with interval [100,100]. Missing product coverage withholds adoption. It also kills/resumes the production completion helper, verifies a second resume and rejects corrupted output. `045g_checks.py` separately passes its 4,400-slot planner, joint-host interval and scalar comparison, interrupted-child, comparator mutation and output-corruption checks. Evidence: `integration-checks.json`, `synthetic-checks.json`.

6. **Implemented, real integration still awaiting qualification.** `045g_run.py` and `045g_results.py` extend the preceding drafts with parent replay/reuse and collection; four-source radius input, match and cap receipts; era/product provenance; explicit protected SAP slices; full-campaign untouched-neighbour alarm ledgers on each plant sign; historical and attributed inference; the no-original-radius reporting split; and conservative verdict wiring. `045g_inference.py` adds that split without changing the estimator. The alarm ledgers retain actual neighbour changes and are consumed in the existing alarm gates, rather than silently dropping them. The new real-data radius receipts, full-context alarm ledgers, product mapping and final aggregation have **not yet completed bounded raw qualification**. These are not claimed fixed merely from the made-up tests.

7. **CONFIRMED, actual read-hook enforcement; full read-set closure NOT ESTABLISHED.** `045g_input_guard_checks.py` permits a listed input, refuses an unlisted project read and rejects a wrong byte hash. `045g_run.build_seal` adds the original sealed inputs, execution sources, current amendments, identity metadata and frozen dump-reference files. The queued bounded workers install that guard. Until those real paths pass, this is a candidate-manifest mechanism, not a closed, qualified execution seal. Evidence: `input-guard-checks.json`.

8. **CONFIRMED, placebo is NOT AVAILABLE under amendment 2.** The known-window wrapper explicitly records this. No placebo or replacement window was invented. Known-system replay on this build is queued, not completed.

9. **CONFIRMED, static and launch-boundary checks.** All 19 new Python sources parse, have no trailing whitespace or forbidden dash characters, and all 12 frozen originals match their sealed byte hashes. An actual `045g_run.py run` subprocess refuses before merge/seed handling. No `seed.bin` or `seed-journal.json` exists under 045g. Evidence: `execution-readiness.json`, `refused-launch.stderr.log`. Hash identity is not semantic correctness, runtime coverage or independent review.

**Engineering concept:** shared event counts can alter another star's final tier. A causal check must restore the counts and recompute downstream decisions, then an alarm ledger must retain the resulting neighbour changes. Accepting an explained change does not make its alarm disappear.

## Active background work and timing

The detached G2 reproduction remains active at hand-back. G3 is terminal and passed. `045g_qualify_all.py` waits for both terminal choosing results without polling. If either fails it stops. Otherwise it builds an incomplete candidate manifest and runs the bounded seven-worker raw identity test, both full-context zero checks, bounded raw plants with radius receipts, the known windows, the unlisted-read refusal and metadata timing projection. It stops on any failed stage and records terminal status in `qualification-progress.json`. Each heavy qualification start counts Python processes and checks CPU load; numerical threads are one per worker. No other job is stopped.

At the 20:45 checkpoint, 74 G2 trials had taken roughly half an hour. The initial 45-minute qualification-chain ETA was too short. `progress.json` now records an **UNCERTAIN four-to-eight-hour remaining preparation window**, computed from the clock at hand-back. This is a rough planning estimate, not a confidence interval or a seven-worker confirmation timing measurement. The coordinator's older initial ETA is superseded by that receipt until the bounded worker stage writes its own current progress.

**Final-build seven-worker throughput and complete-confirmation wall-time range: NOT MEASURED.** The queued `045g_metrics.py` can produce a bounded raw-work projection after its measurement; it explicitly excludes context scoring, inference and other overhead. It must not be presented as a measured full-run range. No inherited 045d timing is relabelled as this build's measurement.

The producer continuation command after this chain reaches a terminal state is:

```powershell
& D:\second-sun\.venv\Scripts\python.exe -I -B research/astra/scripts/045g_delivery.py
```

That command inventories evidence and writes a PARTIAL delivery receipt. It does not complete the missing qualification or authorize a seed. Do not use it to inspect healthy intermediate G2 outputs.

## Execution boundary

`execution-readiness.json` explicitly says `PARTIAL_QUALIFICATION_IN_FLIGHT_NOT_AN_EXECUTION_SEAL`. The source-level execution refusal remains. No final execution-seal file is issued and **no qualified detached confirmation command is available**. Supplying a command as ready would misstate the missing qualification. The queued qualification job is not the confirmation job.

## Development failures and exclusions

- Windows refused the initial PowerShell script file because script execution is disabled. No policy was changed. The Python coordinator replaced it; the `.ps1` file now contains comments pointing to that coordinator.
- Making the small transaction fixture repeatable initially produced a Path/string grouping error after launching its own child. That child completed naturally; the expression was corrected and subsequent fixtures passed.
- The first full-driver fixture resumed its files but failed because `U.load` reloaded the inference module, undoing the fixture's host-weight callback. The fixture now intercepts that explicit load. The subsequent full fixture passed. The failed attempt created no seed or random coordinates.
- The known-window, radius, raw-plant and guarded replay wrappers are prepared. Their mere presence and parsing do not count as runtime results. No completed raw result is claimed here.

## What I did NOT check

Complete G2 choosing reproduction; final G2 explained/unexplained counts; this build's seven-worker raw replay, full-context zero identity, radius provenance, product mapping, real alarm-ledger reconciliation and known-window replay; every production worker stage and runtime read path; choosing/confirmation denominator-difference reporting; final execution authorization and its reviewed root of trust; final timing range; independent scientific review; full fence-check tool; confirmation seed, fresh outcome or adoption; usage-panel readings.

## STOP SIGNS hit

No new scientific stop was established in the completed G3 reproduction. Incomplete G2 and downstream qualification prevent an execution seal. Any later unexplained identity difference or guard failure must stop the queued chain and remain evidence, not be skipped or waived.

## QUEUE PROPOSALS

Node 1.6, retain this existing driver task as PARTIAL until the detached chain terminates and its results are assessed. Finish the remaining reporting, real integration/read closure, reviewed execution authorization and seal before any seed. This is the same K recipe, not a new candidate or tuned setting.

## IDEAS

None outside the brief.

## Disagreements with Claude

None. No lock, amendment, frozen source, threshold or scientific verdict was edited.

## Questions for Ahmed

None. The remaining work is machine qualification and implementation, not a missing human decision in this task.

## Usage

Predicted before work: 25 five-hour / 4 weekly points, cap 5 weekly, bounded 60 further tool calls. Actual NOT VERIFIED: no usage panel is exposed in this session. I cannot claim compliance from a measured bar. Repeated empty wait retrievals wasted calls; the call estimate was not a reliable measured budget. Lesson: G3's saved-event throughput badly understates G2's context-scoring cost, and long qualification should be handed back with an explicit pending state and corrected ETA.

Next: resume 045g after the detached qualification chain terminates, to assess its receipts and complete the execution boundary; usage unmeasured, Codex can continue.

PARTIAL, G2 choosing reproduction and downstream raw qualification remain in flight; no execution seal, confirmation seed or launch.
