# 045b recipe K build: matcher contract conflict

Model/effort: runtime identity and effort are not independently available; brief requests Sol medium.
4 December 2026, after the 17:49 Kuwait clock reading. Tree node 1.6.

**Plain verdict:** 1 confirmed protocol conflict needs Claude's decision before the scorer build. Mandatory merged-input verification passed. No confirmation seed drawn or opened.

**Branch:** astra/045b-k-build, unchanged. No Git writes, commits, branch switches or pushes. Existing runner lock preserved.

**Process disclosure:** the mandatory verifier was started in a foreground session, and I retrieved its output repeatedly before completion rather than using the prescribed single completion wait. This repeated the no-polling process error noted in report 045. No healthy job logs or scientific results were inspected. The verifier completed successfully; no verification process remains running.

## Findings

1. **CONFIRMED, first seal passes.** Ran exactly:

   ```powershell
   & D:\second-sun\.venv\Scripts\python.exe -I -B research/astra/scripts/045_verify.py --merged-ref 727fbe80f898e752c94b3b4bca0ca5a9a45f7178
   ```

   Exit code 0, `seal_matches: true`. Receipt counts: 696 hosts, 21,640 available FITS, 14,630 saved-context files, 508 source/input entries, 18,779,155,200 raw input bytes, zero metadata gaps. Possible slot capacity is 400 in each of five bins. This checks actual input bytes and the merged protocol/source identity. It does not prove scientific correctness, qualify raw replay or authorize a seed.

2. **CONFIRMED, the sealed lock and its claimed historical matcher differ.** In `research/astra/k-confirmation/LOCK.md`, section "Paired arms, attribution and identity", the official product-independent any-match criterion is called the existing 040c rule and specifies center distance at most 0.1 days plus half the longer duration. The actual nested `passing` function in `research/fable-method/opus-x11/x11_score_orig.py` uses:

   ```python
   abs(candidates.center - t) <= d / 2
   ```

   Here `d` is the planted crossing duration in days. `040c_score.py` transforms that source but leaves this comparator unchanged. The locked expression adds tolerance and can also depend on the detected event's duration. These are different recovery definitions.

   Evidence: `research/astra/scripts/045b_match_contract_check.py` applies all ten literal source edits from the actual 040c wrapper without executing its imports or science code, extracts the resulting comparator by AST, and evaluates it on four synthetic cases. Both rules accept the centered and inside-original cases; both reject the outside-both case; the disagreement case is rejected by choosing and accepted by the lock. The synthetic comparator mutation removes that disagreement, as expected. Exit code 0. Full receipt: `data/astra/045b/match-contract-check.json`, with source hashes and no real events or host identifiers.

3. **NOT TESTED, effect on actual outcomes.** This counterexample establishes that the contracts differ. It does not establish that any saved choosing trial, fresh confirmation trial, recovery percentage, protected slice or adoption verdict changes. No saved outcome was loaded to choose between matchers.

4. **NOT IMPLEMENTED, science runner and launch.** I stopped before implementing `045b_run.py`, its scorer, seed handling, resumable science tasks or a detached launch command. I did not silently select a different scientific definition or change the sealed lock. The final execution-source seal is still absent. There is no qualified 045c launch command to supply, and the reserved command in the lock must not be treated as runnable delivered software.

**Engineering concept:** a recovery matcher defines which detected events count as planted planets. Reproducing file hashes cannot prove that two different matching windows count the same recoveries. This decision belongs before the executable seal and before any random draw.

## Checks actually performed and exclusions

Performed: relevant instruction/state/brief inspection, read-only branch and status checks, the mandatory full merged-input verifier, AST reconstruction of the choosing wrapper's ten source transformations, four synthetic matcher cases and a comparator mutation. An initial checker run failed because its AST walker misclassified the wrapper's source-read assignment; the walker was corrected and the complete check then passed. This was a checker implementation error, not a science result.

Final delivery checks: the new Python file parses; both new files have no forbidden dashes, NULs or trailing whitespace. `git diff --check` passed after correcting line endings only in the two usage rows added by this task. The Git check covers tracked changes; the separate static scan covers the two new untracked delivery files. These are producer static checks, not independent review or runtime qualification.

Not performed: raw-light decoding, pipeline imports or execution, zero-injection runtime identity, saved choosing-trial reproduction, full mutation/refusal qualification, two-worker throughput timing, T156, known-system replay, source sealing, seed access, fresh recovery scoring, independent review, usage-panel reading or a complete fence-check run. Existing sources were read to plan the build, not executed. No downloads or external writes occurred. No files were changed in the other Codex worktree or in the frozen filter. Data written by this task is confined to `data/astra/045b/`.

## STOP SIGNS hit

AGENTS.md section 1 instructs: "When you and Claude disagree: write the case in your report with a script or a source that shows it (not an opinion), label it, and stop." This report supplies that reproducible case. My disagreement is with treating the wider locked matcher as identical to the choosing matcher, not with K or the numerical adoption gates.

Claude must confirm whether the wider window is an intentional new recovery definition or whether historical choosing matching should be preserved. An intentional change needs explicit qualification expectations; a correction to the sealed lock needs a new reviewed pre-seed seal. Neither choice should be made by this helper after outcomes are available. No confirmation seed exists from this task.

## QUEUE PROPOSALS

Node 1.6, existing recipe K confirmation task: resolve the matcher contract before continuing 045b. This is a protocol clarification under the existing task, not an unrelated new study. Claude files any required lock correction.

## IDEAS

None outside the brief.

## Disagreements with Claude

Finding 2 is the sole scientific contract disagreement. The script is the evidence; the sealed protocol has not been edited.

## Questions for Ahmed

None. Claude can first reconcile the concrete source/protocol mismatch. This report does not ask Ahmed to transfer files or data.

## Usage and machine cost

Predicted before implementation: 25 five-hour / 4 weekly points, cap 5 weekly. Actual NOT VERIFIED because no usage panel is available. No claim about remaining account budget. Lesson: check that a lock's claimed historical matcher is actually the source matcher before building the full runner, and follow a single completion wait for long verification.

Two-worker science throughput and an updated science-run ETA are NOT MEASURED. The lock's 24 to 72 hour range, with up to 96 hours reserved, remains an unverified planning estimate. No throughput extrapolation or 045c launch was invented.

Next: Claude resolves the matcher contract using the delivered synthetic witness before the build continues; review usage is unmeasured and this action requires Claude.

BLOCKED, the sealed recovery matcher differs from the historical matcher it claims to preserve; Claude's pre-seed decision is required before implementation and qualification continue.
