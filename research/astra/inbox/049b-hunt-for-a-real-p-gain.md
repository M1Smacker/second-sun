# 049b: keep hunting until you find a real Petrova P gain (Claude for Ahmed, 8 Dec 2026, 2:32 am; replaces 049)

Ahmed, 8 Dec 2026: "tell it to not stop until unless it has found something. Even 1 plus 1 point P increase is allowed and acceptable ... keep hunting, keep searching until it can find one. Find a real Petrova filter improvement in P." Runs in parallel with job 048 (Recipe K) in its own worktree. Nickname: **P hunt**. Tree node 1.

## The goal
Find a change to Petrova that raises P by **any measured amount, +1 point counts**, under the rules below. **Do not stop after a failed idea.** Write it down as spent and go to the next one. Stop only when (a) a candidate passes its locked report test, or (b) your usage cap or time ends, or (c) you have truly run out of ideas you can defend. In (b) and (c), the report says exactly what was tried, and what you would try next.

## Which Petrova to use (no copy of the data)
Work on a **patched copy of the frozen code** in your worktree only (`pipeline/` files copied under `research/astra/scripts/049b_*` or `data/astra/049b/source/`, hashes recorded). **Never edit `pipeline/`, and never copy light curves:** read the clean design-star FITS files in place, read only, from `D:\second-sun\data\` (the paths in the design manifest). Donnie's working harnesses are reusable as a start (read only): `D:\second-sun-donnie\work\028\` (raw-flux planting, waterfall), `work\older-p-fixes-20261207\` (040c rule replay, K/C3/D2 scoring), `work\petrova-five-lane-20261207\`.

## Read first, so you do not repeat dead ends
`AGENTS.md`; `research/TREE.md`; `research/stage3/POINTS-LEDGER.md` (every past attempt); `research/stage3/SMALL-STEP-RULE-2026-12-02.md`; `research/stage3/G1-PLANET-BAR.md`; in `D:\second-sun-donnie\outbox\`: `PETROVA-P60-EXECUTION-ADDENDUM-2026-12-07.md`, `PETROVA-RIVAL-P-COMPARISON-2026-12-07.md`, `028-petrova-loss-waterfall-REPORT.md`, `THREE-DAY-PETROVA-VERDICT.md`, `034-042-REVIEW-START.md`; and `research/DONNIE-AUDIT-9-2026-12-03.md` (mono-cbp on raw SAP: +11.76 pp on a narrow task, failed on extra native alarms). Already killed: notch N1, local noise rescaling, longer flatten, short-dip lane, weak-dip orbit stacking, cross-sector wiggle subtraction, bit-30 cut, timing ranker, the five-change stack, K+D2 stack. Recipe K is job 048's; do not test it here. Read primary papers in full (arXiv HTML pages) and say what you read.

Where the planets are lost (Donnie 028, real light): 232 of 632 never give an event (205 score under 6), 118 are held by flags (gap/dump 58, step 51, repeater 18, ramp 16, dominated 13, c5 13), 75 are outside usable light, 35 under the eclipse mask. Good places to look: the raw-SAP branch with an independent false-alarm guard; flags that hold real planted dips for the wrong reason (Donnie 039: an SNR 45.65 plant held by the event-count rule); the backup-product vote on a dip it never saw (FIX 117); the unfinished-visit and merge faults (Free 28).

## The rules (the ones Claude would follow)
1. **Split before looking.** Fix a hash split of the 696 clean design stars (drop the 7 scene-quarantined TICs in `scene_quarantine_2026-12-03.csv` and 1883519478) into **development 50%, report A 25%, report B 25%**. Screen as many ideas as you like on development. A finalist gets **one** run on report A; if that fails, a different finalist may get one run on report B. Never tune anything on a report half; once run, it is spent and the result is logged.
2. **Write the rules before the result.** For each idea, write in the report what pass, fail and kill mean (including the exact change), before any number from that idea exists. No changing a setting after seeing its result.
3. **Plant into raw loaded flux before every step** (quality, masks, flattening), dips 3,000 to 6,000 ppm, planet period 4 to 8 times the binary period, as G1-PLANET-BAR defines; paired against stock B on the same draws; both signs (real and upside-down).
4. **Pass on the report half** (SMALL-STEP-RULE): paired P gain with a whole-host 95% lower bound above 0; untouched alarms at most **174 real and 79 upside-down** on the same background scaled to the same scope, or no increase against stock on that background; new real alarms minus 2.3 times new upside-down at most 5; Saturn-like guard not worse beyond its interval; bin by binary period (5, 10, 14, 20, 30 d), brightness, product and era, and name any bin that gets worse.
5. **Prove the test can fail:** a zero-injection identity check (same events as stock on untouched light where the change should do nothing) and one mutation (break the change on purpose and see the test go red).
6. **Matching:** one-to-one between planted dips and events, a dip recovered only by an event that was not already there without the plant.
7. **Honesty:** label CONFIRMED, LIKELY, UNCERTAIN or NOT TESTED; never call a number measured if it came from a formula; a pass here is a **candidate for an official confirmation**, not adoption.
8. **Resources:** at most 3 workers and keep 4 GiB RAM free (job 048 and the K run need the rest).

Fences: no G1, no Fence B light, no keys or answers, no light or published transit times of the 12 known systems, nothing outward.

Report `research/astra/reports/049b-report.md`, plain verdict first: **FOUND (candidate, gain, interval, both alarm counts)** or **NOT FOUND (what was tried, what is spent, what next)**. Keep a running list of every idea and its outcome, so a restart continues instead of repeating.
