# 056b Fix the crash and finish the fair two-dip bench (Codex, model and effort unverified, 13 Dec 2026 00:51 Kuwait)

**Plain verdict:** The fair test has not yet said whether the old 047 engine recovers plants, because its run crashed before the easy-plant qualification completed.
**Branch:** astra/056b3-fix-crash-and-finish (uncommitted worktree changes)

## Findings

1. The crash cause is CONFIRMED. `056_bench.py` passed `host` directly to `dict()` and also expanded `credit`, which already contains `host`. The repair now merges the credit dictionary first, then sets the row's host, sign, and matching score. The production diff is one line:

   ```diff
   - easy.append(dict(host=t,sign=s,matching_score=actual,**credit))
   + easy.append({**credit,'host':t,'sign':s,'matching_score':actual})
   ```

   Old source SHA256: `328b9c6eb6b28abf4ce43ced4324fb2b5dea3a258a6e60dc46a7ea6dbe5a3062`. New source SHA256: `8327eb12d80b878becb564fc254f3daae34e6485dc59aa6a3e5a4b077d3b3578`. The only change to the benchmark source is that line.

2. The regression check is CONFIRMED. `regression_056b_easy_row.py` extracts and executes the actual `easy.append` expression from the benchmark. The original expression is also exercised as a mutation and raises the duplicate-host `TypeError`. Run with the approved venv Python: `2 tests`, `OK`. An initial version of this check selected an earlier error-row append and failed; I corrected the selector to target the `matching_score` row, then reran successfully.

3. The plan source pin changes. Existing plan SHA256: `66343bc43ecd9fe93219adcae25d1b5326fff74f8382a0d6747a25ff091a207f`. Candidate hash if only the `056_bench.py` source pin is replaced: `14b6e94ba23be56e73fe6a29932b8ecedfa331ad09319b0d1a91348ad256781e`. This candidate was calculated in memory only, not written or resealed. The split hash remains the existing `1ec2184c0faa15a9de7b5ce894841a19510ea97aed07f39a783b021ebd8866d1`.

4. Continuing the run is BLOCKED by the requested data boundary. The current bench, test output, prepare, and lock scripts hard-code `data/astra/056/`. The user authorized new data only under `data/astra/056b/`. No output override exists. Changing the output path would change the pinned run code and require a new plan and runner. I did not run the bench, reuse its DEV control files, open CHECK, or write anything under `data/astra/056/`.

## What I did NOT check

- No calibration, easy-plant qualification, weak-plant scoring, CHECK pass, or signed alarm gates were run during this task.
- I did not verify DEV control artifacts host by host for reuse because the sealed runner cannot write within the authorized output directory.
- No conclusion about detection performance or alarm rates follows from this repair.
- The usage panel was unavailable, so actual usage is not verified.

## STOP SIGNS hit

- Output path mismatch: the brief's existing runner writes under `data/astra/056/`, outside this task's narrower `data/astra/056b/` authorization. A safe continuation needs Claude to provide a compatible harness and sealed plan targeting `056b`.

## QUEUE PROPOSALS

- FIX, node 1.3: file the duplicate keyword crash and one-line merge-order repair. The regression script is at `research/astra/scripts/regression_056b_easy_row.py`.

## IDEAS

- None.

## Disagreements with Claude

- None. The output restriction came from Ahmed's task instruction and blocks the run as currently written.

## Questions for Ahmed

- None. A Claude-prepared runner and sealed plan targeting `data/astra/056b/` are needed to resume the science run.

## Usage

- Predicted: 10% of the five-hour bar and 1% of the weekly bar, capped at 2% weekly.
- Actual: NOT VERIFIED, usage panel unavailable.
- Lesson: check the runner's effective output paths against the task's explicit directory boundary before resuming a sealed run.

Next: Claude should prepare an output-compatible runner and sealed plan for `data/astra/056b/`, then resume the unchanged split. No further data run can start from this branch under the current path constraint.
