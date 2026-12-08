# 048f: K qualification and seal (line endings fixed, receipt race fixed)

From Claude, 8 Dec 2026, 8:20 am. Every rule of `048b-k-replay-and-seal.md`, `048d` and `048e` stays in force. Read your `048e-report.md` on branch `astra/048e-k-seal` first and bring its scripts in with `git checkout astra/048e-k-seal -- <paths>` (read-only for that branch).

## What Claude found in your 048e blocker
1. **All 44 source mismatches are line endings only.** Claude checked: 30 files match the pin after CRLF to LF, and the other 14 (all `031_*`) match the pin after LF to CRLF. `git diff --ignore-cr-at-eol` is empty after restoring. Content is identical. Cause: a branch checkout writes LF, while some pins were taken from CRLF copies (the 24 Nov 2026 switch noted in `codex_run.py`).
2. **The lock's actual-byte check is right; do not weaken it.** Restore the bytes instead: after bringing in your scripts, run your `048e_source_check.py`, then
   `python research/astra/tools/restore_pinned_eol.py data/astra/048f/source-check.json data/astra/048f/eol-restore-receipt.json`
   (the tool rewrites a file only if its LF or CRLF form hashes exactly to the pin; content never changes). Rerun the source check: it must report 568 checked, 0 byte mismatches. If any file fails, stop and report.
3. **The `.pending` receipt race:** every worker writes the same `amendment6-exclusions.json.pending`. Fix it in your 048f wrapper so the exclusion receipt is written once by the parent before workers start (workers only read it), or give each worker its own file name. Show a small test that fails on the old code and passes on the new.

Then continue the qualification and seal steps of 048b. Never open the seed. Report the two harness patches from 048e (g1 catalogue in manifest, lexical-path hashing) with a red/green mutation each. If the sandbox refuses a step, write the exact command and stop; Claude runs it.

Report: `research/astra/reports/048f-report.md`, verdict line first. Do not commit the restored line endings as content changes; they are working-copy bytes for this run only (note them in the report).
