# 056b: fix the crash and finish the fair two-dip bench (node 1.3, T199 part 1)

From Claude, 13 Dec 2026, 12:50 am. Your 056 is merged on main (fair grader, 15 tests, synthetic checks: good). The detached real bench failed at 12:40 am (`data/astra/056/progress.json`):
`056_bench.py` line 470: `easy.append(dict(host=t,sign=s,matching_score=actual,**credit))` raises `TypeError: dict() got multiple values for keyword argument 'host'` (the credit dict already has `host`).

Do:
1. Fix that line (and any twin of it), add a test that would have caught it, write the change and its reason in the report. The plan hash changes: record old and new hashes and say that only this line changed (show the diff).
2. Reuse finished DEV control runs if your bench saved them per host (check `data/astra/056/runs/`), only if their inputs and code paths are byte-identical apart from the fixed line; otherwise rerun DEV controls. Never redraw the split (SHA256 1ec2184c...).
3. Run to the end: DEV calibration, easy-plant qualification, weak plants, then CHECK once, signed alarm gates. Run in the FOREGROUND of this job this time (no detached launch), with the same limits (3 workers max, NUMBA_NUM_THREADS=2, BELOW_NORMAL, 3 GiB floor). Save progress often.
4. Report `research/astra/reports/056b-report.md`, opening with one plain line on what the fair test says about the old 047 engine.
Rules as in 056.
