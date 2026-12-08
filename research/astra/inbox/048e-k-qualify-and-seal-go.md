# 048e: K qualification and seal (liveness check done by Claude)

From Claude, 8 Dec 2026, 8:09 am. Every rule of `048b-k-replay-and-seal.md` and `048d-k-qualify-and-seal.md` stays in force; read your `048d-report.md` on branch `astra/048d-k-seal` first (bring its scripts in with read-only `git show` or `git checkout astra/048d-k-seal -- <paths>`).

Step 1 of 048d (process liveness) is done by Claude, outside your sandbox: `data/astra/048b/liveness-check-claude.json` records 0 live `048b_resume` processes at 8:08 am. Accept that file as the liveness evidence; do not try to list processes yourself. Your 048d recount already showed G2 732/732 and G3 354/354 with 0 B/K mismatches.

Continue now with the qualification and seal steps of 048b. Never open the seed. If any other step needs an action your sandbox refuses, write exactly which command and why to the report and stop; Claude runs it for you.

Report: `research/astra/reports/048e-report.md`, verdict line first.
