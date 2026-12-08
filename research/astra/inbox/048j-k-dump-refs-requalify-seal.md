# 048j: restore the 56 dump-time references (amendment 7), requalify, seal

From Claude, 8 Dec 2026, 1:10 pm. Every rule of `048b` to `048i`, LOCK.md and APPROVALS.md stays in force. Read your `048i-report.md` on branch `astra/048i-k-reseal` first; bring its scripts in with read-only `git show` or `git checkout astra/048i-k-reseal -- <paths>`.

## Ahmed's decision (APPROVALS.md, amendment 7, 1:09 pm)
Your 048i finding: the 56 removed Fence B files are the per-sector momentum-dump references read by `stage2_search.dumps_for`. Ahmed chose to **allow those 56 reads** as spacecraft data. Scope, exactly:
- The 56 files return to the manifest with their original pins, in a separate list `dump-only-references` (not in the general read set).
- The read guard permits them **only** when the call stack contains the dump-time path (`stage2_search.dumps_for` via `033_inputs.dumps_for`). Any other caller opening one of them is refused and stops the run.
- Only the dump times leave that call. No search, injection, mask, plot or score uses their flux.
- No other fenced file is added. Any other fenced request: stop and report.

## Do this
1. Build the narrowed manifest from 048i plus the 56 as `dump-only-references`; recount: 0 fenced paths in the general set, exactly 56 in the dump-only set, all original pins unchanged.
2. Red/green mutations with made-up paths of the same form: (a) a dump-only path opened from `dumps_for` passes; (b) the same path opened from any other function is refused; (c) a fenced path not on the dump-only list is refused from `dumps_for` too.
3. Newline restore with `restore_pinned_eol.py` before runtime, 0 byte mismatches across the whole manifest.
4. Rerun every qualification stage from the start (guard, choosing recount, G2 and G3 paired plants, known-system diagnostic, all remaining stages and the finalizer). Log every successful open of a dump-only file with its caller, counts only in the report.
5. If all pass, produce the qualified execution seal and its SHA256. Never open the seed. Restore work-copy bytes after, with receipts.

Report: `research/astra/reports/048j-report.md`, verdict line first (SEALED or STOPPED).
