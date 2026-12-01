# T173 DRAFT: a fair test of Petrova and mono-cbp (Claude, 1 Dec 2026, 4:12 pm)

**Status: DRAFT. It was started while the made-up check was running, before any of its results were seen. No real light has been given to mono-cbp. This is not the test file yet.** It becomes one only when the made-up check passes, the open points are settled, and it is committed again **with its script**, before any score. If it cannot be made fair, T173 is **NOT TESTED**.

## The question
On the same planted planets and the same light, does mono-cbp (version 0.1.9, commit `8d373b48`, default settings) find more planets than Petrova **at the same number of false alarms**? If so, on which stars?

**This is a diagnosis. A win is not P, cannot pass the +10 mark, and does not make mono-cbp part of Petrova.** It can only suggest a route for one of the plan's two confirmation tests, with fresh planets, its own rules, two keys and Ahmed's yes.

## The same inputs for both
1. **Planets and stars:** choosing planets from the 968, on design stars only. Never use G1 or the hold-out. Leave out T175 example stars, without naming them (they are also left out of T174's scored set). Choose whole stars with a fixed hash, balanced over the five period bins and the two brightness groups (T under 12, and 12 to 14). The scores have been used before, so this is choosing data, **not fresh proof**.
2. **Light:** the same product files, loaded and normalised by Petrova's loader, in the same safe windows. Cut the same eclipse times **before** mono-cbp bins the light. Use no catalogue mask. Report any product or star-sector that either tool cannot use, and keep the same planets in the total.
3. **Planting:** add each planet to the loaded light, before the mask and before either tool smooths it. Both tools get exactly the same planted light.
4. **Four versions of the light:** untouched, upside-down, planted, and planted then turned upside-down. Turning it upside-down (2 minus the light) happens after planting and before both tools' own steps.
5. mono-cbp needs flux errors. Use **one fixed rule for every product**, set before any score, because QLP and SPOC errors mean different things. OPEN point 2.

## How it is scored
- **Found:** an event's middle is within one fixed distance of a planted crossing, with the same distance for both tools. The same version of the light **without** the planet must not have an event there already. Count each planet once, however many sectors or products show it.
- **Equal alarms (MAIN):** rank events by each tool's own signal strength, after each tool's basic cuts (Petrova: none before its score limit; mono-cbp: OPEN point 3). On the same untouched light, set each tool's limit so that it has at most Petrova's number of real alarms **and** at most its number of upside-down alarms at the limit of 7. Merge events that are the same moment in different products before counting. A tool cannot use extra upside-down alarms to make up for fewer real ones. **If mono-cbp cannot reach those two limits at any setting of its signal limit, say so and do not compare.**
- **Fairness check:** the planted bumps (the upside-down planted light, where mono-cbp and Petrova look for dips) must not count as found planets more often than chance allows. A fixed limit is needed: OPEN point 4.
- **Also shown, not used to decide:** each tool's result after its own later checks (Petrova's tier 1; mono-cbp's suggested cuts). These are not the same thing, so do not call them P.

## Splits reported (they decide nothing)
T under 12 and T 12 to 14; the five period bins; dips under 10 hours and 10 hours or longer; QLP (Sectors 1 to 93, and from 94 on separately, because of FIX 110), TESS-SPOC and SPOC; and stars with noise above or below the middle of the sample (from untouched light).

## Deciding
- Main number: mono-cbp's share of planets found minus Petrova's, at equal alarms, as a mean over the five period bins (like P). Use 4,000 whole-star bootstraps with paired stars.
- **USEFUL DIFFERENCE:** at least **+10 points**, with the whole 95% interval above 0. Detections are easier to gain than P, so this says only "worth a design". **Anything smaller is NOT A ROUTE.** A clear loss (the whole interval below 0) is reported too. Fewer than 100 planets or 60 stars = NOT TESTED.
- One run. No tuning, no second setting, and no changes to the rules after any score. A split that looks good is only an idea.
- **Also report how many planets only one tool finds.** A union is not a score, because it adds both tools' alarms. It needs its own test at equal total alarms.

## Open before this becomes the test file
1. The made-up check must pass. If not, stop and find the cause, without changing mono-cbp's defaults to make it pass.
2. The flux-error rule (one for all products), checked on made-up light.
3. mono-cbp's basic cuts for the main score. Its paper's cuts remove a lot, but its many-star check needs every star together. Read its paper's section on cuts again in full (2604.09435) and fix this before any score.
4. The distance for "found", the fairness limit, the sample size (from run time and the precision needed), and the hash and seed.
5. How to merge events from several products for mono-cbp, using the same rule as Petrova.
6. The script needs tests that can fail: an added planet that was already there, a planet shown in two products, reversed light, an unequal alarm limit, and missing star-sectors.
7. A second check before the run. Codex has no new cap, so Claude recounts the totals with a separate script.
