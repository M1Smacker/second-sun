056e calibrated cuts, old to clock-window: native 53.443 to 53.443, flipped 13.336 to 13.336. Easy gate FAILED, 6/12 passed.

# 056e fair bench with clock windows (Codex, runtime model and effort not exposed, 13 Dec 2026 3:44 Kuwait)

**Plain verdict:** the added v1 clock windows did not change either DEV stock cut. The fixed easy gate failed, so weak plants and CHECK were not run.
**Branch:** astra/056e-fair-bench-clock-windows (no Git writes)

## Findings

1. **CONFIRMED, cuts unchanged:** under the same separate per-sign calibration and budget of 32, the native stock cut was 53.443 before and 53.443 after; the flipped cut was 13.336 before and 13.336 after. Evidence: `data/astra/056/calibration.json` and `data/astra/056/e/calibration.json`. This shows no measured change in these cut order statistics on DEV controls.

2. **CONFIRMED, easy gate failed:** 6 of 12 fixed easy trials passed at score 12 or higher. All 6 flipped trials passed; 0 of 6 native trials passed. Evidence: `data/astra/056/e/easy-checks.json` and `progress.json`. The frozen protocol therefore stopped before weak plants and CHECK.

3. **CONFIRMED, same run inputs:** the existing split, 378 DEV controls, six saved easy placements, and saved DEV plant geometries were reused. The added mask was selected from status-OK v1 clock rows for 498 of the 633 scoped hosts. New controls and outcomes were written under `data/astra/056/e/`; the earlier `data/astra/056/` outputs were read only.

4. **CONFIRMED, limits:** this is the scoped 047 stock comparison with the fixed automatic vetter, not the full production Tier 1 pipeline or official P. The windows were unioned into the common prepared arrays before either sign was inverted. The separate-arm calibration remains as specified in 056e.

5. **UNCERTAIN, why the cuts stayed identical:** the run did not record how many cadences the added windows removed for each file. Identical cuts show no change in the cut values, but do not prove the clock windows were inactive or scientifically ineffective. No post-gate diagnostic light pass was run.

6. **CONFIRMED, runner recovery history:** three harness faults occurred and are disclosed. The first path assertion expected the old output directory. The next continuation tried to read a control that did not exist. The following attempt processed all 378 DEV controls, then tried to read a calibration file that this new run had not created. Each failure and plan receipt is preserved under the private `e/` folder. The corrected continuation reused those 378 controls and recalculated calibration. The final run exited normally with state `unqualified`; no CHECK results exist.

7. **CONFIRMED, static source check:** the generated runner compiled with the project Python 3.12 interpreter, its saved source hash matches the run plan, its output assertion targets `056/e`, and its guard explicitly admits the v1 clock table as a metadata input. This checks the declared setup, not whether every clock window removed the intended cadence.

## What I did NOT check

- Weak-plant recovery, CHECK controls, CHECK plants, or either alarm gate.
- How many cadences the added windows removed, or a per-star mask-difference audit.
- Manual or pixel vetting, official Tier 1, official P, or performance beyond this scoped comparison.
- The 63 hosts outside the scoped comparison, known systems, G1, Fence B, or any private lead.
- Actual usage panel values. The runtime model and effort were not exposed.

## STOP SIGNS hit

- The easy gate failed, so the preregistered stop was followed. No weak plants or CHECK were run.
- Two pre-scoring runner failures are disclosed above and preserved under `data/astra/056/e/`. The final run used the corrected code and saved controls; no result was deleted or overwritten.
- No Git write, frozen production edit, fenced-light access, or external write occurred.

## QUEUE PROPOSALS

- BUILD, Tree node 1.3, T199: review this unchanged-cut and failed native easy-gate result before deciding whether to diagnose the clock-window application. Any follow-up should record per-file additional-mask cadence counts before it opens light, and should not continue to weak plants or CHECK without a newly authorized protocol.

## IDEAS

- Add a counts-only mask-difference receipt for each allowed design file. Cost: a small runner revision and one rerun of DEV controls. It would distinguish a window that removes no new cadences from one that removes cadences without changing the cut. This needs Claude's review and a new brief.

## Disagreements with Claude

None.

## Questions for Ahmed

None. The result is unqualified under the preregistered easy gate.

## Usage

Predicted 25% of the five-hour bar and up to 4 weekly points, bounded by 65 calls. Actual usage is NOT VERIFIED because the usage panel was unavailable. Lesson: a passing guard and completed controls are not enough; continuation state must also distinguish absent outputs from saved outputs before recalibration.

Next: Claude reviews the saved run and decides whether to issue a diagnostic brief, because unchanged cuts do not reveal how many new cadences the windows masked. Cost is a short review with no light processing. Claude must start any follow-up.

---

# Previous 056 report, fair bench without clock windows

## 056e preregistration, fair bench with v1 clock windows

**Change fixed before the run:** the only science change is to add `petrova_mask.windows(t, v1_clock)` for hosts whose v1 clock row has status `OK`, as a union with the existing mask. It is applied to the shared prepared cadence arrays before either sign is inverted. No event cut, threshold, timing, plant placement, split, calibration budget, or grader rule changes. The existing 056 split, the 378 DEV roster, six saved easy placements, and saved plant geometries are reused. New DEV controls are processed under the added mask, and native and flipped cuts are recalibrated separately with the unchanged budget of 32 per sign. All 12 easy trials must pass at score 12 or higher. Weak plants and CHECK run only if that gate passes.

**Output boundary:** all machine output is under `data/astra/056/e/`. The earlier `056/` run is read only. The isolated runner is a copy, with no frozen production files changed. Workload is one foreground process, two Numba threads, BELOW_NORMAL priority, 3 GiB free-memory floor. No concurrent worker is started.

