# T176 step A: is ready-made Eleanor light better than ours on faint stars? (Claude, 1 Dec 2026)

**Committed before any Eleanor light of a design star was downloaded or opened.** Only file sizes were seen (1,452 of 1,452 files exist). Ahmed asked for this on 1 Dec, at 1:48 pm and 2:06 pm. **This is a diagnosis, not a P gain, and it never counts as a pass of the four-week mark.**

## The question
On the same faint stars, at the same times: how much stronger would a dip stand out in Eleanor-Lite light than in the best light we already have?

## Sample
- Every magnitude 12 to 14, `design_seen == 1` star-sector that the listing checked (365). Nothing is chosen by how its light looks. G1, the hold-out and the T167 items are not used.
- **T175 example stars:** the script leaves out every star in a T175 truth file without printing it, so that neither of us learns anything about it. It prints only how many star-sectors that removes.

## How each star-sector is compared
1. **Ours:** each QLP, TESS-SPOC and SPOC file, loaded with the frozen `S2.load` and, for QLP, the frozen safe windows.
2. **Eleanor:** `CORR_FLUX` is the main column, because it is the standard cleaned light. `PCA_FLUX` is also reported but decides nothing. Keep finite points with `QUALITY == 0`.
3. **Same times only:** match each Eleanor time to our nearest point within 5 minutes. For 2-minute light, use the mean of our points within 15 minutes, with at least 8 points. At least 200 matches are needed. Save how much of our light has no Eleanor match.
4. **Eclipses:** the frozen mask from **our** matched light is used on both, so both lose the same times.
5. **Noise:** frozen smoothing and binning (`S2.Prod`), then the robust scatter (1.4826 x MAD) of the **10-hour** box averages. This is the main noise number, because slow wiggles count in it. 6.5 and 15 hours are also reported. (The draft said 6 and 14, but the frozen search does not have those. Fixed before any light was opened.) At least 20 finite averages are needed.
6. **Depth, to catch light from neighbours:** on the cut eclipse times, use points where our light is more than 5 times its own point scatter below normal (at least 5 points). The slope (through zero) of Eleanor's drop against ours is the relative depth. If it cannot be measured, or is outside 0.2 to 5, that star-sector has **no** gain number. It is counted and not given a depth of 1. An eclipse is much deeper than a planet dip, and Eleanor's cleaning may change it, so this is only an approximate check.
7. **Gain = relative depth x (our noise / Eleanor's noise).** Above 1 means that a dip stands out more in Eleanor light.
8. **Our best product** is the one with the **highest dip strength on the matched times**: the lowest noise divided by its own relative depth, using Eleanor as the shared ruler. So the gain we keep is the **lowest** of its gains against our products. Petrova can already find a dip in any of them, so Eleanor only helps if it beats the best one. Choosing the best of up to three products favours ours a little, and the report will say so. It also gives gains against QLP, TESS-SPOC and SPOC separately.

## The decision (main number: magnitude 12 to 14, `CORR_FLUX`, 10 hours)
Take the middle gain for each star, then the middle of all stars. The 95% interval comes from 4,000 whole-star bootstraps (seed 2026120176). At least 40 stars are needed, or the result is **NOT TESTED**.
- **HELPS:** the middle gain is at least **1.30** and the interval's lower end is above **1.15**. Then plan a full test of this light, with dips planted before Eleanor's own steps.
- **DOES NOT HELP:** the interval's upper end is below **1.10**. Do not add the ready-made light as it is.
- **Anything else: UNCLEAR.** It counts as not shown to help. No second try with other columns, box lengths or cuts.
- **The reach estimate still stands:** at 1.3 times the signal, Sectors 1 to 26 give at most 3.6 points reaching the limit of 7, before checks. So even HELPS is not a +10 route by itself.

## Ahmed's idea: our own version (step B)
Ahmed, 2:06 pm: if Eleanor "isnt quite helpful, we can use its foundation and improve it for us". This is allowed after **any** step A result, but it needs its own rules first:
- **Keep the MIT licence and copyright notice** in any copied part. Give it its own name, and never run Eleanor's `Update` or other system commands.
- **Start with the causes and not with many settings:** use the shared-trend file correctly; cut the eclipses before fitting the cleaning; never let a possible dip train the cleaning (T170 showed why); choose the aperture by 6 to 20 hour signal and not by short noise; and fit nearby stars with the target. These are ideas, **not shown gains**.
- **It replaces neither T171's safeguards nor its hold:** first answer Codex 039's 10 issues, then pass every made-up check on the final script. Dips must go into the **pixels** before any step, with upside-down dips as well.
- **One design, one small real pilot on design stars, no tuning on its results.** To be a possible +10 route, it needs about **1.5 to 2 times** the signal in all sectors: at 1.5 times, 10.6 points would reach the limit of 7 before checks, and only some would pass them. Its rules must set the pilot's mark before any real pixel is opened.
- It uses one of the two routes allowed by the four-week plan if it goes to a confirmation test. 28 December stays the last day.

## Limits
- Ready-made light cannot test what Eleanor does to a planted dip. Only step B or our own extraction can.
- Matching times removes Eleanor-only light, so step A cannot show a coverage gain. It saves how much of our light Eleanor does not have.
- The stars, sectors and products are not a random sample of the sky, and they were used in our design work.
- The new Eleanor code (2.1.0rc1) and the old ready-made light are not the same. **The bug found in the new code does not show a fault in the ready-made light.**
