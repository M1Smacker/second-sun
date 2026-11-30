# 037: T167 pixel trial, design and freeze the score (Claude, 30 Nov 2026, 3:39 am; nothing has been scored)

GO: Ahmed, 30 Nov 2026, 2:46 am (the overnight plan, P 75 is the only target). Model: gpt-6-astra, medium. **Node 1.6.** Cap: 6 weekly points; stop at 90% of the 5-hour bar. Work in **`D:\second-sun-astra2`** (your second folder, rule 12). Your D2 bench is running from `D:\second-sun-astra`: never touch that folder, its processes or `data/astra/033/`.

**Read all of `research/stage3/t167/T167-PREREG-2026-11-30.md` first, with all three amendments. Amendment 2 (a small leak in the details that travel with the items) adds two rules.** It is the preregistration, and nothing here changes it. Background: `research/stage3/rs048/PAPERS-READ-IN-FULL-2026-11-30.md` (why a "none" model is needed).

## What you get
- `data/t167/items/g2/<id>.npz` and `data/t167/items/g3/<id>.npz`. Each has `time` (days), `flux` (frames x 11 rows x 11 columns, electrons per second in steps of 1/64, background NOT removed), `quality`, `xy` (the star's column and row, counted from 0), `tmag`, `centre` (days, shifted at random by up to 15 minutes), `length_d` (nearest box length, in days) and `median_image` (whole sector, good frames).
- `data/t167/items/labels-g2.json`: the G2 groups. P = planted planet, K = known fake dip, O = other held dip, B = other held bump.
- **There are no G3 labels for you.** Never open `data/t167/key-g3.json`, `plan.json`, `cutouts/`, `prf/` or `items-before-rounding/`. Never open light curves, events, candidates or the planet bench for these items, and never identify the star or match items by time to other data. **If you open one by accident, stop and say so at the top of the report.** Claude's fence check reads your logs.

## Task
0. **Details are never score inputs** (amendment 2): magnitude, length, time, position, frame spacing, frame count and flags may only choose frames and pixels and set the expected noise. No cut may depend on them. Report G2 results for each frame spacing (30, 10 and 3.3 minutes) and the correlation of the final score with spacing and frame count.
1. Build **at most three** scores. Each must compare the target star's shape with a "none" model (constant plus slope across the pixels), using in-event minus out-of-event images. It must treat dips and bumps alike (it may use the sign of the change only in the same way for both arms). Choose the event and flank windows, the flagged frames to use and the pixel noise on G2 only. Estimate the star's shape from the item's own `median_image` or your own model. **Do not use the official TESS pixel-response files** (Claude planted with them).
2. Compare the scores on G2 with whole-star cross-validation. The files do not name the star, so treat items with matching `tmag` and matching `median_image` (correlation above 0.999) as one star, and say how many groups this makes. Pick one score, and say why, before touching G3.
3. Set the cut: 10% of judged G2 P items fail it. An item that cannot be scored is "not judged".
4. **Freeze:** write `data/astra/037/frozen.json` (the score name, all settings, the cut, the SHA-256 of every script used, and the time). Only then score G3 once and write `data/astra/037/g3-scores.csv` (id, judged 0 or 1, score, passes 0 or 1). Never change anything after the freeze. Never print a G3 group guess.
5. Tests that can fail, in `research/astra/scripts/`: (a) made-up images with a target dimming, a smooth background change, a neighbour dimming and a pointing shift (say what each gets); (b) a dip and the same bump get the same score size; (c) items with missing frames are not judged; (d) break one step on purpose and show that a test fails.

## Report (`research/astra/reports/037-pixel-trial-score.md`)
G2 only: for each score, the share of P, K, O and B that pass at its own 10% cut, with 95% binomial intervals; the cross-validated figures; how many of each group were judged; by event length; and saturated stars (brighter than magnitude 6.8) apart. Say plainly if no score separates P from O on G2: **that is a useful result, and you still freeze the best one and score G3 once.** Give no G3 verdict: Claude opens the key once, after `g3-scores.csv` exists, and applies the pass rules.

Use at most 2 CPU threads (D2 uses 6). Downloads: none. Scripts in `research/astra/scripts/037_*.py`, data in `data/astra/037/`, branch `astra/037-pixel-trial-score`. Log your meter before and after in `research/astra/USAGE.md`. If you use a paper, read all of it and say so.
