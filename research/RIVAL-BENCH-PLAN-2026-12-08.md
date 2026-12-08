# Rival bench plan (8 Dec 2026, planning only, waits for Ahmed's go)

Ahmed, 12:55 pm: is this as far as Petrova goes; run rival filters (mono-cbp, STANLEY) on allowed stars and derive their P; planning only.

## Why the P hunts found nothing (from the 049b/049c/049d reports)
- 049c best idea: trapezoid profile +0.72 pp, host 95% interval 0 to +1.47; lower bound not above zero, so it fails. One planet is 1/458 = 0.22 pp; with 25 hosts, a real gain under about 1.5 pp cannot clear the gate.
- Ideas that freed more planets also freed alarms (rival witness +4.4 pp, failed the alarm gate).
- The 70 tier losses are matched by 67 upside-down: those rules hit noise and planets alike, so loosening them adds alarms one for one.
- Detection 120 (049d, box noise): 52 too faint for threshold 7, 37 no complete window, 26 near, 5 above. Only about 31 are within reach of any single-sector box tweak.

## Ceiling on this bench (LIKELY, one 600-draw development wave, conditional estimates)
216 of 458 caught (47.2%). Too faint plus no window = 89 (19.4%). Even catching everything else gives at most about 369/458 = 80.6%. A realistic stack (K, half the near pool, some support and mask losses) lands near 55 to 60. 85 is above this ceiling; 75 needs a different engine that sees the faint 52.

## Rivals (search summaries only so far; full papers to be read before any judgement)
- STANLEY (Martin and Fabrycky 2021, AJ 162, 84; arXiv 2101.03186; pip `stanley-cbp`): brute-force grid plus N-body, stacks shallow transits whose times and durations shift. Recovered all Kepler CBPs. Directly targets the "too faint" bucket.
- mono-cbp (Davies et al. 2026, arXiv 2604.09435; pip `mono-cbp`): eclipse masking, single-event threshold crossings, Bayesian vetting, own injection completeness. One candidate in a TESS EB subsample.

## Plan (Codex builds and runs, Claude audits)
1. Read both papers in full; write each tool's settings from the papers before any run.
2. Separate venv per tool; pin versions and hashes.
3. Same plants as our bench: fresh seed namespace, design hosts only (no G1, no Fence B, no quarantine), both signs, raw-before-mask injection.
4. Score every tool with the same P definition and the same alarm count (untouched and upside-down).
5. Pilot 25 hosts x 24 draws first (STANLEY is CPU heavy); full wave only if the pilot runs clean.
6. Outcome: a rival clearly above Petrova on the same plants shows what to borrow (likely stacking); a rival at or below Petrova is evidence Petrova is near the ceiling.
