# Fresh clock test 2 (PREREG-fresh2.md): PASSED 28 of 28 (Claude, 14 Dec 2026, 6:49 pm)
Predictions locked first (commit "Fresh test 2: predictions locked before held-out download", sha256 9457b15a), then held-out sectors fetched and timed.
Testable 28, PASS 28 (gate 26 = 90%); untestable 2 (no primary timed in the held-out sector). Builder clocks 26, catalogue fallback 2 (both PASS).
Median |error| 6.2 min (catalogue clock 14.4 min); centre inside the window 28 of 28. The catalogue clock alone would pass 25 of 28.
Largest error 231 min, still inside its window (wide window: long eclipse and large timing error carried). Print of the catalogue count fixed (object dtype; it printed 1).
Together with fresh test 1 (29 of 30): 57 of 58 testable fresh binaries PASS. Builder cleared again as the Census clock source. Label: CONFIRMED.

## Caveat found the same minute (6:50 pm): 4 builder clocks passed only through wide windows
TIC 159026179, 254764557, 296268190, 347042557: builder period differs from the catalogue by 0.0006 to 0.0013 d; at the held-out sector errors 194 to 231 min (catalogue clock 9 to 17 min), windows 7 to 22 h half-width. They pass because the builder's own error bars grow with them (honest), but such windows mask a lot of light (a 22 h half-window every 6.5 d hides about a quarter of the orbit around each primary). Likely cause: the builder's LOCAL last-year clock (non-linear timing) has a short baseline, so its period is loose. Design set: 140 of 608 OK clocks are local; their 3-sigma timing spread 100 cycles out is median 0.9 h (global clocks 0.03 h); 21 clocks exceed 6 h.
So the headline stays (the clock predicted every eclipse inside its window), but the builder is not uniformly sharper than the catalogue: for local clocks far from their year it is worse. Filed T206.

## T206 first look (6:51 pm; NOT blind, both fresh held-out sets already timed; `t206_hybrid.py`)
47 builder-clock stars, median |error| at held-out eclipses: builder 2.4 min, catalogue 7.7, hybrid (builder local phase + catalogue period) 2.3. Over 60 min: builder 5, catalogue 4, hybrid 2.
Hybrid repairs the four local-clock misses (188 to 222 min -> 9 to 19 min) but inherits catalogue period errors (TIC 177924710: catalogue 3,920 min off, hybrid 2,914, builder 2). So a blanket hybrid is wrong; the candidate rule is: hybrid only for LOCAL clocks, using the builder's own all-years period rather than the catalogue's. Next: expose the builder's global period for local clocks (v1c), score again here (still not blind), then test on a third fresh set before any adoption. Label: LIKELY.

## T206 v1c (6:53 pm; NOT blind; `clockbuild1c.py`, `t206_v1c.py`)
v1c keeps the local phase but predicts with the builder's own all-years period when v1 chose a local clock. 47 builder stars (15 local): median |error| v1 2.0, v1c 2.0 min; stars over 60 min v1 4, v1c 0 (the four: 61 -> 6, 188 -> 8, 221 -> 29, 222 -> 7 min). Small losses on a few (one 6 -> 23 min). LIKELY better; must be confirmed on a third fresh set with predictions locked before adoption. Window width for v1c not yet derived (needs eP_global propagation).
v1c window = PADF x wp / 2 + 3 hypot(eT0_local, n x eP_global): all eclipses inside the window for 47 of 47 stars (v1 also 47); median half-window 184 min (v1 187); for the 15 local clocks 200 min (v1 272, about 26% narrower, so less light masked). Still NOT blind.
