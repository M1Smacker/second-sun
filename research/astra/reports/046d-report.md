Runtime model and effort are not exposed for verification; brief requests Sol medium.

# 046d AI eye test, joint allocation, node 3.1

Codex, 5 Dec 2026, 2:24 am Kuwait. Clock read with Get-Date.

**Plain verdict:** Done: 100 practice and 600 scored items built with the authorized seed. No real answers scored. One inherited overview-display issue needs Claude's review before releasing the decks.

**Branch:** `astra/046d-ai-eye-decks`, retained throughout. No Git writes, commits, pushes, merges or branch switches. Runner lock preserved.

## Findings

1. **CONFIRMED: the scarce overlapping-pool regression fails on the old assembler and passes on the integrated joint allocator.** `046d_allocator_test.py 046c_draw` raised `ValueError: Insufficient constrained pool, no redraw`. The same test against `046d_draw` passed 50/50 practice and 300/300 scored, cap three, disjoint hosts and deterministic selection. It substitutes a fixed order for randomness in both actual chooser functions. The approved allocator also passed its 300 independent brute-force synthetic comparisons. It reserves A and B capacity together, preventing B choices from consuming host slots required by A. It provides feasible randomized allocations, not uniform sampling over every possible subset.

2. **CONFIRMED: one authorized new draw completed.** Seed is `5816737073490020240`, obtained from the first eight SHA256 bytes of the exact decision text, interpreted as unsigned big-endian. The text and byte convention are recorded in `research/astra/t194/DRAW-046d.json`. A durable attempt receipt was written before selection. No retired seed, retired selected item list, second attempt or outcome-based choice was used. The complete qualified pools and exclusion receipt were copied byte-for-byte from 046c; neither campaign was reconstructed again. All private writes are under `data/astra/046d/`.

3. **CONFIRMED: final membership and integrity checks passed their stated scope.** `046d_checks.py` independently reconstructs the selected-item membership from the qualified pools without importing the assembler. Practice has 50 A and 50 B across 34 hosts; scored has 300 A and 300 B across 218 hosts. Maximum combined items per host is three; host overlap is zero. Forbidden hosts are zero after the design/physical-identity/quarantine/T174 practice, scored and training exclusions. No selected item uses either authorized excluded QLP visit. All five period bins, both brightness groups, five products and all three eras are represented in each deck. Full counts by stratum and SHA256 of every item are in the draw receipt. Item pictures, truth linkage, private kept decisions and strata match the qualified source rows; private bytes, scripts and both copied pools match their receipts. This is producer verification, not independent review. Hashes establish byte identity, not scientific correctness.

4. **CONFIRMED: private key, practice answers and Petrova decisions are packaged and hashed.** `key.json`, `practice-answers.json` and `petrova-kept.json` are private; their contents and kept counts were not printed. Decisions preserve the qualified frozen-reference B-recipe decisions produced in 046b/046c, with no new tier calculation. This run verifies their linkage to the saved rows, not their scientific reconstruction. `git check-ignore` confirms the key is ignored. The draw status is `READY FOR MERGE SEAL`; Claude's later merge is required before Donnie sees the scored deck. This task did not create that merge seal.

5. **CONFIRMED: the answer checker and scoring tools passed made-up tests only.** `046d_public_check.py selftest`: complete synthetic answers accepted, ten malformed files refused. `046d_seal_checks.py`: simulated merge/answer linkage and eight refusal cases passed, with no Git writes. `046d_scoring.py selftest`: ties, 100 independent exhaustive weighted-threshold comparisons, whole-star PASS/FAIL and four malformed-input refusals passed. `046d_score_sealed.py selftest`: synthetic 600-item driver ran 10,000 whole-star resamples; unsealed input and repeat scoring refused. Readiness is mocked in that driver test, so it does not establish real Git integration. Accepted convention: reset the fake-budget cut in each whole-star resample, equal-tail 2.5 and 97.5 percentiles. The bootstrap seed is recorded in the draw. Actual no-answer readiness CLI returned `READY: NO`, as expected. `data/astra/046d/score.json` is absent. The made-up driver's result exists only in its clearly separate `scoring-fixture/private/` folder.

