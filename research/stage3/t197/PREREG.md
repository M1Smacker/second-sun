# T197 secondary-eclipse finder: variants and adoption rule (written 13 Dec 2026, 12:10 am, BEFORE any bench score was computed)

Seen so far: tests pass (5 of 5, mutation NCYC=0 goes red); the run on 703 design stars was at 25 of 703 with 19 "found". No T156 trial or background alarm has been scored.

## Variants (fixed now)
- **V5**: as coded (ZSEC 8, ZCYC 5, NCYC 2, widths 0.5/1.0/1.5 primary width, pad 1.5).
- **V7**: same, but ZCYC 7 (each counted cycle must show the dip at the Petrova tier cut, so only dips that could alarm on their own are masked).
Both read the same finder output (z per cycle is recomputed for V7 by rerunning with ZCYC 7). Nothing else may change after scores are seen.

## Score (event-level emulation, score_t197.py; raw-light rerun required before any freeze)
R on T156 (equal-bin, real arm), flipped plants caught, real and flipped background alarms (planets-bench background, option B).

## Adoption rule (fixed now)
A variant passes if: R drops by at most 0.5 points (the Tree fairness allowance), flipped background alarms do not rise, and real background alarms fall. Among passing variants, adopt the one with the larger real-alarm drop; tie goes to V7 (masks less). If neither passes: T197 fails as built and is reported as a fail; no third variant is tuned on these scores.
