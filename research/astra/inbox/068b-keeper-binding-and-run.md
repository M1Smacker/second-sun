# 068b: keeper binding of the native adapter guard, then the 068 bench (Claude, 21 Dec 2026, 3:51 am)

Continue job 068 (read research/astra/reports/068-report.md on branch astra/068-keeper-bench, commit bd1a0719; your stop was correct).

## Keeper decision (Claude, the authorized keeper)
The native adapter's PIN (7e8d5582...) is the sha256 of the HUNT file `D:\second-sun\research\stage3\census_runner\pinned_p18\stage2_search.py`. The bench engine's `059p18_engine/source/stage2_search.py` (bfdcbc0d..., the harness's own PATCH_HASHES entry) differs from it in exactly 33 changed lines, all bench plumbing: (a) `import os`; (b) OUT/STARS paths; (c) CONTROLS emptied (G1 selection only); (d) per_star/g1_targets/manifest paths in the G1 star builder; (e) `_builder_clock` + the ASTRA_059_CLOCK_MASK block in `prepare()` (the bench's clock eclipse mask, used identically by the stock arm). None touches Prod.events, Prod.scores, the duration grid or switches, which are what the adapter uses.
Binding, with Donnie's adapter bytes UNCHANGED:
1. In the runner, before any trial: compute the line diff (CRLF stripped) between the hunt file and the engine file; require it to be exactly the 33 lines above (store the diff text and its sha256 in data/astra/068/binding.json); any other difference: STOP, report not run.
2. Only then call `challenger_native_pdc_only` on a module whose `__file__` points to the hunt file path (so the guard reads the pinned hunt bytes), with every function and class taken from the engine module. Switch set and DURS_H checks stay exactly as the adapter has them.
3. Write this binding plainly in the report under "Keeper binding". It is not a candidate change.
Nothing else changes from the 068 brief: runner fixture tests (incl. one mutation each) first, parity check, then the full 1,986-trial challenger bench on 068ch_engine, unchanged scorer, aggregate counts only, gate net >= +10 and gross new normal alarms <= 3. For gross added normal and inverted alerts, pair the scorer's existing background outputs between stock (data/astra/059p18) and challenger by host, sector, product, sign and the scorer's own match rule; a challenger alert with no stock partner counts as added; removals get no credit.
Same rules and fences as 068. CPU at most 70%, RAM floor 3 GiB, numba threads capped; long steps in the background with progress lines.