6. **CONFIRMED: inherited T174 overview truncation affects six items.** The initial audit refused its assumption that every shifted event centre must fit between overview day zero and 28. Inspection of `research/stage3/t174/panels.py` shows the overview always bins only the first 28 days of the supplied product; some products span longer. Two practice and four scored centres fall outside that overview. Every event centre is inside its nonempty close-up. The audit now verifies the actual close-up contract and records these overview omissions, rather than asserting a property the inherited renderer never guaranteed. No deck item, picture, quota, seed or scientific setting was changed. The final source-hash receipt was refreshed after this audit correction, with selected/private artifacts unchanged. `046d_preview.py` rendered the first three items of each deck; the six-panel-pair image was visually inspected without reading truth or tiers. It confirms an example whose close-up is available while its overview omits the event. Do not silently replace those items or redraw to hide this issue.

## Delivered files and commands

Private outputs: both decks, practice answers, key, Petrova decisions, copied qualification pools, two-file exclusion receipt, durable draw attempt, audit, preview and terminal progress under `data/astra/046d/`. Public draw receipt: `research/astra/t194/DRAW-046d.json`. Nine new scripts are under `research/astra/scripts/046d_*.py`; the approved 046c allocator is reused unchanged. Ten source-manifest files parse statically.

Run with `D:/second-sun/.venv/Scripts/python.exe -I -B` followed by:

- `research/astra/scripts/046d_allocator_test.py 046d_draw`
- `research/astra/scripts/046d_draw.py selftest` (never rerun `assemble`)
- `research/astra/scripts/046d_checks.py`
- `research/astra/scripts/046d_public_check.py selftest`
- `research/astra/scripts/046d_seal_checks.py`
- `research/astra/scripts/046d_scoring.py selftest`
- `research/astra/scripts/046d_score_sealed.py selftest`

Later, after the merge and committed Donnie answers, readiness uses `046d_public_check.py check --ref <answer-commit> --path <tracked-answer-path> --sha256 <committed-answer-hash>`. The later one-shot scoring driver accepts the same flags with mode `score` and writes only private `score.json`. Neither real-scoring command nor real answers were used here.

## What I did NOT check

No new raw-light reconstruction, injection, re-ranking, independent scientific review, all-card visual review, actual answer submission, real merge/answer-commit integration, full-project tests or fence-check tool execution. The inherited half-orbit secondary-eclipse convention and fixed 28-day overview remain limitations. No frozen source edits, downloads, external service access, browser use, live Eyes interaction or access to the other astra worktree occurred. Six existing Python processes were counted; assembly and tests were short serial tasks, with no new heavy pipeline worker.

## STOP SIGNS hit

The inherited overview assertion stopped the first producer audit. The selected decks were retained unchanged; the actual renderer contract was checked and the omitted-overview counts are disclosed above. No allocation failure, new seed, fence violation or science-rule change occurred. Readiness remains NO until Claude creates the seal and Donnie commits his complete answers.

## QUEUE PROPOSALS

FIX, node 3.1: Claude should review the fixed-28-day overview limitation before deck release. Six selected close-ups extend beyond that overview. Any remedy must preserve the selected items and be documented before Donnie sees them; this is not authorization to redraw. The initial failing audit, final omission counts and private preview are evidence.

## IDEAS

None beyond the in-scope display issue.

## Disagreements with Claude

None. The continuation decision and accepted bootstrap convention were followed.

## Questions for Ahmed

None.

## Usage

Predicted 15 five-hour / 2 weekly points, cap 3 weekly. Actual NOT VERIFIED: usage panel is not exposed. Lesson: scarce-capacity tests establish allocation feasibility; rendering assumptions need their own checks and must not be repaired by replacing inconvenient drawn items.

Next: Claude reviews the overview limitation and this delivery before sealing the draw for Donnie; review cost unmeasured, requires Claude.

DONE: requested decks, private decisions, draw receipt and tested tools are delivered; real scoring was not run.
