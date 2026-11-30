# RS-048, part 1: the three papers from the second ChatGPT report, read in full (Claude, 30 Nov 2026, 3:25 to 3:27 am)

**Plain verdict: found nothing that gives P a big gain. T16 is dropped, Cassese 2026 belongs in our lead checks, and Transit APP shows what our pixel trial (T167) must add.**

Ahmed's new rule (30 Nov) is to read papers in full. The same night I had judged these three from keyword hits and abstract pages. How each was read now: `research/tools/fetch_paper.py` saved the arXiv text, NASA's own text version was used for Transit APP, and all were read from start to end (Cassese including both appendices, without its reference list).

## 1. T16: Hartman et al. 2025, arXiv 2502.13792 (read in full)
Decision it feeds: should T16 light (sectors 1 to 13) be tried on our too-faint planets?
- CONFIRMED (III.3): the cleaned columns (EPD, TFA) come after a spline in time with **1-day knots**, then TFA with 200 template stars. The paper says any change on timescales **longer than 1 day** is filtered out of both columns, and that only the IRM columns should be used for slower changes.
- CONFIRMED (Table 3): the raw T16 columns are **usually noisier** than raw light from QLP (T16 lower for 28.8% of light curves) or TESS-SPOC (40.0%). QLP's Cycle 1 light is not corrected for nearby stars, which can make its noise look too low for faint stars. The 78.0% and 69.8% figures are for the cleaned columns.
- CONFIRMED (IV.3.2): "better than QLP for 62.8% of TOIs, better than TESS-SPOC for 44.9%" also uses the cleaned TFA columns, for TOIs. Their median recovered depth is 91% of the TOI depth. For 2.5% of the TOIs the T16 depth is less than 10% of the listed one.
- The paper compares single-sector light curves. Its eclipsing-binary and Cepheid examples use the undetrended columns. It has no test on dips of 6 to 20 hours.
- CONFIRMED: sector 8 camera 4 CCD 3 has sudden drops lasting up to 3 days. Sector 1, camera 2, CCDs 2 and 4 also have a high noise floor.
- LIKELY: a spline with 1-day knots also removes part of a 10 to 20 h dip. That is the same kind of loss that our c1a test had with short windows. NOT TESTED on our planets.
- **Correction:** the bound in `t16_reach.py` (at most about 1.3 P for 1.3 times the SNR) had already assumed an SNR gain that the paper does not show for our kind of dips. The true gain is LIKELY smaller.
- **Plan change: T16 is dropped from the P list** (it was "last option"). Wake it up only if a T16 release comes without the 1-day spline, or if we build our own cleaning of the IRM columns for another reason.

## 2. Asteroids: Cassese et al. 2026, arXiv 2601.02637 (read in full, with Appendices A and B)
Decision it feeds: can asteroid passes explain enough held dips to matter for P or T167?
- CONFIRMED: it models 10,610 star-sector files of 5,543 stars with 20-second data, in the ecliptic sectors 42 to 46 and 70 to 72. It copies **only SPOC's raw SAP light**. The authors say the results do not compare directly with products that had more corrections. So they say nothing certain about QLP, which is most of our planets' data.
- CONFIRMED: every one of these targets has asteroid light in an aperture. More than 95% have one pass within a pixel. About 50% of targets at magnitude 13 to 15 reach a 1% effect at some moment, and almost none brighter than 11. Passes over the background aperture can create **dips**, and passes over the star make bumps.
- CONFIRMED: the median disturbance lasts **2.17 hours**, with a long tail. Our shortest search box is 3 hours.
- CONFIRMED: known limits are missing objects (comets, undiscovered asteroids), WCS errors that shift the predicted time or height, and about 3% uncertainty from the asteroids' colours.
- The authors urge people who study single transits to use tools such as `jorbit` to rule out asteroids.
- LIKELY: this is not a big P lever for us. It matters most for faint stars in ecliptic sectors and for short dips.
- **Plan change:** T168 is filed, an asteroid check for any lead before it goes further (node 1.6). It is a safety check, not a gain in P. T167's known fakes do not need asteroids (the count passes without them). The asteroid pool was NOT counted, because the target lists hold no positions.

## 3. Transit-APP: Bryson and Kunimoto, draft of 15 April 2025, NASA NTRS 20250003461 (read in full, 3 pages)
Decision it feeds: does this pixel method say whether a held dip is real?
- CONFIRMED: it fits a simulated difference image for each nearby star, joins the sectors, and gives each star a **relative** weight compared with the other stars. No model covers an instrument fault or a change in the background. So it answers "which star?", never "is it real?".
- CONFIRMED: at high signal it can separate stars about 5 arcseconds apart in TESS. It does not work for saturated stars. A bright variable neighbour can fool it, more often in TESS. The authors have not yet studied its strength at low signal formally, and advise against using it blindly.
- **Plan change:** T167 keeps the two questions apart and adds a "none" model, a smooth change across the pixels. The measure is how much better the target star's shape explains the change than the smooth model does.

