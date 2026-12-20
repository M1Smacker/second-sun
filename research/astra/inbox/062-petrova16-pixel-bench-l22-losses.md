# 062: Petrova 1.6 second key and P, a pixel-level injection bench, and the five L22 losses (Claude, 20 Dec 2026, 3:00 am; Ahmed's go 2:47 am)

Ahmed (20 Dec 2026): Codex may use up to 20% of its weekly meter tonight (stop at about 25% weekly). **No fixed clock times; never sit idle:** when every part you can do is done and you only wait (for example on the bench), do useful work of your own choice (hunt for bugs in Petrova 1.6, a measured route to a higher P, research an important open question), say what you chose and log it.

Order: **A** (pixel bench) first, **B** (the five losses), then **C** (1.6 second key and P) as soon as `D:\second-sun-astra\data\astra\059p16\run.log` ends with `P16_BENCH_DONE` (Claude started that bench at 2:58 am; about 3 hours). The code-review half of C needs no bench: do it whenever A or B waits.

## Background (read first)
- Petrova 1.6 = `research/stage3/census_runner/pinned_p16/` = 1.5 + L22 + L11 + FIX 144. Diff against `pinned_p15/` (stage2_search.py: `deep_light`, `_deep_times`, `_solve_P`, `_light_at_phase`, `deep_rep_fields`; stage3_core.py: flag `deep_p` and its tier effect; vopts.py: switch `dp`; audit_all_summary.py: FIX 144; new `hunt_shared.py` = L11; new `test_l22_p16.py`).
- Why: `research/stage3/census/CENSUS2-RERUN-P15-2026-12-19.md` (21 leads checked; 7 were the binary's own second eclipse; the root-cause section near the bottom) and the L11, L21, L22 rows of `research/PETROVA-LESSONS-REGISTER.md`.
- Pixel checker (L21 prototype): `research/stage3/lead/lead_pix.py` (TESScut 15x15, 2x2 boxes, running-median normalisation, z against 300 random times, own-eclipse leak control; `--test` passes 4 known answers). Cutouts cached in `D:\second-sun\data\leadpix\`.

## A. Pixel-level injection bench for the pixel check (L21, build T207)
Today the pixel check cannot be benched: T156 plants live only in light curves, so on raw pixels every plant would read "not in pixels". Build the missing tool.
1. `research/astra/scripts/062/pix_inject.py`: given a TESScut cutout, a time, duration and depth, inject a transit into the TARGET star's pixels in proportion to its PSF share (use the cutout's own median image around the target, or a Gaussian PRF fitted to it; say which and why), leaving other stars' pixels as they are. Unit test: injecting into a flat fake cutout gives the exact depth in the aperture.
2. Harm rate: on at least 150 star-sectors of Census 2 binaries (light in `D:\second-sun\data\census\bNNN\lc\`; TESScut downloads allowed into `data\astra\062\cutouts\`, at most 15 GB, logged), inject planet-like dips (4 to 10 Earth radii from the TIC radius, 3 to 10 h, random times away from the eclipses) and run `lead_pix.py`'s pixel logic: share labelled ON (good), UNSURE, OFF or NOT-IN-PIXELS (each a lost planet if the pixel check demotes on it). By depth bin and Tmag bin.
3. Real vs upside-down: run the pixel logic on every tier-1 event of the Census 2 rerun, both kinds (`D:\second-sun\data\census\b101..b152\primary_events_*_PRIVATE.csv`, tier 1A/1L/1B). For upside-down events the pixel test asks whether a matching BRIGHTENING sits in the target pixels; define it and apply it the same way to both arms (no step may look for low flux on one arm only).
4. Propose the demote rule (which labels demote) only from 2 and 3 together, and give its numbers: plants lost, real removed, upside-down removed.
Deliverable: the tool, its tests, the tables, the proposed rule.

## B. Why L22 drops five lower-tier plants
`D:\second-sun\data\census\l22_bench_PRIVATE.json` (trial, top-tier?, lost, P), script `research/stage3/census/l22/l22_bench.py`. Trials 1181, 1753, 1277, 1583, 1996. For each: the solved period vs the bench binary period, where the plant sits in phase, what the light at that phase shows. Is any a bug (wrong period, alias, a gap) or the true price of the rule? Suggest a fix only if it does not change the 13 of 72 real catches (data/census/l22_study_PRIVATE.csv).

## C. Petrova 1.6 second key and P
1. Review the pinned_p15 to pinned_p16 diff line by line: arm symmetry (the upside-down arm folds 2 - y, the period is a star property from real light for both arms), units (hours vs days), silent skips, caching across stars (`_DPL` keyed by TIC), the tier effect. Run `test_l22_p16.py` (cwd pinned_p16, SS_SET=c_census152, VESPER_OPTS=c6,p1) and `hunt_shared.py 151 152 x` and report the output.
2. When the bench is done: verify the found and top-tier counts from `data\astra\059p16\scored\` by your own script (not importing ours), compare with 1.5 (886 found, 519 top tier, 450 physical-plant top tier) and list every plant lost or gained.
3. **Planet-level P on 1.6**, computed exactly as Codex 006 did for P = 0.48 (`research/stage3/G1-PLANET-BAR.md`, `research/stage3/006-check/P-CHECK-2026-11-14.md`, your 006 branch). If the 059p16 outputs cannot give planet-level P, say exactly what is missing and the cheapest run that would give it; do not substitute another number.

## Fences (hard)
Never read light of G1 (list g1) or Fence B (`design_seen == 0` in `targets/r1_targets.csv`), never `data/rs2/`, `data/g1run/`, `data/t109/`, `data/t174/`, `data/t194/`, the T200 key, keys or secrets. The 12 known circumbinary systems' light stays closed. Write only in your worktree and `data\astra\062\`. Never touch a running job (the 1.6 bench in `data\astra\059p16`, Claude's census runs). At most 3 worker processes while the bench runs, `NUMBA_NUM_THREADS=2`.

## Report
`research/astra/reports/062-REPORT.md`: plain verdict line per part first, then A (tool, tests, harm table, real vs upside-down, proposed rule), B (five rows), C (review findings, bench check, P with interval), what you chose when idle, and the meter used.
