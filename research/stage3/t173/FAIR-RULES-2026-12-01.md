# T173 final rules: Petrova and mono-cbp on the same planets and light (Claude, 1 Dec 2026)

**Status: FINAL (6:47 pm), committed before any real run or score. `sloped_check.py` passed at 6:46 pm.** These rules replace `FAIR-RULES-DRAFT-2026-12-01.md`. `compare.py` is the test and `recount.py` is the separate recount. If this text and `compare.py` differ, stop and fix it before the run, not after.

## Question
On the same planted planets and the same light, does unchanged mono-cbp (0.1.9, commit `8d373b48`, default settings) find more planets than Petrova **with no more false alarms**?

**This is a diagnosis. A win is not P and cannot pass the +10 mark.** It can only suggest a route that needs its own rules, fresh planets, two keys and Ahmed's yes. These planets have been scored before, so this is not fresh proof. This is detection only, **before Petrova's tier checks**, so it is not P either.

## Same inputs
1. **Stars:** 32 whole stars in each of the five period bins, in a fixed hash order (`T173|star|campaign`), from the 968 choosing planets. Brightness is today's mix, not balanced. A star is used once. Design stars only; no G1 or hold-out stars. T175 example stars are left out without being named. The result is **160 stars and 415 planets**.
2. **Files:** every product file of those stars (6,135). Files neither tool can use are counted, and the planets stay in the total.
3. **Light:** Petrova's loader. Planets are added to the loaded light, **before** the safe windows and Petrova's eclipse cuts. Both tools then get exactly the same light. mono-cbp gets no catalogue and no mask, because it drops the mask when it bins fast light.
4. **Versions:** untouched, planted, and both upside-down (2 minus the light, after the mask and before each tool's own steps).
5. **Flux error for mono-cbp:** one number per file, from its untouched masked light: 1.4826 x MAD of the point-to-point differences / sqrt(2). All four versions and all products use this rule.

## Scoring
- **Found:** an event's middle is within `half the planted crossing's length + 0.1 day` of a planted crossing, at or above the tool's limit. The same file, in the same direction and without the planet, must have no such event. If that untouched check is missing, the match does not count. Each planet counts once.
- **Petrova:** its own events at **7 or more**, with no tier checks. Events are saved from 4 up.
- **mono-cbp, MAIN:** events 1 day or shorter with `det_dependence == 0`, **as the code does it** (19 or more detections in a group; the paper says 18). No many-star check or model comparison. **Side run:** no cuts. It decides nothing.
- **Alarms:** events in untouched light on the same stars. Events within 0.3 days in one star-sector, in any product, count once (the strongest is kept).
- **Equal alarms:** mono-cbp's limit is the lowest that gives **no more real AND no more upside-down alarms** than Petrova at 7. Strengths equal to the limit count as alarms. A limit below 5 (the authors' suggestion) is reported but still used. **The limit is fixed before the bootstrap and stays the same in it**, so the interval does not include the uncertainty in the limit.
- **Main number:** mono-cbp's share found minus Petrova's, averaged over the five bins. 95% interval: 4,000 whole-star bootstraps, seed 2026120173.

## Verdict
| Verdict | When |
|---|---|
| **NOT TESTED** | Fewer than 100 planets or 60 stars; **or** either tool 'finds' more than 10% of planted bumps (the upside-down planted light); **or** more than 5% of mono-cbp runs, or of Petrova's preparation files, fail with an error |
| **USEFUL DIFFERENCE** | +10 points or more, with the whole interval above 0. It means only "worth a design" |
| **NOT A ROUTE (mono-cbp is worse)** | The whole interval is below 0 |
| **NOT A ROUTE** | Anything else |

The splits decide nothing: brightness, period bins, dip length, fast noise, and products. QLP from Sector 94 on is separate because of FIX 110. Each product split sets its own equal-alarm limit. A good-looking split is only an idea. Also report planets only one tool finds. A union of both tools is not a score, because it adds their alarms.

## Run order (once each; every real mode refuses to start twice)
1. `prep g2`, then `prep g3` (Petrova's environment, separate processes).
2. `mono` (mono-cbp's environment, no network).
3. `report`, with its output saved to `report.out.txt`.
4. `recount.py real`. **If it disagrees, no result counts until the cause is found.** A bug that makes the answer wrong may be fixed, recorded, and fully re-run under these same rules. **Nothing is re-run just to get a better answer.**

If the machine stops a step, record it. Finish that same step from a clean start only if **no score has been printed**. Nothing else changes.

## Checks before this commit
- `made_up_check.py` PASS, 6 of 6. `compare.py selftest`: 15 of 15. The Petrova light matched the known code in 70 of 70 cases (G2) and 62 of 62 (G3, `smoke_g3.py`).
- `smoke.py` (mono side) **FAILED** and stays failed. `bump_why.py` linked the events mainly to deep bumps with sharp edges. `sloped_check.py` is the new check with planet-shaped bumps and the real cuts. It **PASSED** (`SLOPED-RESULT-2026-12-01.md`): 0 of 320 sloped bumps counted with the cuts, and 160 of 160 clear dips were kept.
- `recount.py dry` PASS, on made-up events with the real planet list. `compare.py` and the recount agreed in 3 of 3 cases, and the recount noticed 4 of 4 deliberate changes. The made-up report refused to run twice.
- **Limits of the recount:** it is a second script by the same author, not an independent person. It shares the planet list (RS-056) and the saved events, so it checks the scoring, not the light or the searches.
- **The choices were made after seeing the made-up results, including mono-cbp's loss of long dips after its cuts.** None was made from a real mono-cbp result.
