# 033 D2 cap and alarm budget, launch checkpoint

Model/effort: Codex; exact runtime model and effort independently unverified. Brief 033 specifies neither.

**Plain verdict: PARTIAL.** Core bench prepared for detached execution; no D2 scientific result yet. A14 nn1 exploration remains unimplemented. No claim that D2 passes any real-data gate.

**Branch:** `astra/033-d2-cap-budget`, unchanged. No git write commands, commits, pushes or merges. Existing `.codex_run.lock` preserved.

## Findings and completed work

1. **CONFIRMED, node 1.6:** The recorded D1 failure selects B as the D2 base. Evidence: brief 033's dated note and `research/stage3/rs040/D1-RESULT-2026-11-30.md`. No D1 script was imported, edited or rerun. Its source was read and copied into independent 033 files. Its progress file was read once to establish terminal state.
2. **CONFIRMED, producer tests only:** `033_checks.py` executed successfully. Tests cover missing/invalid radii, smallest usable radius, cap saturation, independent cap arithmetic, both alarm limits, lowest eligible threshold and fallback. The actual copied frozen detector was exercised with controlled scores at every ladder threshold, including its explicit-threshold override. Available usable caps: G2 391, G3 271. Existing FIX96 catalogue downloads were reused; no downloads performed.
3. **CONFIRMED, synthetic runtime:** `033_summary_check.py` ran the actual terminal summary with 12 requested synthetic draws and 10 eligible draws after two empty-span exclusions. Both recipes retained the same ten. Reintroducing an excluded draw was rejected by the actual summary. The synthetic no-gain recipe correctly failed rule (a). `033_checks.py` also rejected missing and duplicated score rows. Evidence under `data/astra/033/summary-check.json` and `checks.json`.
4. **Implemented, real execution NOT TESTED at this checkpoint:** `033_run.py` uses three workers with two Numba threads each, per-group replay checkpoints, per-phase markers, source hashes checked before each subprocess, and terminal failure state. It first replays historical B scores with the cap disabled, requiring the fixed 1,098/968 choosing counts, P 48.404 on possible planets, background 174/79 and old T156 R 34.207. T109 must reproduce 6/13. The separate threshold-7 raw background must also reproduce original events and preprocessing metadata before lower thresholds proceed.
5. **Implemented ordering:** Five separate untouched background runs, with no ladder shortcut. The complete table and timestamped choice are written to `chosen.json` before the fresh draw code can execute. Fresh seeds are 2026112401 and 2026112402. Both arms are injected in loaded flux before windows, masking and detrending. Eligible denominators come from saved records, not 2,000. The summary includes bins, duration bands, product/era/brightness splits, whole-star bootstrap intervals, new detections' holds and cap-removed crossing matches.

## Engineering point

Lowering the threshold changes the candidate list used by later vetoes. Filtering a saved low-threshold result is not assumed equivalent to a separate detector run. Each ladder rung therefore gets a full replay. A hash lock detects changed bytes; it does not prove that the scientific implementation is correct.

## What I did NOT check

- Full real-data identity, the ladder, chosen threshold, fresh recovery, T156 and T109 results are pending execution. Unit tests are not these gates.
- A14 one-neighbour windows and their extra QLP crossings/background events are not implemented or measured. The supervisor deliberately ends `core_complete`, not task complete.
- No independent review or independent scientific recount. Claude must recount before merge.
- No literature used or papers consulted. No new scientific mechanism claimed.
- Frozen source invariance is locked for the run; the eventual terminal hash comparison is pending. No production source edits were made.
- Broader pipeline tests and fence checker were not run. Data access is constrained by the copied guard.

## STOP SIGNS hit

No scientific stop sign encountered in the bounded tests. The 5-hour usage meter is approaching the brief's 90% stop, so the remaining exploration and final result review are deferred. Any failed mandatory identity makes the supervisor stop without proceeding to the ladder or new planet scores, as applicable.

## QUEUE PROPOSALS

None. Remaining A14 work belongs to this brief, node 1.6, rather than a new study.

## IDEAS

None.

## Disagreements with Claude

None. The D1 verdict stands. No setting was chosen from new planet outcomes.

## Questions for Ahmed

None.

## Usage

Predicted after instruction reads: 25 five-hour / 4 weekly points. First observed: 59% / 9%. Latest observed before final bookkeeping: 84% / 13%, approximately +25 / +4 rounded account-wide points. Initial instruction reads are excluded from that delta. Lesson: run the terminal summary itself with an excluded draw, rather than testing only a records helper.

## Resume

Use the same source bytes and branch. After terminal state, inspect `data/astra/033/progress.json` and the named failure log if any. Resume command: `D:\second-sun\.venv\Scripts\python.exe -I -B research/astra/scripts/033_run.py`. Do not rerun preparation scripts after source locking. Do not modify locked sources while the job runs. No healthy-job polling was performed.

Next: Claude reviews the terminal checkpoint and arranges completion of the missing A14 exploration plus independent recount; usage cost is unmeasured and requires a new usage allowance, not a scientific design decision.

## Launch receipt

Detached supervisor process created at 2026-11-30 03:05:17 +03:00, PID 13272. Expected finish allowance: 2026-12-01 15:05:17 +03:00 (unmeasured 36-hour estimate). No post-launch state or logs read. Process creation is confirmed; healthy execution and gate outcomes are not yet verified. Static check: 23 scripts and 12 private modules parsed; no D1 imports, new draws or threshold choice before launch. No running 032/032b progress marker found. Latest pre-launch meter: 87.0% five-hour / 14.0% weekly.
