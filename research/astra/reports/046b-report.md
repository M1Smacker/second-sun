Runtime model and effort are not exposed for verification; brief requests Sol medium.

# 046b AI eye test, node 3.1

Codex, 2026-12-04T21:09:41+03:00 (Kuwait local clock, Get-Date checked).

**Plain verdict:** preparation advanced, but the decks are not finished. Full pool qualification was launched in the background. No draw, key, sealed decisions file or real score exists yet.

**Branch:** astra/046b-ai-eye-decks, retained throughout. No Git writes or commits by Codex. The runner lock was left alone.

## Findings

1. **CONFIRMED, the prior availability blocker is fixed.** `046_preflight.py` now writes exclusively to `data/astra/046b/preflight.json`. All six input checks returned yes and READY: yes. No junction or other checkout was modified.
2. **CONFIRMED, metadata exclusions leave 537 candidate hosts.** `046b_sources.py` independently uses the physical identity assessor and scene quarantine to recover the 696 clean hosts. The T174 key excludes its 140 practice/scored hosts. Matching deterministic training item codes to candidate metadata, solely for exclusion, adds 20 hosts. The combined 160 T174 hosts overlap the clean population in 159 hosts. No key contents or star identifiers were printed or copied to tracked files. Evidence: `source-inventory.json`. This certifies the inventory population, not a nonexistent final deck.
3. **CONFIRMED, an all-tier source inventory exists.** `046b_inventory.py` found 5,515 possible planted detector events and 5,016 upside-down background events with detector strength at least 7. It refused 54 planted matches near pre-existing same-product detector events. No tier or held reason was used to choose these candidates. These are event records, not independent planets or completed cards. Duplicate products, unusable pictures and final merged event identity still need qualification. The separate cap-three upper bounds are 577 A and 970 B; these do not prove that a joint practice/scored draw is feasible.
4. **CONFIRMED, bounded raw reconstruction works on four items.** Two G2 unplanted items and one G3 planted plus one G3 unplanted item reproduced from raw light, with no refusals. Frozen relocated copies load the light, plant bumps before windows/masking/detrending, search the flipped light again, and require the archived centre within 0.02 days, duration within 0.01 hours, and strength within 1 percent. T174's panel maker renders the flipped prepared light; binary period is added to its existing shifted-time schema. Files: `qualified-g2-smoke.json`, `qualified-g3-smoke.json`, and private G3 probe logs. This is producer verification on four items, not independent review or whole-pool qualification. The final primary-product condition on stored kept decisions was added after these probes and awaits the full run.
5. **CONFIRMED, synthetic draw and scoring preparation pass their stated checks.** `046b_draw.py selftest` verifies 100 practice and 600 scored items, 50/50 and 300/300 classes, a combined three-item host cap, practice/scored host separation, practice-only answers, deterministic selection, every item hash, and refusal of a short pool or an extra truth field. `046b_public_check.py selftest` accepts complete made-up answers and refuses six malformed cases, including duplicate JSON keys. `046_scoring.py selftest` passes ties, 100 weighted exhaustive threshold comparisons, whole-star PASS and FAIL examples, and four malformed inputs. No real answers or key were scored.
6. **CONFIRMED, static parsing passed for 10 preparation scripts.** Hashes are in `data/astra/046b/source-hashes.json`. Hashes identify bytes, not scientific correctness. The read-only readiness CLI returns READY: NO without seal/answer arguments. Its real Git merge, ancestor and hash verification path has not been exercised against a completed draw.

## Source counts by period bin

These are unqualified event counts, not deck counts. Periods use days.

| Bin | A possible planted | B upside-down |
|---|---:|---:|
| below 10 | 1,575 | 1,510 |
| 10 to below 14 | 1,492 | 1,150 |
| 14 to below 20 | 1,142 | 1,251 |
| 20 to below 27.4 | 405 | 405 |
| 27.4 and above | 901 | 700 |

Final deck counts by period, brightness, product and era are unavailable until the draw. No final item hashes or draw/bootstrap seeds have been created.

## Background handoff

