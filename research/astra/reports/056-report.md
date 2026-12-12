Fair test verdict for the old 047 engine: NOT QUALIFIED. Native easy recovery was 0/6, so weak plants and CHECK were not run.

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
