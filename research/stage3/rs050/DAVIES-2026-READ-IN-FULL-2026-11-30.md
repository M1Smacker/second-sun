# RS-050: Davies et al. 2026 (mono-cbp), read in full (Claude, 30 Nov 2026)

**Question (written first):** does it show anything that could raise P for 6 to 20 hour dips? **Cap:** 0.7 weekly points and 1 full paper. **Answer: no new test. Closed.**

**What was read:** arXiv 2604.09435v1 (https://arxiv.org/abs/2604.09435), the HTML page saved as text (`data/archive-cbp-2026-11-30/2604.09435.txt`): the abstract, every section (1 to 8), both result tables, Table 1, all figure captions, and Appendix A. **Not read:** the reference list and the pictures inside the figures. Numbers that only appear in the figures (such as the single squares of Figure 8) were not used. Their code was not reopened in this stint; our code run was on 28 Oct (`research/monocbp-b-lite-2026-10-28.md`).

## What the paper says (CONFIRMED in its text)
- **Search:** 512 binaries (morphology under 0.5, period over 7 d, median T about 10.2), 3,808 TESS-SPOC full-frame light curves in 30-minute bins, SAP flux, up to Sector 79. 7,176 events, 2,387 after the automatic checks, 1,647 labelled transit or ambiguous transit (T or AT). 1,084 of those were stellar eclipses. 13 needed closer checks, and 1 candidate was left (TIC 319011894, one event, not confirmed).
- **Smoothing:** cosine (12 d down to 1 d, until no periodic signal is left), then 21 biweight windows of 1 to 3 d. An event must appear in at least 18 of 21. The authors say this removes long transits, and that this cut has the largest effect on planted transits. Automatic checks remove as much as 67% of the planted transits at 0.1% depth and 1 d, mostly through this cut.
- **Planted transits:** 49,000 on upside-down light, 0.1 to 1 d and 0.1% to 1% deep. Recovery at 0.46% depth is 0.61 +/- 0.12 for lengths under 0.85 d, and 0.47 +/- 0.25 over 0.1 to 1 d. At 0.22% it is 0.43 +/- 0.13 and 0.33 +/- 0.20. At 0.10% it is 0.17 +/- 0.07 and 0.13 +/- 0.09. The errors are the standard deviation across lengths, not a confidence interval.
- **False alarms:** on upside-down light with no planted transit, 3,191 events in 3,808 light curves (0.84 each), 945 after the automatic checks. Then 28 T (0.007 each) and 520 AT (0.14 with T). The paper does not give planet recovery if only T is kept.
- **Shape check:** transit, sinusoid, two-part step and line, compared by AIC (a difference of 2). Long planted transits are often called steps, because the smoothing has changed their shape.
- **Cross-star check:** events within 0.1 d of each other in one sector are flagged if the group is a 3 sigma outlier. It costs planted transits a few percent.
- **Eclipses:** masked, not modelled. Old catalogue times had drifted for many stars, so the authors measured new ones (French et al., in preparation).

## What it means for P
1. **Smoothing: no new route (CONFIRMED for their tool, LIKELY for ours).** Their short windows lose long dips. That is the opposite of what our 6 to 20 hour dips need. It agrees with RS-038, which already had the 67% loss.
2. **Shape check by AIC: no new test.**
   - F4 priced our step flag: freeing every planet behind it gains at most 2.4 points (23 planets) and adds 113 upside-down alarms. A replacement would need to keep at least 95% of those 113 to be worth about 2 points (`research/fable-method/F4-VETTING-VOUCHING.md`).
   - Keeping only T cut their upside-down fakes by 97% (945 to 28), but how many planets that loses is NOT GIVEN. Their fakes are all kinds, not our step pool. So 97% is no evidence that our 95% bar can be met.
   - In our 28 Oct run on TOI-1338, their tool found 7 of 8 transits, and its shape check called 6 of them sinusoids and 1 ambiguous. Neither class is one the paper keeps as T or AT in that run (see that file for the details). The settings and light differed from the paper's. UNCERTAIN why.
   - A test that could add at most about 2 points cannot reach P 75. It is not filed.
3. **Fair comparison with our P: NOT TESTED.** Their stars are brighter, their light and planets are different, their recovery is per planted transit on upside-down light, and their final candidate list also needs a person. Do not place their 0.61 beside our 48.
4. **A correction to what we said about our own ideas:** they also use upside-down light for false alarms and for the planting test. It is not special to us. (The take at 7:04 am credited the Kepler team; Davies et al. use it too.)

## Cross-checks and limits
- The 512, 3,808, 49,000, 0.33 and 0.47 figures agree with our 19 Oct notes (B1, B4) and the 28 Oct run notes.
- This is one paper. It does not rule out other smoothing or shape checks.
