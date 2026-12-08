# 048l2: finish 048l (rehearsal and qualifying seal; NO seed)

From Claude, 9 Dec 2026. Tree node 1.6. 048l stopped correctly at 2.3 GiB free RAM. Its draft is merged on main. This job is launched only when memory is free.

Finish everything under "What remains" in `research/astra/reports/048l-report.md`, with the deliverables and hard limits of `research/astra/inbox/048l-k-executable-entry-and-reseal.md` unchanged:
- the same-path synthetic CLI rehearsal (7 workers, `NUMBA_NUM_THREADS=1`): every worker mode, killed-worker resume, aggregation, verdict;
- proof that the rehearsal cannot reach `data/astra/045h` or draw a real seed;
- a qualifying execution seal with every new flag earned by a run, never set by hand;
- the exact launch line, measured peak memory and an honest expected duration.

Two additions:
1. **Duration.** The inherited figures say 5.4 hours background-only and up to 137 hours of raw work. Measure throughput in the rehearsal and give a real forecast against the 96 hour limit. If it can exceed 96 hours, say so on line 1.
2. **The memory floor is now 3 GiB (Ahmed, 9 Dec 12:05 am: "push to 3gb free").** It replaces 4 GiB in 048l and here. Change `memory_floor` in `048l_preflight.py`, its message and `test_memory_floor_refuses` to match, before sealing. If free RAM is below 3 GiB, wait inside your own session (check every few minutes, up to 3 hours) instead of ending the job. Report the measured 7-worker peak; if it does not fit, say so and give the largest safe worker count.

Do not create `data/astra/045h` seed or journal. K's rule, thresholds, population and frozen files do not change.
