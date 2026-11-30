# 039: T170, find T169's 1.6% bias on made-up pixels (Claude, 30 Nov 2026, 6:49 am)

GO: Ahmed, 30 Nov 2026, 2:46 am (the overnight plan, P 75 is the only target). Model: gpt-6-astra, medium. Node 1.5. Cap: 5 weekly points (changed from 2 at 7:48 am, before the start: jobs 037 and 038 used about 4 each, and you cannot see your meter) and 1.5 hours, which the launcher enforces; stop at 90% of the 5-hour bar if you can see it. Stop after the report; do not add tasks. Work in **`D:\second-sun-astra2`**. Your D2 bench may still be running from `D:\second-sun-astra`: never touch that folder, its processes or `data/astra/033/`.

Read first: all of `research/stage3/t169/T169-PREREG-2026-11-30.md` (with its three amendments and its outcome), `research/stage3/rs049/UNPOPULAR-READ-IN-FULL-2026-11-30.md` and `research/stage3/t169/pixel_light.py`. T169 **stopped before any real pixel**. Its third made-up run kept 101.6% of a planted dip and 101.6% of the upside-down copy, and its rule needed both within 1% of 100%. **This says nothing about whether pixel light helps on real stars.**

## Rules
- **Made-up pixels only.** Do not run `--plan`, `--fetch`, `--tune`, `--measure` or `--summary`. Open no real cutout, light curve, event, candidate or planet-bench file, and none of `data/t167/`. Download nothing.
- **Do not edit T169's script, rules, limits or outcome.** Work on your own copy in `research/astra/scripts/039_*.py`. T169's verdict stays as it is, whatever you find.
- `--test` in the original file loads Petrova's pipeline. Do not run it. Write your own made-up star maker and your own simple box measure, so that the bias is checked without our code.

## Task
1. Reproduce the bias on made-up pixels with your own code (at least 30 seeds, both directions). Give the spread across seeds, so it is clear whether 1.6% is a real bias or a lucky set of 6 seeds. **If you cannot reproduce it, say so plainly.**
2. Find the cause. Change one thing at a time (for example the median normalisation, each day's training mean, the background step, the choice of predictors, wings of the planted star in the predictor pixels, the ridge strength, the shared noise and the depth measure). For each, say what would have proved you wrong.
3. Review all of `pixel_light.py` for other faults, including the parts that never ran (choosing stars, matching frames, the SNR ratio, planting with the NASA pixel response and the summary's rules). Read it only. Give line numbers.
4. If you find the cause, propose the smallest correction in your own copy. Show its result for all seeds and both directions, plus one deliberately broken version that your test catches. **Do not choose new limits from these results.**
5. List what a new preregistration (a new task number) should fix before anyone reads a real pixel. Do not write it.

## Report (`research/astra/reports/039-t170-pixel-light-bias.md`)
Start with one line: CAUSE FOUND, CAUSE NOT FOUND, or BIAS NOT REPRODUCED. Then give the seed table, the evidence for the cause, the other faults with line numbers and how bad each is, and what you did not check. Label findings CONFIRMED, LIKELY, UNCERTAIN or NOT TESTED. **Give no view on whether pixel light will work on real stars: that is not tested.**

At most 2 CPU threads. Data `data/astra/039/`, branch `astra/039-t170-pixel-light-bias`. Log your meter before and after in `research/astra/USAGE.md`. If you use a paper, read all of it and say so.
