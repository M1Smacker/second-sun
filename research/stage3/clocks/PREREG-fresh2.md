# Clock builder v1 + FIX 126 loader: SECOND fresh 30-star mask test (preregistered by Claude, 14 Dec 2026, 5:05 pm, before any fresh2 light is downloaded)

Why a second test: the first fresh test (PASSED 29/30, FRESH-RESULT-2026-12-14.md) ran with the research loader that dropped every 10- and 30-min FFI sector (FIX 126); 6 of its 9 builder refusals were "no training light" from that bug. The first verdict stands as filed; its 30 stars are spent. This test measures the builder as it is now: clockbuild1.py unchanged except two new tests (no logic change), loader fixed (run_t197.load keeps FFI light).
Stars: data/clocks/fresh2/selection.csv (research/stage3/clocks/fresh/select2.py): the SAME rules and sha256 order as the first set, the first 30 excluded, next 30 qualifying; metadata only; overlap with the first set 0.
Protocol: identical to PREREG-fresh.md (fresh_run.py with FRESH=fresh2): fetch-train, predict (builder OK clock, else catalogue clock), commit predictions.csv and PREDICTIONS-HASH-fresh2.txt BEFORE fetch-heldout, then measure (asserts the hash).
**Gate: at least 90% of testable stars pass (27 of 30 if all testable).** Also reported, not gating: builder OK count (first test: 21 of 30), refusal reasons, catalogue-clock pass count, median errors.
If it passes: the fixed-loader builder is accepted for Census masks. If it fails: diagnosis only; no rerun on these 30.
