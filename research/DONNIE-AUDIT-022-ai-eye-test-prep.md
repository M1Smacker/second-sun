# Donnie audit 022 (Claude, 5 Dec 2026, 4:30 am): AI eye prep

Claude READ the report only (weekly 94%, paused by Ahmed). Numbers NOT re-derived by script; no Claude check of his scripts. Verdict: integrity and method strong, result underpowered (3 cards per class, 0 fakes at the cut), so it says nothing for or against the AI eye. Starved side is the fakes (3 eligible per held set).

---

Practice verdict: +1 planted crossings at 0 vs 0 false alarms, 95% whole-host interval [+0.0, +4.0]; no demonstrated held practice win. Official T194 is NOT TESTED.

# Second Sun Task 022 | Prepare the AI eye

## What happened
**CONFIRMED on the cleared practice subset.** With method `soft` frozen after development, the card scorer retained more plants: 2 vs 1 at the equal-or-fewer-fake operating point. There were 1 plants retained only by the eye and 0 retained only by the pipeline comparator. The 50 + 50 target was not met: 3 per class after the three-card host cap. Held cards came from 4 hosts; no held scores informed method choice. Recalibrated-cut 95% interval [+0.0, +4.0]; fixed-cut interval [+0.0, +3.0] (diagnostic). These are counts of injections that crossed the detector and entered the deck, not a new P measurement or number of planets discovered.

## Timeline (UTC)
- Dec 4 about 23:16–23:28: built and tested the practice scorer on generated light; four seeds, 2,160 generated, 2,044 renderable. Work records: `SYNTHETIC-CHECKPOINT.md` and summaries. No real light used before clearance.
- Dec 5 about 00:02–00:05: matched mailbox filename to Codex’s exclusions in the Task 022 addendum; 150 IDs, 148 passed a second identity/scene guard; hash-split 48 development/100 held before flux. Development diagnostics corrected roundoff in the first coordinate calculation; v4 revealed a renderer mismatch; no held access during diagnosis.
- About 00:13: launched v5 sequentially with a single Python worker. Both mailbox rules were read between pieces and held waited for a method lock. Timestamped stage boundaries and runtime outcomes in `v5-status.log` and `PRACTICE-PLAN.md`.
- 2026-12-05T00:15:06.315149+00:00: development scores saved. 2026-12-05T00:19:00.204664+00:00: held scores saved. Method file SHA-256 `98f67ea2e9a4d0b47b10bdcbe23a7717058657364927306cbc2e0aa237409627`.

## Procedure and reproducibility
1. `work/022/practice.py:18–44, 124–134`: roster and catalogue hashes, design membership, both Gaia IDs, spherical 500 arcsec catalogue exclusion and FITS path/size/TIC/sector/position checks. One worker on Ahmed’s PC. No unguarded neighbour FITS and no reference star outside the cleared practice roster. No downloads. Both keys, both exam decks, the 12 protected systems, and fenced light remained unopened. The script reads existing cleared hosts’ saved groups and vetted source code, not official test outcomes.
2. `work/022/practice.py:146–155, 216–239`: fixed-seed 3,000–6,000 ppm trapezoid bumps, 3 to 20 h, added to quality-loaded normalized flux **before** eclipse masking and detrending; search the same product family and both arms using frozen 033 source hashes and threshold 7, preserving the actual B tier function, product corroboration, catalogue timing, hold reasons and same-product dominance. Controls come from existing flipped crossings on cleared hosts, not arbitrary quiet windows. Reject a planted match if already present in untouched light. Only one candidate per injection, closest by time; inclusive half-duration match. Unplantable visits are not counted as completed attempts. Eligible visits are restricted because borrowed windows cannot authorize opening an off-roster reference.
3. `research/stage3/t174/light.py:34–52`, `research/stage3/t174/panels.py:15–74`: same anonymous flipped rendering for both labels, same eclipse widths and phase convention. `work/022/practice_summary.py:17–43`: score-blind hash sample, maximum three cards per host, balanced deck capped at 50 per class on the fixed greedy selection. `eye_score.py:30–95` compares robust local fits for a symmetric dip, ramps, steps and curvature; bad coverage abstains instead of inventing light. `synthetic_stress.py:17–51` implements depth and soft binary-period recurrence when repeat windows have data. `synthetic_soft.py:9–13` combines robust local significance and shape without top saturation. Rankings are not planet probabilities; a strictly increasing transform into 0–100 preserves these cuts before rounding. Do not use TIC, sector, tier, frame order, rank hashes or truth as features.
4. `practice_summary.py:44–78`, `eye_score.py:98–126`: highest-recall inclusive cut within the comparator’s fake count; ties are never split using identifiers. 10,000 host-cluster bootstrap resamples with fresh fake cap in each resample; also fixed-cut for sensitivity. Selection for development by margin and then lower bound only, after resolving the structural renderer bug. A public official score requires a separate one-shot seal.

