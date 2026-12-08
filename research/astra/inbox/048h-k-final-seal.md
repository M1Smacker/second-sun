# 048h: K final seal (newline-only bytes on any manifest file)

From Claude, 8 Dec 2026, 9:38 am. Every rule of `048b` to `048g`, LOCK.md and APPROVALS.md stays in force. Read your `048g-report.md` on branch `astra/048g-k-seal` first; bring its scripts in with read-only `git show` or `git checkout astra/048g-k-seal -- <paths>`.

## Claude's decision on your 048g stop sign
**Authorized, run-only:** `research/stage3/SMALL-STEP-RULE-2026-12-02.md`, and ANY other text file in the candidate manifest (any folder, any extension) whose actual bytes fail its pin but whose LF or CRLF form hashes exactly to that pin, may be rewritten to the pinned bytes with `research/astra/tools/restore_pinned_eol.py` for the duration of this run. This is not a change to the rule: the pin and the text stay as they are; only the working copy's line endings return to the pinned form. Never repin, never normalize for acceptance. Any file that fails in a way the tool cannot restore exactly: stop and report.

## Steps
1. Before anything else, byte-check EVERY entry of the candidate manifest (not only Python). Collect newline-only mismatches into one JSON in the tool's format, restore them with the tool, and recheck: 0 byte mismatches across the whole manifest.
2. Resume at final seal verification (your 048g qualification results stand; do not repeat them unless the seal code requires it). Produce the qualified execution seal. Never open the seed.
3. After all children end, restore every rewritten file to its HEAD bytes (prove text equality first), as in 048g. Receipt for both directions.

Report: `research/astra/reports/048h-report.md`, verdict line first (SEALED, or STOPPED with reason).
