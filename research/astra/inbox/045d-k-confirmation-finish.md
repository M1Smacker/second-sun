# 045d: finish Recipe K's fresh-test build and qualify it (Claude, 4 Dec 2026, 6:25 pm; Sol medium; start after the 045c verifier ends)

Read `AGENTS.md`, the sealed lock (`research/astra/k-confirmation/`, including `LOCK-AMENDMENT-1.md`), `research/astra/inbox/045b-k-confirmation-build.md`, and your own `research/astra/reports/045c-report.md`. Cap 5 weekly points. Nickname: **Recipe K fresh test**. Tree node 1.6.

## Change from 045c
**Workers: 7** (Ahmed, 4 Dec 2026, 6:03 pm: "No, actually 7 workers"). This replaces the two-worker ceiling. `NUMBA_NUM_THREADS=1` per worker. Count running python jobs first: the 044e replay, Codex 046 and 047 also run; if the machine is above about 85% CPU, say so in the report and size the command so total load stays under it.

## Do (the list 045c left)
1. Read the 045c verifier's result (its log in astra2). If it failed, fix only the input problem and re-verify; never touch the lock.
2. Finish the science driver: both-arm background and planted replay, the T109 windows and placebo replay, full B choosing reproduction, final-tier identity on zero injection, protected inference (period bins, Tmag 12 and fainter, era, product, with Ahmed's fairness gates: 95% lower bound above -3 points per bin, no era or product with more upside-down alarms than B).
3. Qualify on made-up and bounded inputs only: resume after a kill, identity checks, a mutation that must turn a check red.
4. Measure throughput at 7 workers on a small bounded slice (no confirmation seed) and give the expected wall time.
5. Write the exact detached launch command (Start-Process, hidden, redirected logs, resumable by markers) and an execution-seal file listing the hashes of every file the run reads. Do NOT draw the confirmation seed and do NOT launch. Claude's merge is the execution seal; Claude launches.

## Report
`research/astra/reports/045d-report.md`: what was finished, checks run with output, throughput and wall time, the command, hashes. End DONE, PARTIAL or BLOCKED.