| Development candidate | Cards | Eye / comparator plants | Eye / comparator fakes | Plant margin |
|---|---:|---:|---:|---:|
| depth | 6 | 3/3 | 0/0 | +0 |
| shape | 6 | 3/3 | 0/0 | +0 |
| soft | 6 | 3/3 | 0/0 | +0 |

Development inventory: `{"eligible fake": 3, "eligible plant": 8, "fail:ValueError: 195: Outside roster neighbour windows required": 3, "fail:ValueError: 204: Best preparation missing": 4, "matched": 8, "trial": 33}`.

Held inventory: `{"eligible fake": 3, "eligible plant": 26, "fail:ValueError: 195: Outside roster neighbour windows required": 9, "fail:ValueError: 201: No independently guarded own SPOC window": 10, "fail:ValueError: 204: Best preparation missing": 1, "matched": 26, "trial": 117}`.

Held subgroup counts (available plants / eye plants / comparator plants / available fakes / eye fakes / comparator fakes, all using the same global cut): {"duration 6 to 12 h": [3, 2, 1, 1, 0, 0], "duration over 12 h": [0, 0, 0, 1, 0, 0], "duration under 6 h": [0, 0, 0, 1, 0, 0], "period 13 to <22": [2, 2, 1, 0, 0, 0], "period 22 to <35": [0, 0, 0, 1, 0, 0], "period under 13": [1, 0, 0, 2, 0, 0], "product SPOC-SAP": [1, 0, 0, 3, 0, 0], "product TESS-SPOC": [2, 2, 1, 0, 0, 0]}.
 
## Where this does and does not count
- **CONFIRMED implementation fixes:** capped the top-score tie problem on synthetic tests without splitting ties by ID. Also fixed a local 900-point extent guard that silently rejected valid 20-hour cards (1,200 points); the synthetic 20-hour regression passed. V4 was excluded from the main comparison after establishing the widths mismatch; no held tuning.
- **UNCERTAIN comparison to the *exact* official B.** The frozen tier functions are real, but the local common-event context is restricted to this cleared split/campaign. Momentum dumps use the guarded same-target SPOC reference or none, not the legacy first SPOC star when off roster. These can change labels; this is explicitly an approximate B comparison, not a pass or a promotion. All-score post hoc comparison of methods on held data is prohibited. With a small sample, one host or one fake near the cutoff can move the margin substantially.
- **NOT TESTED discovery yield.** Expected genuine planets added unknown. This assesses triage only after a crossing and models no field occurrence, coverage, or candidate validation. No lead or planet claim. Cheapest falsification is an independent, frozen, larger practice comparison with non-identifying precomputed instrument context from the authorized custodian, followed by the official sealed T194 score. Do not touch the official data before the team’s gate.
- Private full truth, light arrays and measurements: `work/022/practice-v5-*-*.jsonl` and `work/022/practice-replay-v5/` only. Aggregate decision inputs: `PRACTICE-development-SUMMARY.json`, `METHOD-LOCK.json`, `PRACTICE-held-SUMMARY.json`. Never publish or commit the private arrays or roster.

## Basically
At the same or better false alarm count on our allowed practice cards, the eye kept 2 planted dips and the replayed Petrova comparator kept 1. That is no demonstrated held practice win, not a pass on the actual exam.
