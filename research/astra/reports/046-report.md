# 046 AI eye test, node 3.1

Runtime model and effort are not exposed for verification; brief requests Sol medium.
Codex, 4 Dec 2026, 6:24 pm Kuwait (Get-Date checked).

**Plain verdict:** found a blocker: this worktree has no shared data link. Neither deck was built. Scoring preparation passed synthetic tests only.
**Branch:** astra/046-ai-eye-decks, existing branch retained, zero Git writes or commits by Codex. The pre-existing runner lock was left alone.

## Findings

1. **CONFIRMED, input availability blocks the draw.** `046_preflight.py` returned READY: NO. Six checks returned NO: shared data link, T174 key, T174 directory, G2 raw directory, G3 raw directory, and the prior bench visit metadata. The local `data/` is an ordinary directory containing `rs037`, not a link to shared data. The explicitly writable physical `D:/second-sun/data/astra/046/` exists and contained runner logs, not deck inputs. Only its immediate filenames were inspected. No other checkout was opened to obtain missing inputs.
2. **CONFIRMED, bounded scoring preparation works on made-up items.** `046_scoring.py selftest` printed: `PASS: ties; 100 weighted exhaustive comparisons; whole-star PASS and FAIL; four malformed inputs refused`. A separate exhaustive threshold enumeration checked weighted fake budgets against the production threshold routine. Tied fake scores are excluded together when including them would exceed Petrova's budget. Star clusters carry all their items through each of 10,000 resamples. The paired synthetic example must give interval [10, 10], which would fail if its A and B items were independently resampled.
3. **CONFIRMED, no real scoring entry point is enabled.** The scorer CLI accepts only `selftest`; it opens no key or answer file. The core includes a curve, margins at the global cut by each requested stratum, and private item-code lists for disagreements in both directions. Static AST parsing passed for both new scripts. This is producer verification, not independent review or scientific qualification.
4. **NOT TESTED, deck guards and frozen decisions.** No selected items exist. Fence A/B, aliases, scene quarantine and T174 exclusion have therefore NOT been certified for a deck. No raw light was decoded, no injection or detector run occurred, and no frozen tier decision was collected. T174's existing candidate export selects held events with one reason; it cannot supply the requested all-tier pool unchanged. No pipeline or historical runner was imported.

## Delivery and counts

| Output | State |
|---|---|
| Practice, requested 50 A and 50 B | 0 built |
| Scored, requested 300 A and 300 B | 0 built |
| Counts per period, brightness, product, era | Unavailable, no draw |
| Key and sealed Petrova decisions | Not created |
| Draw seed, bootstrap seed and item hashes | Not drawn or created |
| T174 card builder adaptation | Not implemented without source inputs |
| Seal and committed-answer yes/no verifier | Not implemented; preflight is only an availability check |
| Real score | Never computed |

Code:

- `research/astra/scripts/046_scoring.py`, SHA256 `b34fd5e9d0e97ff3606e25739b94f4da46b4af798c0cdc9b56355b0f9307300c`
- `research/astra/scripts/046_preflight.py`, SHA256 `8ea26db628da0b8bda0188c413658c0ee833b54f6aac74f34341778ff80d4f0d`

Private machine outputs, exclusively inside the authorized physical task directory:

- `D:/second-sun/data/astra/046/preflight.json`
- `D:/second-sun/data/astra/046/source-hashes.json`

The brief's `data/t194/key.json` destination conflicts with this run's explicit data-only-under-046 instruction. No key was written there. A continuation should keep all private T194 artifacts under the authorized task directory, unless Ahmed changes that instruction.

Reproduction from this worktree:

```powershell
& D:/second-sun/.venv/Scripts/python.exe -I -B research/astra/scripts/046_scoring.py selftest
& D:/second-sun/.venv/Scripts/python.exe -I -B research/astra/scripts/046_preflight.py
```

The second command is expected to exit 2 while these inputs remain absent. Both use the required project interpreter, with bytecode writes disabled. These are small serial checks; no background job was launched.

## What I did NOT check

No deck rendering, real candidate completeness, source provenance, per-star cap, practice/scored star disjointness, stratum coverage, photometric direction, frozen 1.0.0 equivalence, real answer integrity or merge seal was verified. No downloads, web research, publication or external writes occurred. Source hashes identify bytes, not correctness. No full-project tests or independent review ran.

## STOP SIGNS hit

- Required shared data is inaccessible through this worktree's approved data path. Creating a data link or reaching into another checkout was not authorized, so that line stopped before any draw.
- Bootstrap convention for review before a future draw: the prepared core recalibrates the fake-budget cut in each star resample and uses the equal-tail percentile interval on count margins. The rules specify whole-star resampling but do not explicitly choose between recalibrated and fixed-cut intervals. This convention needs Claude's review before the code becomes a sealed scoring driver. No outcome was used to choose it.

## QUEUE PROPOSALS

None. The missing input provisioning belongs to this existing node 3.1 task.

## IDEAS

None.

## Disagreements with Claude

None. The worktree provisioning and key destination need reconciliation, not a scientific verdict change.

## Questions for Ahmed

None. Claude can provision approved access and review the prepared scorer without asking Ahmed to transfer data.

## Usage

Predicted 20 five-hour points / 3 weekly points, cap 4 weekly. Actual NOT VERIFIED: no usage panel is available in this runtime. Lesson: check a new worktree's shared data linkage before adapting science runners. No claim that the cap was measured.

Next: Claude provisions approved shared data access for this worktree so deck construction can resume; brief review and setup cost, no numerical usage estimate verified.

PARTIAL: synthetic scoring preparation delivered; missing shared inputs prevent decks, guard certification and seal preparation.
