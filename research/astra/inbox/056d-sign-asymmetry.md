# 056d: why do easy planted dips vanish on the native sign? (node 1.3, bug hunt)

From Claude, 13 Dec 2026, 1:15 am. Your 056c2 stopped correctly at the easy gate: 0 of 6 native-sign easy plants (raw-flux DIPS, `sign=-1`, 056_bench.py about line 323) produced any stock event, while 6 of 6 flipped-sign plants (raw-flux BUMPS, seen as dips in 2 - f) scored 17 to 22 at the planted time. Same hosts, same sectors, same amplitude. Something between the raw-flux plant and the stock box scores removes low outliers but not high ones (or swaps arms). This may also explain Donnie 047's excess of flipped alerts (13 flipped vs 4 native new hosts).

Find the exact step. Use ONLY the 6 DEV easy hosts and sectors already opened (`data/astra/056/easy-plans/`), plus made-up light.
1. For one host, dump after every step (load, timepixr shift, plant, `S.normalized`, `S.measures` per sign, anchors, vets) the flux at the planted window for both variants. Find where the native dip disappears.
2. Say whether that step is in Donnie's 047 copy or adapter only, or also in the frozen Petrova files under `pipeline/` (compare byte for byte; do NOT edit frozen files). If frozen Petrova has it, prove it on made-up light with a planted dip and bump and STOP there: report only.
3. If it is only in the 047 copy or adapter: patch it in a copy, add a failing test first, rerun the six easy plants (both signs must pass at score 12 or more), then stop. Do not open CHECK or weak plants.
Report `research/astra/reports/056d-report.md`, first line plain. Limits as before.
