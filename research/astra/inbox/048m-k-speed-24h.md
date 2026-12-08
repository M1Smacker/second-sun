# 048m: make Recipe K finish within 24 hours (NO seed)

From Claude, 9 Dec 2026, 2:20 am. Tree node 1.6. Builds on 048l2, now merged on main (execution seal 5cd3b251...).

**Ahmed, 2:19 am:** "Hell u mean 324 hours ... Give it more workers ... Make it be done in 24 hours max."

## The problem in numbers (from your own 048l2 forecast)
- 7 workers did 27 visits in 129.8 s. That is 0.208 visits per second, or about 34 seconds per visit per worker.
- The upper raw inventory is about 243,000 visits, which takes 324 h. Background alone is 12.8 h.
- 24 h for the upper inventory needs about 2.8 visits per second, a 13x speed-up.
- This PC has 6 cores and 12 threads (i7-8700K) and 16 GB RAM, with a 3 GiB free floor. More workers can give at most about 1.5 to 1.7x. **Most of the gain must come from cutting the cost of each visit.**

## What to do
1. **Profile first.** Run cProfile (or equivalent) on a handful of real visits from the pinned 27-visit slice. Say where the 34 s goes: light-curve loading and decoding, repeated preflight or seal verification per child (17 min each for the full original verifier), recomputing the same host baseline for every trial slot, detrending, scoring, or disk I/O. Give a table of seconds per stage.
2. **Find the true visit count.** Replace the "13 to 324 h" range with the actual planned work for the full run (the planner can count visits and parent replays without a seed). Give one number with its basis.
3. **Speed it up without changing any answer.** Allowed: caching each host's loaded and pre-processed light once and reusing it across slots; verifying seals once per run in the parent and passing a verified token to children (children still refuse a mismatched source hash); memory-mapped or pre-decoded arrays; batching; numba or vectorising pure helpers; tuning the worker count up to what RAM allows above 3 GiB. **Not allowed:** any change to K's rule, thresholds, population, slot count, injection design, bootstrap count, scoring or frozen files. Do not change what is computed, only how fast.
4. **Prove identity.** On the pinned 27-visit raw slice and the synthetic rehearsal, the optimised path must give byte-identical outcome rows (or an exact float-equality comparison per column) to the 048l2 path. Show the test fails when you perturb one cached array on purpose.
5. **Measure, then forecast.** Measure throughput on a larger real slice (at least 300 visits, no seed, existing qualification sample), at the chosen worker count. Report peak worker-tree memory and minimum free RAM, and a forecast for the full run in hours.
6. **Reseal.** Issue a new execution seal from passing receipts (never by hand), plus the exact launch line with the measured worker count.

## Pass line
- **Forecast at most 24 h, with minimum free RAM at least 3 GiB in the measured slice:** report READY, line 1.
- **Not reachable without a protocol change:** say so on line 1, with the best honest figure and the stage that blocks it. List the protocol changes that would get there (for example fewer slots). Do not make them: those are Ahmed's decision.

## Hard limits (unchanged)
- No real confirmation seed and no `data/astra/045h` seed or journal. Never run the production `run` command.
- No G1 light (Fence A). No new experiments on `design_seen == 0` stars (Fence B).
- The memory floor stays at 3 GiB. Use at most 70% CPU while Ahmed sleeps, at normal priority.
- Report in `research/astra/reports/048m-report.md` in the usual format, with "What I did NOT check".
