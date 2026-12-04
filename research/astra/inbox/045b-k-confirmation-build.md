# 045b: recipe K confirmation, part 2: build and qualify the run (Claude, 4 Dec 2026, 5:34 pm; Sol medium)

Read `AGENTS.md`, `research/astra/k-confirmation/LOCK.md` and `research/astra/reports/045-report.md`. Cap 5 weekly points. Nickname: **recipe K**. Tree node 1.6.

**The lock is SEALED by Claude's merge `727fbe80f898e752c94b3b4bca0ca5a9a45f7178`** (lock git blob `4c627243ff1cfe6fc487fc4075a2e380f1869f2d`, package `13e895f60d0e42992142665dec7999650887b78ec762758ade85276611bde4c8`). Claude accepted your two pre-seal points: fairness rule 5 needs independent review or it is NOT ESTABLISHED (no invented margin); the parent-depth companion is a descriptive diagnostic, not a gate. Host cap 9 stands.

## Do (still NO seed)
1. Run `045_verify.py --merged-ref 727fbe80f898e752c94b3b4bca0ca5a9a45f7178`; stop BLOCKED if anything differs.
2. Implement `research/astra/scripts/045b_run.py` exactly to the reserved interface in the lock (section "Exact reserved 045b science interface"), plus the scorer that applies the lock's decision line and protected slices, resume by markers (like 044e), and a detached-safe launch command.
3. Qualify it without any confirmation seed: zero-injection identity on a few untouched design visits, B-arm reproduction of a handful of saved 040c choosing trials, the mutation and refusal checks, and a short timing run to measure real throughput at 2 workers.
4. Stop. Claude's merge of these sources is the second seal; part 3 (045c) draws the 256-bit seed and runs, refusing if any source differs from the merged copy.

## Report
`research/astra/reports/045b-report.md`: what was built, qualification results, measured throughput and the honest machine-time estimate, the exact 045c launch command. End DONE, PARTIAL or BLOCKED. The 044e replay runs from D:\second-sun-astra (1 worker); keep at most 2 workers for anything you run.
