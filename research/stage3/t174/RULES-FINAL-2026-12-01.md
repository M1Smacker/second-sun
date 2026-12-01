# T174 FINAL rules: can Ahmed's eyes tell a held planet from a held fake? (Claude, first draft 1 Dec 2026, 7:08 pm)

**Status: FINAL (1 Dec 2026, 9:27 pm). Committed with `draw.py`, `panels.py`, `light.py`, `score.py` and `score_recount.py`, before any item was drawn and before any answer.** They replace `RULES-DRAFT-2026-12-01.md`. T173's result (NOT TESTED) was known by now. It changed nothing here. Picture numbers were made for every possible item, but nobody has looked at any item. **If this text and the scripts differ, stop before the draw or the score. Don't choose one afterwards.** No change after the first scored answer.

**A hint was given away, and any result must say so.** On 1 Dec at about 9:13 pm, the page's text said that known fakes are always shown upside-down. It was removed before publishing. But Claude's 9:15 pm chat message to Ahmed explained the mistake and so repeated the hint. **Ahmed may have read that message, so treat the hint as known.**
- The main comparison, A against B, uses only upside-down items. Knowing which way up an item is doesn't separate A from B. **So K minus F and the verdicts stay as planned.**
- **C and D may be affected.** They are shown the normal way up, where there are no known fakes. Someone who spots this could call more of them planet-like. Report them as "may be affected by the hint", and never compare A with C or B with D as if nothing happened. The estimate of extra real events, which uses D, needs the same warning.
- Someone who spots upside-down items could also answer them differently overall. That would probably change K and F together, but this can't be ruled out. The result must say so.
- **This rule changed after the hint was given away.** The draft said that any hint found before the score would mean NOT TESTED. The final rule lets this one hint through, because it can't separate A from B, and nothing had been drawn or answered. Any result must say this. Anyone who thinks that is too generous can treat the result as NOT TESTED under the draft's rule.
- This is different from a leak of an item's type, star or answer, or of the key. **The NOT TESTED rule below still covers that kind of leak, and any new hint.**

## What it can and cannot show
- **Question:** in the 'one reason' pile (`COUNT-2026-12-01.md`), can Ahmed tell a planted planet from a known fake, without hints?
- **Upper limit:** +9.0 points if Ahmed kept every planet and passed no fake. "Filter plus eyes" is **never P** and cannot pass the plan's +10 mark.
- The fakes are upside-down events. They are not a perfect copy of the fakes in normal light, where some reasons are far more common. **Real held dips stay unknown and are never right or wrong.**

## A trap, and the fix
Upside-down light shows bright flares as dips, and it changes other shapes too. **Ahmed could learn "this looks upside-down, so it is a fake" without judging the dip.** If every planet were in normal light, that trick would score well.

**Fix: the main comparison uses upside-down light only.** A bump planted in normal light becomes a planet-like dip when the light is turned over. So both the planted planets and the fakes are shown in upside-down light. The only known difference is the planted dip itself. The normal-light items stay in the mix, so the way up says nothing about the answer.

| Kind of item | Number | Counts for |
|---|---|---|
| **A. Planted planet, in upside-down light** | 40 | **Main: planets kept** |
| **B. Upside-down held event (known fake)** | 40 | **Main: fakes passed** |
| C. Planted planet, in normal light | 20 | Reported: planets kept |
| D. Real held dip, in normal light (unknown) | 20 | Reported: how many were passed, never right or wrong |

Plus **20 practice items (6, 6, 4 and 4)**. The 140 items come from **140 different stars**; `count_stars.py` shows this is possible. One item per star means no star's light repeats.

## Choosing the items
Design stars only. No G1, hold-out or T175 example stars (left out without being named), and none of the four old leads checked openly in T180. Every item has one best-product event with strength 7 or more that set B holds for **exactly one reason**. For planted items, this is one such event at a planted time. Draw within each kind by a fixed hash and keep the pile's natural mix of reasons, strengths and lengths. **Never pick by how an item looks.** If an item has no usable picture, take the next one in the hash order and report the count.

## What Ahmed sees
- The new "Blind review" page. Same three panels as Rehearsal: the whole sector, the dip up close, and its place in the pair's orbit. Both the planted and the natural dips are drawn by the same code, from the light Petrova searched. **T174 uses its own panel maker** (`panels.py`, 30 of 30 checks on made-up light). Reading Rehearsal's maker showed it would leave the close-up blank for 30-minute light, and tall waves could run off the picture. T174 fills each empty 6-minute step from the nearest exposure and leaves real gaps empty. Its height fits 99% of the close-up, so **the height can differ between items.** Upside-down items are turned over before this code runs, so it never knows which way up they are. Rehearsal is unchanged.
- The public file has random ids. **It has no star, item type, reason, strength, real time, real/upside-down mark or answer.** The order is fixed and hidden, with the kinds mixed evenly across the sittings. Check that sizes, number formats, missing points and order do not give the type away, using a script (`draw.py`) that tries to guess it. **A clear accidental clue (the id, or the place in the list) stops the draw, and nothing is saved. A natural difference (for example, fakes nearer to gaps) is reported and never hidden by choosing other items,** because Ahmed would see it in a real review too. The result must say that it can be part of the score.
- **Answers:** planet-like, not planet-like, or unclear, plus confidence. A locked answer cannot change. No truth, score or hint until all 120 are locked. Saving is automatic.
- **Practice:** 20 items, with their truth shown only after all 20. Then the page is frozen. Practice never counts.
- 6 sittings of 20, at Ahmed's own speed, with a break after each one. There is no deadline before the plan ends on 28 Dec.

