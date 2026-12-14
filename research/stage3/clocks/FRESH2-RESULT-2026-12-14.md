# Fresh clock test 2 (PREREG-fresh2.md): PASSED 28 of 28 (Claude, 14 Dec 2026, 6:49 pm)
Predictions locked first (commit "Fresh test 2: predictions locked before held-out download", sha256 9457b15a), then held-out sectors fetched and timed.
Testable 28, PASS 28 (gate 26 = 90%); untestable 2 (no primary timed in the held-out sector). Builder clocks 26, catalogue fallback 2 (both PASS).
Median |error| 6.2 min (catalogue clock 14.4 min); centre inside the window 28 of 28. The catalogue clock alone would pass 25 of 28.
Largest error 231 min, still inside its window (wide window: long eclipse and large timing error carried). Print of the catalogue count fixed (object dtype; it printed 1).
Together with fresh test 1 (29 of 30): 57 of 58 testable fresh binaries PASS. Builder cleared again as the Census clock source. Label: CONFIRMED.

## Caveat found the same minute (6:50 pm): 4 builder clocks passed only through wide windows
TIC 159026179, 254764557, 296268190, 347042557: builder period differs from the catalogue by 0.0006 to 0.0013 d; at the held-out sector errors 194 to 231 min (catalogue clock 9 to 17 min), windows 7 to 22 h half-width. They pass because the builder's own error bars grow with them (honest), but such windows mask a lot of light (a 22 h half-window every 6.5 d hides about a quarter of the orbit around each primary). Likely cause: the builder's LOCAL last-year clock (non-linear timing) has a short baseline, so its period is loose. Design set: 140 of 608 OK clocks are local; their 3-sigma timing spread 100 cycles out is median 0.9 h (global clocks 0.03 h); 21 clocks exceed 6 h.
So the headline stays (the clock predicted every eclipse inside its window), but the builder is not uniformly sharper than the catalogue: for local clocks far from their year it is worse. Filed T206.