## Sources
[T16, full text](https://arxiv.org/html/2502.13792) | [Cassese et al. 2026, full text](https://arxiv.org/html/2601.02637) | [Transit-APP record, NASA NTRS](https://ntrs.nasa.gov/citations/20250003461)

# RS-048, part 2: other detectors (from 3:43 am)

Searched arXiv for single-transit detection on TESS and for 2026 circumbinary searches. mono-cbp (2604.09435) and the M-dwarf binary survey (2610.22625) were already in our notes. ExoVeil was new to us, and it is non-linear, so test A (A15) does not cover it.

## 4. ExoVeil: Priyanshu 2026, arXiv 2606.02778 (read in full, with Appendix A)
Decision it feeds: is a learned "predict the normal light" model worth testing on our too-faint planets?
- CONFIRMED (Table 2, 200 **quiet** Kepler stars, noise 29 to 84 ppm, 6-hour single dips): ExoVeil minus TLS in one-transit mode is **+12.7 points at 500 ppm, +1.7 at 1,000, +0.6 at 2,000, -1.1 at 5,000 and -1.7 at 10,000**. Our bench planets are 3,231 to 5,563 ppm deep (10th to 90th percentile, RS-039).
- CONFIRMED: the abstract's 32% at 1,000 ppm (Table 1, at 3 sigma, after a false-positive correction) used an earlier version of the model. Table 2 gives 98.4% at the same depth with the released model on its 200 quiet stars. The tables are not the same test, so neither number is a general recovery rate.
- CONFIRMED: the comparison counts a recovery within 0.5 d. It does not match the two methods' false alarm rates.
- CONFIRMED: the author's own look at its strongest new events found four kinds of fakes (after flares, rotation errors, data edges, stitching), and says the list is not a list of planet candidates. For TESS, all 47 known planets were found, but false alarms on stars without planets were not measured.
- CONFIRMED: it reads segments of about 500 points. Its package would need an install, which we have not decided on.
- LIKELY: no gain for our depths. Our light has much more noise and more edges than its quiet test stars. NOT TESTED on our planets.
- **Plan change: none. No build.** Its lesson matches ours: single-dip vetting needs more than the light curve (T167). It cites Hansen and Dittmann 2024 (AJ 168, 291), read in full below. **Correction (4:09 am): I first wrote here, and told Ahmed, that it uses pixel measurements beside the light. I had repeated ExoVeil's description. The paper itself adds spacecraft engineering measurements (pointing errors, temperatures, wheel speeds), not pixels.**

Source: [ExoVeil, full text](https://arxiv.org/html/2606.02778)

## 5. Hansen and Dittmann 2024, arXiv 2403.03427 (AJ 168, 291; read in full to the end of the data statement, 3:44 to 3:47 am; reference list not read)
Decision it feeds: would spacecraft measurements beside the light help us keep real single dips?
- CONFIRMED: 25 image-style neural networks work together on **Kepler** 30-minute light in 500-point windows (about 10.5 days), for planets with periods above 12.5 days and dips under 350 ppm. Our bench dips are about ten times deeper.
- CONFIRMED: on balanced test data, light alone was right **77.5%** of the time. Adding the best 5 engineering measurements made it **81.0%**, and the best 11 made it 81.1%. Those 5 are the mean pointing error in y and x, the spread of the pointing error in z and y, and reaction wheel 1. The gain is 3.5 points of accuracy, not a gain in planets at a matched alarm rate.
- CONFIRMED (VI): its injection test uses **one star** (KOI 1271, 1.48 solar radii, about 2,923 injections). The engineering measurements stay as they were. The main test needs at least 2 recovered transits and the right period, so it is not a single-dip test. The second test counts single transits, and the paper reports sensitivity down to about 3 Earth radii (about 350 ppm for this star). Neither test compares the method with and without the engineering measurements, or gives a false alarm rate on that star.
- CONFIRMED: it offers one new single-transit planet candidate, KOI 1271.02. Its favoured period (567 days) comes from matching another planet's timing changes, and the authors say the answer is not unique.
- Our own data: the nearest TESS ideas were tried twice. RS-032 (light-centre wobble) failed. RS-033 (2-second pointing, one sector) found little before dumps and advised against a 46 GB download.
- LIKELY: no build now. Its gain is small, at depths ten times shallower than ours, and for another spacecraft. NOT TESTED on our planets.
- **Plan change: none.** T164 (pointing records) stays closed.

Source: [Hansen and Dittmann, full text](https://arxiv.org/html/2403.03427)

## RS-048 closed (4:09 am)
Five papers were read in full: T16, Cassese, Transit APP, ExoVeil, and Hansen and Dittmann. **None shows a gain for our 3,000 to 6,000 ppm dips.** Two things changed: T167's "none" model and the asteroid check for leads (T168).
