# Clock builder v1: fresh 30-star mask test, RESULT (Claude, 14 Dec 2026, 3:20 pm)

**Plain verdict: GATE PASSED, 29 of 30 testable stars (needed 27).** Preregistered in PREREG-fresh.md (2:10 pm, before any fresh light); predictions committed and hash-locked at 99e8e73f (sha256 faa8f6e2...) before the held-out sector was downloaded; `measure` asserted the hash.

| | stars | pass |
|---|---|---|
| builder clock (status OK) | 21 | 21 |
| catalogue fallback (builder refused) | 9 | 8 |
| all | 30 | 29 |

- Untestable 0. Eclipse centre inside the predicted window 30/30.
- Median timing error: builder-or-fallback 2.6 min, catalogue clock 3.6 min; on the 21 builder stars 1.8 min vs catalogue 3.5 min.
- One star where the catalogue clock would have FAILED (off by 186 min) the builder got right to 1.8 min. Catalogue alone would pass 28/30.
- The single failure: builder refused (TTC fallback), catalogue off by 175 min. The refusal itself worked as designed (no bad builder clock issued); the catalogue clock is the weak link there.
- Bug caught before predict: held-out sector range used MJD minus 2457000.5 instead of MJD minus 56999.5 (fixed in 4b, commit before predictions).

**What it means (LIKELY):** on fresh stars, never seen, the v1 builder's windows hold for the eclipse a sector later, and it refuses rather than guessing when it can't time a star. This clears the builder for the Census list (mask windows), which the v0/v1 design-gate timing failures (14/20, 17/20, a stricter timing test) had blocked. Those verdicts stand as filed; this is the mask gate Ahmed chose at 2:00 pm. Small sample: 30 stars, one gate; a 90% binomial lower bound on 29/30 is about 85%.
**Plan change:** the builder becomes the Census clock source (T201 fifteen fresh can use it); Petrova 1.1 package decision still waits for Codex 059's raw-light numbers.