**Predicted use:** 25% of five-hour usage and up to 4 weekly points, bounded by a 65-call cap. Actual usage will be marked NOT VERIFIED if the usage panel is unavailable.

**Run result:** pending.

# 056 fair two-dip bench, node 1.3, T199 part 1

Codex, runtime model and effort not independently exposed; prior handoff requested Sol medium. 13 Dec 2026, Kuwait. Current branch: astra/056c2-run-fair-bench. No Git writes, commits, branch switches, pushes or publication.

**Plain verdict:** the real easy-plant gate stopped the bench as designed. The old engine has no fair sensitivity or held-out alarm verdict from this run.

## Findings

1. **CONFIRMED, DEV calibration:** 378 saved DEV controls were reused without drawing a new split. The per-sign review budget was 32 vetted event items. The fixed calibration reproduced from the saved controls. Evidence: private outputs under data/astra/056/calibration.json and resume.json.

2. **CONFIRMED, real easy gate failed:** six selected DEV hosts each received one nominal SNR 20, three-hour plant in each sign, for 12 trials. Six passed the frozen stock score cut of 12, all six flipped-sign plants. None of the six native-sign plants received event credit, with matching score zero. Flipped-sign matching scores ranged from 16.94 to 21.88. The gate required all 12 to pass. Evidence: easy-checks.json and progress.json. No host identities or event details are reported.

3. **UNCERTAIN, cause of sign difference:** the result shows a large native versus flipped recovery difference, but does not identify whether the cause is the old engine, preprocessing, or the bench's sign path. The synthetic qualification recovered both signs, so it does not rule out a real-light asymmetry. This result must not be presented as a measured comparison of weak-plant sensitivity.

4. **CONFIRMED, protocol stop:** progress.json records unqualified at the easy sensitivity gate. The locked plan requires stopping there. No weak plants, CHECK controls, CHECK plants or signed alarm gates ran. There is no T199 verdict on the old engine and no official Tier 1 or P result.

5. **CONFIRMED, guarded continuation:** the earlier attempt had completed all 378 DEV controls and one native easy result before the duplicate-host TypeError. I added a guarded resume path to 056_bench.py. It required that exact failure state, all 378 saved controls and exactly one saved easy result, preserved started.json, reused the prior result, reproduced calibration, and completed the easy gate. The plan source pin was updated for the current bench script. The one-line original fix was independently compared with its prior pinned source; resume code was added only to preserve the existing run safely.

6. **UNCERTAIN, original plan hash provenance:** plan-change.json records the original started receipt hash, the updated plan hash and the changed source pin. Reconstructing the prior plan from the current file with the prior pin restored does not reproduce the original started hash, and the original raw plan bytes were not captured before text normalization. I cannot confirm the full plan's byte identity across the continuation. This is a review item before any further run.

7. **CONFIRMED, scope and preparation inherited from the sealed setup:** the frozen split contains 696 clean design hosts, 378 scoped DEV and 255 scoped CHECK hosts. The remaining 63 clean hosts were unavailable to this scoped comparison. The split hash remained unchanged. Synthetic qualification and the 15 grader checks were completed before the original run; they were not rerun during this continuation. Production filter files were not edited.

## What changed and why

The grader credits events only when the event itself matches planted truth and passes the fixed review cut. The original fair-run failure happened after all DEV controls and during the easy-result assembly. The continuation reused those controls instead of redrawing the split or rerunning light, while retaining the original failure receipt.

The real easy gate is a required sensitivity check. Its failure prevents using the calibrated thresholds to judge weak plants or the held CHECK slice. This makes the stop informative about the bench's real-light sign asymmetry, but insufficient to grade the two-dip engine.

Machine outputs and private results remain under data/astra/056. The benchmark used one BelowNormal process, NUMBA_NUM_THREADS=2, and enforced its 3 GiB free-memory floor. Twelve Python processes were present before launch; this run used one worker. The plan was changed at only its 056_bench.py source-pin entry, and its line endings were restored to CRLF.

## What I did NOT check

- Weak-plant recovery, post-processing weak SNR occupancy, CHECK outcomes, or either signed alarm gate. The protocol stopped before these stages.
- The cause of the native-sign miss, pixels, manual vetting, or independent scientific review.
- Full production Tier 1, official P, or whether the engine improves planet recovery at a fixed false-alarm rate.
- The 63 unavailable hosts, known-system light, G1, Fence B, K, keys, or any private lead details.
- Whether the original raw plan bytes match the starting hash. The mismatch is disclosed above.
- The usage panel. Actual model usage remains NOT VERIFIED.
- The 15 grader tests again during continuation. This run exercised the existing continuation path through the real easy gate.

## STOP SIGNS

- The real easy gate failed, so no weak or CHECK work was continued.
- Original plan-hash reconstruction did not match the preserved start receipt. Claude should review this provenance before authorizing any new run.
- No fenced light, frozen production file, key, outside service or live page was accessed.

## QUEUE PROPOSALS

BUILD, Tree node 1.3, T199: diagnose the native-sign easy-gate failure and plan-hash provenance before any rerun. Do not change thresholds or reinterpret this failed qualification.

## IDEAS

None.

## Disagreements with Claude

None.

## Questions for Ahmed

None. The next run should wait for Claude's provenance and root-cause review.

## Usage

Predicted 15% of the five-hour bar and 2% of the weekly bar. Actual NOT VERIFIED because the usage panel was unavailable. Lesson: synthetic two-sign recovery does not guarantee native-sign recovery on real light.

Next: Claude reviews the saved plan/hash history and traces the native-sign easy miss before writing a new brief. Cost is a short review, with no new light processing; Claude can start it.
