# RS-049: can light built from the pixels lower our slow noise? (Claude, 30 Nov 2026, read 4:14 to 4:16 am)

**Plain verdict: nothing in the paper shows better light for our dips. But better light is the only open lever whose upper bound is above 3 points, so it gets one small test with rules written first (T169).**

## Our own data first
- Too faint is the biggest lost pool, 23.4 points. Better light for every crossing in every sector, at SNR times 1.2, 1.3 or 1.5, would detect at most 4.4, 7.0 or 10.6 more points. That is about 3.3, 5.2 or 7.8 points of P if 74% reach tier 1, as today. These are upper bounds that ignore new alarms (`rs048/t16_reach.py`, its last column).
- Of the 232 too-faint planets, 156 have their best crossing in QLP light (read from `x4-*.jsonl`).
- Earlier light tries: TGLC from MAST was not quieter (0.97, 13 star-sectors); QLP from sector 94 looks quieter (LIKELY). T16 was dropped tonight. Nobody here has built its own pixel light.

## Hattori et al. 2022, `unpopular`, arXiv 2106.15063 (read in full with Appendix A; the reference list was not read)
Decision it feeds: is a pixel model worth a test on our stars?
- CONFIRMED (II, II.3): each pixel is predicted from distant pixels on the same CCD (ridge regression), and the part it predicts is removed. A star's own changes should not be in distant pixels, but the authors say the model can still overfit and remove part of a real signal.
- CONFIRMED (II.3, III.5): the light is split into sections, and each section is predicted from the others. This protects signals **shorter than a section**. They use 100 to 200 sections a sector, which is about 3 to 6 hours each. **Our dips last 6 to 20 hours, so this setup would not protect them.** The original Kepler version also left out points around each predicted point; `unpopular` does not.
- CONFIRMED (III.3, III.5): 256 predictor pixels, an 11 x 11 square left out, and random predictors worked as well as their other choices. Every setting was chosen by eye. For 30-minute light they suggest 100 x 100 pixel cutouts, about 250 MB each.
- CONFIRMED (IV.2): for TOI-172, one 9.48-day planet in one sector, the noise over 1 hour was 356 ppm against 367 ppm for another pipeline (eleanor). The authors say **not to read this as better**. The depths were similar, but only after the background subtraction. They say deep dips may need masking.
- The paper has no test on planted planets, no comparison of noise with QLP, and no 6 to 20 hour test. It says it is not made for faint transits.
- LIKELY: a version with one-day sections and a one-day gap would protect our dips, but it would be weaker at removing noise. NOT TESTED on our stars.

## Plan change
**T169 is filed** (node 1.5) with its rules in `research/stage3/t169/T169-PREREG-2026-11-30.md`, before any of its cutouts was downloaded. A fail closes the pixel-light route for 30 and 10 minute light.

## Sources
[Hattori et al. 2022, full text](https://arxiv.org/html/2106.15063). One standard web search found it. Its other results were not opened or used.
