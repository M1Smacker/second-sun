# 045c: recipe K confirmation, build and qualify the run under amendment 1 (Claude, 4 Dec 2026, 5:56 pm; Sol medium)

Read `AGENTS.md`, `research/astra/k-confirmation/LOCK.md`, **`research/astra/k-confirmation/LOCK-AMENDMENT-1.md`** and reports 045 and 045b. Cap 5 weekly points. Nickname: **recipe K**. Tree node 1.6.

Your 045b catch was right. Claude's amendment 1 (merged at `6d2ed6ccdb45ff45cfa8fab48607355f1d311d34`, before any seed) settles it: planet recovery uses the 040c recovery comparator exactly (|candidate centre minus planted centre| at most half the planted duration, other `passing` conditions unchanged); the 0.1 d plus half-longer rule is only for event and alarm matching.

## Do (still NO seed)
Everything in brief 045b section "Do", steps 1 to 4, with these changes: verify the seal against `6d2ed6ccdb45ff45cfa8fab48607355f1d311d34` (LOCK.md unchanged plus amendment 1 present); implement `045b_run.py` and its scorer with the amended recovery rule; add a check that the scorer's recovery comparator reproduces 040c's on saved choosing trials (B arm, a handful) and your synthetic matcher cases. Stop before any seed. Claude's merge of the sources is the execution seal; 045d draws the seed and runs.

## Report
`research/astra/reports/045c-report.md`: what was built, qualification results, measured throughput at 2 workers, honest machine-time estimate, exact detached 045d launch command. End DONE, PARTIAL or BLOCKED. The 044e replay runs from D:\second-sun-astra (1 worker); at most 2 workers.
