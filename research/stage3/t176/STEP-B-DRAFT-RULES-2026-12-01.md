# T176 step B DRAFT: our own faint-star light, built from Eleanor's ideas (Claude, 1 Dec 2026, 2:25 pm)

**ON HOLD (Claude, 1 Dec 2026, 3:18 pm), by rules committed before any real pixel was opened:** RS-056 was NARROW and RS-057 found NOT MAINLY A CHIP-WIDE CAMERA PROBLEM. Restart it only for another measured reason (for example blended neighbours), with new rules.

**Status: DRAFT. It was written before step A was measured. Nothing is built, and no real pixel has been opened.** Ahmed asked for this idea on 1 Dec, at 2:06 pm. It becomes the test file only when the open points below are settled and it is committed again with its script. Until then, T171's hold on real pixels stays.

## The question
On the same faint star and at the same times, can light made for **6 to 20 hour dips** make them stand out at least **1.5 times** as much as in the best light we have?

## One design (nothing is chosen by real results)
1. **Input:** MAST image cutouts, fetched with plain Python. There are no system commands, and Eleanor's `Update` is never used. Files are checked for size and type, and they go in a new folder.
2. **Background:** for each image, use the middle value of far pixels in the cutout, away from known stars. The same rule applies to every image.
3. **Star light:** fit the target and the known nearby stars together, using NASA's pixel-response model and fixed Gaia positions. This avoids choosing an aperture. If it cannot fit a star reliably, the result is "unavailable". It never quietly changes to another method.
4. **Cleaning:** use NASA's shared camera trends (first 8, or fewer if fewer exist), a constant and a straight line, separately for each orbit. Give the trends a fixed penalty, set on made-up light only, so they cannot copy a dip.
5. **Protect dips:** cut the frozen eclipse times before the fit. Clean each stretch with a fit trained only on **other** times, with a gap wide enough for a whole 20-hour dip (T170's lesson). If too little light is left to train on, it is "unavailable".
6. Petrova's own smoothing, windows and checks stay the same. This changes the light and not the filter.

**What comes from Eleanor:** a clear path from images to light, shared trends, per-orbit cleaning, and the lessons from its skipped steps. If any of its code is copied, its MIT notice stays. Our version must **stop with an error** when trends or positions are missing, and never use zeros instead.

## Codex 039's 10 issues, and how this answers them
| Issue | Rule here |
|---|---|
| 1. A helper opens T167's files | Use a new pixel-response reader. Importing or opening anything from T167 stops the run, and a test must show this. |
| 2. A failed test does not block the real run | A pass file holds the SHA-256 of the final script and rules. Without a match, real modes refuse to start. A started measurement cannot start again. |
| 3. The same planted fraction may mean a different dip | Plant one physical dip in the target star's light. Put it in the pixels with the pixel-response model, and change each existing product by that product's own share of target light, using the same model and its aperture. If that aperture or share is unknown, that product's comparison is "unavailable". **OPEN for QLP, because we have not yet confirmed its aperture and blend correction.** |
| 4. "Best" product chosen on different boxes | Choose and compare on exactly the same times and boxes. |
| 5. A star counted twice | Count each star once by its TIC number, across both campaigns. A test uses one star on both lists. |
| 6. The size limit is not hard | Check the stated size first and count each block while downloading. Stop before saving anything that would pass **3 GB**. |
| 7. Same time stamp, different exposure | Match the start, end and number of good frames, not only the middle time. Otherwise leave that time out. |
| 8. Tuning on too few stars | **No tuning on real stars at all.** |
| 9. The depth check starts after the background step | Plant before **every** step, so the check covers all of them. |
| 10. Only downward dips | Plant dips and upside-down copies in both made-up and real pixels. |

Codex's extra requests also apply: count the results behind every kept-depth number, need a positive noise number before dividing, and test the pixel-response files (direction, total and position) before use.

## Gate 1: made-up pixels, on the final script
- Every mix of 6, 10, 15 and 20 hours; 30-minute, 10-minute and 200-second light; dip and upside-down; with and without a neighbour as bright as the target 2 pixels away; with and without eclipses; with and without shared trends. Use 4 dip positions, including one next to a gap, and 30 seeds for each mix.
- **Pass:** in every mix, the middle kept depth is 95% to 105%, and dips and upside-down copies agree within 1%. The light beside the dip must not rise by more than 5% of its depth. Report how many results are behind each number and how many are "unavailable". If more than 20% of a mix is unavailable, it fails. The gap position is reported on its own and may be unavailable.
- With no trend and no neighbour, our light must not be noisier than plain best-pixel light by more than 5%. This shows what the method costs.
- **Three mutation tests must fail:** swap the rows and columns of the pixel response; let the dip train its own cleaning; use zeros for the trends.
- Any failure stops step B. One fix and one more made-up round are allowed, and both are recorded. No real pixel is opened between them.

## Gate 2: one small real pilot
- **Sample:** 40 magnitude 12 to 14 design stars with one sector each, picked by a fixed hash across three eras: 14 from Sectors 1 to 26, 13 from 27 to 55 and 13 from 56 on. T175 example stars, G1, the hold-out and the T167 items are left out. Nothing is chosen by its light or by step A's star results.
- **Measure:** plant the same 10-hour dip, and its upside-down copy, in both our pixels and the existing products, at three fixed-rule positions clear of eclipses and gaps. Then run the frozen search on both. **Gain = the dip's score in our light / its best score in our existing products**, from the same times and boxes. Take the middle for each star and then across the stars, with 4,000 whole-star bootstraps. The upside-down gain must agree within 15%.
- **Coverage:** count stars that have no result. At least 30 of the 40 must have one, or the result is NOT TESTED.
- **Mark to go on:** the middle gain is at least **1.5**, with the lower end of the 95% interval above **1.25**. Also, in the same light without planted dips, our version has no more real or upside-down events at 7 or more than the existing best product, on the same times. Print both counts. A pilot this small cannot prove that alarms are safe.
- **Otherwise step B stops.** A smaller gain may be real, but it cannot reach the +10 mark and would be another small fix. There is no second pilot with changed settings.
- If it passes, that is still not a P gain. It may use one of the plan's two confirmation routes, with fresh planets, the full alarm limits (174 real and 79 upside-down on the same background), two keys and Ahmed's yes.

## Why 1.5
RS-053's optimistic check says that 1.5 times the signal in **every** sector lets 10.6 more points reach the limit of 7, **before** the other checks. If about 74% passed them, as with today's detections, that would be about 7.9 points. So 1.5 is the **smallest result worth a closer look, and probably not enough by itself.** About 2 times (16.1 points before the checks) would be needed for a clear chance. This was known before the pilot. It is one more reason to stop early if the gain is small.

## Open before this becomes the test file
1. QLP's aperture and nearby-star correction (issue 3), from its primary papers. If we cannot settle it, QLP needs another fair comparison, or the pilot is NOT TESTED.
2. Where the pixel-response model comes from for each era, its licence, and the checks in Codex's extra requests.
3. Which shared camera trends exist for each era and camera, and whether they came partly from our target stars.
4. The fixed penalty, width of the training gap, event windows and dip positions, all set from made-up light or geometry.
5. Real cutout sizes. They are listed before any download and must fit the 3 GB limit.
6. A review by Codex before real pixels, if Ahmed gives Codex a new cap. If not, Claude reviews it against a different method.
7. A time check: if Gate 1 has not passed by **Monday 14 Dec**, step B stops and is recorded as not finished. That leaves two weeks for the rest of the plan.