## The score
- **Kept** = "planet-like". "Not planet-like" and "unclear" are both **not kept**.
- **K** = share of A kept. **F** = share of B passed. Main number: **K minus F**, with a 95% interval made from the two groups' Wilson score intervals, joined the way Newcombe does for two separate groups (each item is from its own star). **Changed on 1 Dec at 8:50 pm, before any item was drawn.** The bootstrap used first gives a group with all yes or all no answers no uncertainty. For 40 against 40, an exact check of 2,401 pairs of true shares (`interval_check.py`) found that the old interval includes the true difference as little as 77.1% of the time (94.3% on average). The new one's lowest is 91.5% (95.1% on average). In the five cases checked (0, 4, 8, 12 and 16 fakes passed), the number of planets needed for EYES CAN TELL THEM APART didn't change. Source: [Newcombe's paired-data paper](https://www.site.uottawa.ca/~nat/Courses/csi5388/Newcombe.1998.pdf), whose text was read in full (its formulas and tables were only read as extracted text). It says this way of joining the intervals works well for separate groups, and cites Newcombe's other 1998 paper, **which wasn't opened**.
- **EYES CAN TELL THEM APART:** K minus F is at least **40 points**, and the interval is wholly above **20**. With 40 and 40 items, the interval is about +/- 20 points or wider, so a small difference cannot pass.
- **EYES DO NOT HELP:** the upper end of the interval is below **20** points.
- **NOT CLEAR:** anything else. **NOT TESTED:** fewer than 120 locked answers, or a key leak or **new** hint is found before the score (the hint above is handled as written there).
- **Also report, deciding nothing:** K for C, the share of D passed, each reason, strength and dip length, confidence, and unclear answers.
- **What a full review could mean (an estimate):** up to 9.0 x K points of planets, 303 x F extra upside-down alarms (today: 79) and 850 x the share of D passed extra real events. A ratio from a small sample is rough, so show its interval. **Even 0 of 40 fakes passed would only show that F is probably below about 9%, which could still mean 27 extra alarms.**

## Fences and safety
- The answer key is kept under `data/t174/` and its fingerprint is committed before the first scored answer. Claude opens the key only once, after all 120 answers are locked and saved.
- **Claude draws the items with a script and never looks at their pictures or truth.** Only totals are printed.
- Real held dips that Ahmed likes go through the normal lead checks. None is a claim. Two keys and Ahmed's yes are needed before any outward claim.
- Never click the live page. All tests use made-up items in a copy on this computer.

## Settled before these rules were final
1. **Settled: 120 scored items plus 20 for practice.** Ahmed, 7:22 pm: "120 is fine."
2. **Settled: items can be made again.** 1,400 of 1,403 matched (`REPRODUCE-2026-12-01.md`). Items that didn't match are left out.
3. **Settled: items with no picture.** After T180's four stars were left out, 146 G2 items had no picture. All 146 have no catalogue eclipse length, and one has no period and time either. None of the 950 G2 items with a picture is missing any of these, so the cause is CONFIRMED. Usable items: A 109, B 273, C 112 and D 714. The real chooser was tried on usable items, printing totals only, and nothing was saved. It can fill all 140 places with 140 different stars. It skips 46 items without a picture (A 7, B 7, C 5, D 27), as the rules say. **Items on stars with no catalogue eclipse length are never shown, so the result doesn't cover them.**
4. **Settled on made-up data only:** `draw.py` (15 of 15 checks, with the script that tries to guess each type), `score.py` (21 of 21), and `score_recount.py` (it agrees on 8 made-up results, including all-yes and all-no groups, and notices 6 deliberate mistakes). One person wrote them all, so the recount isn't independent.
5. **Built (8:53 pm), made-up items only:** the practice answers are in their own file, and it covers only the 20 practice items. The page loads it only after all 20 are locked and Ahmed presses the button. If it doesn't match the items exactly, nothing is shown. A scored deck can never show answers. The start page says to use one device and one browser (43 of 43 page tests, 16 of 16 draw tests, and a phone-size check; `draw.py` had 15 before). **In the book (9:15 pm, a local copy, made-up items, not published):** it worked at phone size in both themes. All 20 answers were saved, the answers file loaded once and only after the button was pressed, nothing scrolled sideways, buttons were 44 pixels high or more, and nothing went to the cloud. The close-up now has room for the largest number possible here (±427,756 ppm), on this page only. Rehearsal is unchanged. The practice answers are left out of offline mode. **How tall the dips look (`visible.py`, all kinds together, totals only):** the middle one takes 38.6 of the close-up's 176 units, and 93% take at least 4. 139 of the 1,208 pictures couldn't be measured, and why wasn't checked. Nothing was changed because of this. **Browser and cloud tests (9:26 pm, made-up items only):** 43 of 43 page checks on three screen sizes, and 13 of 13 checks against a fake cloud. They caught all four deliberate mistakes: answers loaded early, cut-off numbers, covered text and no cloud connection. Both tests and `test_blind_review.mjs` are now part of every book publish, and always use made-up items in place of the real ones.
6. **The order from here:**
   - Commit these rules with the scripts, then run `draw.py real` **once**. Claude sees only its totals and clue report.
   - Commit the key's fingerprint and the clue report before any practice item is published, so also before the first scored answer.
   - Publish only the practice deck and its answers. **The scored deck stays private until practice is done and the page is frozen. `key.json` is never published.**
   - A script checks that no scored id is in any public file before the practice round is published.
   - After practice, commit the fingerprint of the frozen page code before the scored deck is published. Then run `score.py real` once, followed by `score_recount.py real`. **If the recount differs, there's no result until the cause is found.**
