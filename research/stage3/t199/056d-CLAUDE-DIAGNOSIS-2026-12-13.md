# Two-dip round 2: why the fair bench's easy gate failed (Claude, 13 Dec 2026, 2:13 am)

**Plain verdict: no sign bug. The old 047 two-dip engine finds planted dips and bumps equally well; the gate failed because the real arm's cut was calibrated on control light full of binary-eclipse leaks.**

Codex 056d stalled (its one-star trace outran the 45-minute idle limit; nothing saved). Claude checked from the saved runs instead (read only, no new light):
- Real-arm (native) easy runs: each has exactly ONE stock alarm, at the planted time (within 15 min), scores 21.5, 17.9, 17.6, 21.0, 19.0, 21.7.
- Upside-down (flipped) easy runs: scores 21.5, 17.8, 21.9, 16.9, 18.7, 19.8 (056c2 easy-checks.json).
- Calibrated stock cuts (data/astra/056/calibration.json), same false-alarm budget (32) per arm: **native 53.4** (236 control alarms, max 632) against **flipped 13.3** (110 control alarms, max 50).
- So the plants pass 13.3 and fail 53.4. CONFIRMED by script.

What it means:
1. The 047 engine was not upside-down-biased in what it can see; Donnie 047's excess of flipped alerts is what a per-arm cut does when the real arm carries eclipse leaks (the same mechanism as Petrova 1.0's 174 real against 79 upside-down alarms).
2. A fair two-dip test needs the leaks masked first. With a common cut (13.3) the real arm would pass the gate but drown in leak alarms in CHECK.
3. The Census clock builder (research/stage3/clocks/, building now) is the fix that unblocks T199: rerun the fair bench with clock-builder windows, cut preregistered from the upside-down arm and applied to both arms.
4. No Codex rerun now (Codex on the free plan; Ahmed 1:52 am: be mindful). Next Codex step for T199 waits for clock-builder windows.

## 056e follow-up (3:48 am)
Codex 056e reran the fair bench with v1 clock windows added (498 of 633 hosts). Claude checked: the windows DID apply: native control stock alarms 236 -> 205 (-31). But both cuts are unchanged (native 53.4, flipped 13.3) because the cut is the 32nd-highest alarm and the TOP of the native list is untouched: the strongest real-arm alarms are NOT clock-window leaks. Native easy plants still 0/6, flipped 6/6. Open question (NOT TESTED): what makes the top 32 native control alarms (stars without a v1 clock? deep eclipses of other periods? real variability)? Next step for T199: list the hosts and kinds of the top 32 native control alarms (counts only, design stars), then decide the fair-cut design (for example a cut from the flipped arm applied to both, as Petrova does). Codex usage: free plan, about 11% of the month before 056e.

## Top-32 profile (3:50 am, Claude, from 056e saved controls, counts only)
205 native control stock alarms; the top 32 (scores 56.6 to 632.1) come from only **12 hosts** (up to 7 alarms on one host), and **26 of the 32 are on hosts WITHOUT an OK v1 clock**. So a dozen stars with unmasked deep eclipses set the real arm's cut for the whole bench.
Fair-cut options for the next T199 brief (Claude and Ahmed choose; not run): (a) bench only hosts with an OK clock (both arms); (b) cap alarms per host before calibration; (c) the flipped arm's cut applied to both arms (Petrova's own design). Preregister one before any rerun.
