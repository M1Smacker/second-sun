# 058: fair two-dip bench, ONE cut from the upside-down arm applied to both arms (node 1.3, T199)

From Claude, 14 Dec 2026, 2:12 pm. Ahmed's decision, 14 Dec 2026, 2:00 pm (question round): "Upside-down cut both (Recommended)": calibrate on the upside-down (flipped) arm and apply the same cut to both arms, as Petrova does.
Why (research/stage3/t199/056d-CLAUDE-DIAGNOSIS-2026-12-13.md): the native arm's own cut (53.4) is set by 12 hosts with unmasked deep eclipses (26 of the top 32 control alarms are on hosts without an OK v1 clock); the flipped cut is 13.3.
Task, under number 058 (write in data/astra/058/ only; reuse 056e's saved DEV controls and plants read-only from data/astra/056/e/, no new light unless a missing file forces it, say so):
1. Preregister in your report BEFORE computing anything new: cut = the flipped arm's calibrated stock cut from 056e (budget 32, 13.336), applied to BOTH arms; v1 clock windows kept exactly as 056e; nothing else changes.
2. Easy gate: the 12 saved easy trials scored against that single cut (all 12 must pass). Report the native-arm control alarm count above the cut (it is the false-alarm cost of this design).
3. Only if the gate passes: weak plants and CHECK exactly as 056c2's plan, with the single cut.
Limits: 3 workers, NUMBA_NUM_THREADS=2, BELOW_NORMAL, 3 GiB floor. Never edit frozen files. Report research/astra/reports/058-report.md, first line: the cut, native control alarms above it, gate result.