`046b_job.py` was launched at 2026-12-04 21:07:28 Kuwait, supervisor PID 3400. Ten Python processes were counted immediately beforehand. The supervisor runs one campaign worker at a time with two Numba threads, below the three-worker limit when other jobs exist. All caches, temporary files, source copies, progress and logs stay under `data/astra/046b/`.

The registered scheduling allowance is 24 hours from actual supervisor startup, approximately 5 Dec 21:07 Kuwait. **UNCERTAIN:** this is not a measured full-pool duration. `progress.json` records the exact expected timestamp and estimate label. No healthy background logs or progress were polled after launch. Process survival and completion are not certified by the launch result.

The job qualifies both full pools and stops. It deliberately does not write a tracked draw after this turn, because the runner commits the worktree when this turn finishes. A continuation must inspect its terminal result before running assembly and producing the actual reviewable draw.

Commands from this worktree, using the required interpreter:

```powershell
# After the detached job has ended, inspect progress.json and the two qualification results.
# Assembly refuses until both full campaign outputs are complete.
& D:/second-sun/.venv/Scripts/python.exe -I -B research/astra/scripts/046b_draw.py assemble
# Synthetic checks, no key or real answers:
& D:/second-sun/.venv/Scripts/python.exe -I -B research/astra/scripts/046b_draw.py selftest
& D:/second-sun/.venv/Scripts/python.exe -I -B research/astra/scripts/046b_public_check.py selftest
& D:/second-sun/.venv/Scripts/python.exe -I -B research/astra/scripts/046_scoring.py selftest
```

Do not start a second job or rerun the supervisor while this job may be active. A failed preparation needs diagnosis, not another draw seed.

## Delivery and remaining work

| Requested output | State |
|---|---|
| 100 practice items and shown answers | Builder passes synthetic checks; real deck absent |
| 600 scored items | Builder passes synthetic checks; real deck absent |
| Private key and Petrova decisions | Not yet assembled |
| Draw seed, bootstrap seed, counts and hashes | Assembly implementation delivered; real draw absent |
| Seal and committed-answer yes/no checker | Delivered; real seal integration NOT TESTED |
| Scoring script, made-up tests only | Existing 046 core rerun successfully; no real-scoring CLI |
| Final guard, rendering and integrity audit | Pending completed pools and draw |

The rules' destination is overridden by 046b: the future key is `data/astra/046b/key.json`, and the future sealed tier decisions are `data/astra/046b/petrova-kept.json`. The rules file was not changed. The future tracked draw path is `research/astra/t194/DRAW-046b.json`.

The engineering distinction is between an available archive and a reproducible card: an archived detector row alone cannot establish that the displayed light matches it. The preparation therefore reconstructs the light before accepting a card.

## What I did NOT check

No full-pool completion, final draw, final per-host cap or star separation, final stratum coverage, final card visual inspection, baseline full-context zero-injection identity, or independent review was completed. No scientific search verdict is reported. No full-project tests, fence-check tool, downloads, browser work, live Eyes access, publication, push or merge occurred. Complete Git seal integration and one-attempt scoring enforcement remain unqualified. T174's half-orbit secondary eclipse drawing convention is inherited; eccentric secondary timing remains a known display limitation.

## STOP SIGNS hit

No fenced light was opened. No frozen source was edited. The incomplete full preparation prevents calling the decks ready or authorizing scoring. The prior report's bootstrap convention remains explicit: recalibrate the fake-budget threshold within each whole-star resample and use the equal-tail percentile interval. Claude must review that convention before a real scoring driver is sealed. No outcome was used to choose it.

## QUEUE PROPOSALS

None. Remaining work belongs to this existing node 3.1 brief.

## IDEAS

None.

## Disagreements with Claude

None.

## Questions for Ahmed

None.

## Usage

Predicted 20 five-hour points / 3 weekly points, cap 4 weekly. Actual NOT VERIFIED: this runtime exposes no usage panel. No claim that the cap was measured. Lesson: exclude training exposure as well as scored exposure, and qualify the complete archived-to-card path before sealing a draw.

Next: Claude resumes this brief after the preparation job ends, so the real decks can be completed; continuation usage cost remains unmeasured.

PARTIAL: qualified inventory, bounded raw probes and synthetic preparation delivered; full pool qualification was launched, but real decks and their seal remain unfinished.
