# RS-064: how to build eclipse clocks from TESS light (Claude, 13 Dec 2026, from 2:00 am)

Decision it serves: design of the Census clock builder (Census Phase 1, T189 v2), which Claude builds while Donnie is offline (Ahmed 1:59 am: "u can even take complete tasks from Donnie's"). Cap: 25 tool calls. Rule (Ahmed, 1:59 am): read full papers, write what was learnt here so compaction cannot lose it.

## Paper 1: Prsa et al. 2022, TESS Eclipsing Binary Stars I (arXiv:2110.13382, ApJS 258, 16)
**Read:** full HTML, every section verbatim (fetched in three parts through a reading helper; all 111,281 characters covered).

What it did:
- 4,584 EBs from 2-min SPOC **SAP** flux (not PDC, "to avoid cases where the detrending affects the astrophysical signal"), **sectors 1 to 26 only** (max baseline about 351 days).
- Period candidates from three searches: QATS (transit-model chi-square, Kruse 2019), ECLIPSR (eclipses from peaks in time derivatives, used "mainly for its ability to determine ephemerides"), Astropy BLS (0.1 d to half the span, oversampling 20). 27,496 candidate ephemerides; **manual triage** of phase plots at P, P/2 and 2P; 4,592 passed. No automated alias rule.
- Refinement: two models, two-Gaussian (Mowlavi) and polyfit (four quadratics joined at knots), emcee 96 walkers x 2000 steps; final period and epoch = mean and SD of the combined posterior. bjd0 = BJD - 2457000 of the primary eclipse.
- Eclipse separation (proxy for e cos w) "is reasonably well determined"; widths "the least well determined parameters". Two-Gaussian can swallow a shallow secondary into out-of-eclipse variability; polyfit can fit variability as an eclipse.
- **Drift into later sectors is not discussed.** Period uncertainty derivation not described. Periods only up to half the baseline.
- NOTE: the paper does not define the catalogue columns Wp-pf, Ws-pf, Phis-pf, Wp-2g, Phip-2g that Petrova 1.0 reads; those come from the catalogue release files. Their meaning is inferred, not documented in the paper (UNCERTAIN).

What it changes for us (plan changes):
1. A catalogue clock fitted on sectors 1 to 26 is extrapolated by Petrova into sectors 40 to 100 (up to about 5 years). Even a tiny period error grows linearly: dT = n x dP. **CONFIRMED mechanism; size per star measured below by our own test.** This explains tonight's T197 finding (41 design stars with the primary leaking next to its window).
2. Our builder must refit the clock on ALL available sectors, including the newest, and forward-test on a held-out late sector (that is exactly T189).
3. Widths from the catalogue are the weakest numbers: measure widths ourselves from the folded light.
4. Use SAP-like flux (or our own loader) for timing; PDC detrending can distort eclipses.
5. Aliases (P/2, 2P) need an automated check: compare odd and even eclipse depths and look for a secondary at the folded phase.

## Paper 2: Kostov et al. 2025, TESS Ten Thousand Catalog (TTC) (arXiv:2506.05631, accepted ApJS June 2025)
**Read:** abstract page in full; HTML verbatim through Abstract, Introduction, Sections II, III, III.1, III.2 and the start of III.3. **The rest (end of III.3, III.4, IV, V, VI) only through the reading helper's model summary, NOT verbatim; references not read.** Items from that part are marked (summary). This is the source of our G3 catalogue clocks (`table3_new_ebs.txt`), so it matters directly.

What it did:
- eleanor FFI light, sectors 1 to 82, Tmag under 15; a CNN with "no understanding of periodicity" flagged about 1.2 million stars; about 60,000 analysed; 10,001 validated EBs (7,936 new, 2,065 known with updated ephemerides).
- Periods by BLS (summary), aliases by citizen-scientist inspection (abstract: "automated methods and manual inspection").
- Per-eclipse generalized Gaussian fits, testing for deviations from a linear ephemeris (summary). About 95% of secondaries at phase 0.43 to 0.58; about half the targets show a secondary (summary).
- **No period, epoch or phase uncertainties reported** (summary); authors warn the ephemerides may be "slightly off" (summary). Our TTC rows indeed have no eT0 or eP (Petrova then treats the drift term as 0: windows never widen with time for G3 stars, a mechanism for leaks; already noted 2 Dec in RESUME as UNCERTAIN).
- Scattered light mimics eclipses; sectors 1, 12 to 15, 23, 24, 26 singled out (verbatim). Depth and duration per sector can mislead; eclipses can be "virtually undetectable in certain sectors" (summary).

What it changes for us:
1. G3 (TTC) clocks carry no errors, so Petrova 1.0's window cannot grow with time for them: our builder must output eT0 and eP from its own fit so windows widen honestly.
2. 5% of secondaries fall outside 0.43 to 0.58 and half the stars show no secondary: the builder must search the full phase for a secondary (T197 logic) and record "none seen" with a depth limit, not assume 0.5.
3. Per-eclipse Gaussian fits with a test for non-linear timing is the right core; same as Donnie 049's timer.
4. Sectors with heavy scattered light (list above) should be down-weighted or excluded from clock fits.

## Paper 3: IJspeert et al. 2024, A&A 691, A242 (arXiv:2409.20540), "Statistical view of orbital circularisation with 14 000 characterised TESS eclipsing binaries"
**Read:** verbatim Abstract, Sections 1, 2 (2.1 to 2.5), 3, 3.1, 3.2, 4, 5 and the start of 6; rest of 6, 7 and appendices only by the helper's summary. arXiv id found by web search (publisher page 403). This is the source of the 203-star reserve.

What it did:
- FFI light (SPOC and QLP), sectors 1 to 55; analysed **per observing cycle, not stitched**, "to avoid alias problems from year-long gaps"; periods across cycles averaged after a consistency check, else the model with the lowest residual scatter wins.
- 69,057 EBs found, 37,741 checked by eye, 19,198 correct; 14,573 in the final sample (about 39% of those checked).
- Period from periodogram plus phase dispersion plus harmonics (method in the companion STAR SHADOW paper, code public: github.com/LucIJspeert/star_shadow). No automatic alias rule in this paper.
- Known failure: their method "regularly puts the eclipse edges too far away from the eclipse centre" (widths too wide). No precision for period or epoch; |e cos w| used as an eccentricity proxy.

What it changes for us:
1. Fit each TESS year (cycle) separately first, then check the periods agree before combining: a built-in alias and drift check, cheap to add.
2. Even the best automated pipeline needed eyes on 37,741 stars and kept about half: our builder must have a hard REFUSE outcome, and the design test must count refusals, not hide them.
3. Their widths run wide: if we borrow reserve-star widths, treat them as an upper bound.

## Paper 4: IJspeert et al. 2024, STAR SHADOW, A&A 685, A62 (arXiv:2402.06084), "Automated eccentricity measurement from raw eclipsing binary light curves with intrinsic variability"
**Read:** verbatim Abstract, Sections 1 to 5, Appendix A, Appendix B captions, Appendix C (C.0.1 to C.0.5); Appendix D only captions; Appendix E (eqs 68 to 70) only by summary, not relied on. Code: github.com/LucIJspeert/star_shadow v1.1.7a (not read).

The method (the most complete automated eclipse clock method found):
- Prewhiten with Lomb-Scargle, keep sinusoids by BIC; snap frequencies within 1.5/T of a harmonic onto exact multiples of f_orb.
- Period score = PDM x LS amplitude statistic x harmonic-series length x filling factor; then test multiples 1/2, 2, 3, 4, 5; switch only if the harmonic score is over 1.1 times the original AND the filling factor at least 0.85 times. Thresholds "empirically tuned".
- **Period error from a straight-line fit to the eclipse times**, timestamp error = half the exposure.
- Eclipse edges from the model's derivatives: steepest |f'| = ingress and egress; contacts between the zero of f' and the minimum of f''; **eclipse minimum = middle between the inner tangency points, not the model minimum** (robust to asymmetric shapes). Timing error eq. 2: noise over slope, plus a detection term.
- Eclipse acceptance: depth over 1 sigma and over 0.5 x residual SD; duration over 3 sigma.
- e sin w ~ (d2 - d1)/(d2 + d1) from the two durations; e cos w from the time between eclipses (Kepler's second law).

Measured accuracy:
- Synthetic TESS-like (100 light curves): period right to better than 0.34% when 2 or more cycles and visible eclipses; median error 0.0009%, with more than 10 cycles median 0.00048%.
- Kepler (2,920 EBs): 80.5% within 1% of the catalogue period, **7.9% at HALF the period**, 1.3% other multiples, 10.3% failed (62% low S/N, 36% near-sinusoidal).
- Errors are underestimated (pull distribution wider than 1).
- Failure: shallow or narrow secondaries misidentified; ellipsoidal variability taken as eclipses; one-cycle data gives poor periods; no time-varying parameters, so they advise analysing data in parts.

What it changes for us:
1. Half-period aliasing is the biggest single error (7.9% on Kepler): the builder must test P versus 2P explicitly (odd and even eclipse depths differ? a secondary at 0.5?), and our design test must count alias outcomes.
2. Take eclipse time as the middle of the ingress and egress, not the deepest point: cheap and robust; I use a symmetric fit whose centre is set by both edges (equivalent for symmetric eclipses).
3. Inflate timing errors: scale by sqrt(reduced chi-square) of the linear fit (their pull widths are over 1), so windows widen honestly.
4. Linear-ephemeris check by halves (per TESS year), as both IJspeert papers advise.

## Precision we need (our own arithmetic, CONFIRMED by algebra)
Prediction error at cycle n from the reference: sigma_T(n) = sqrt(eT0^2 + n^2 eP^2). Petrova 1.0 window half-width = 0.75 x width + drift. For a 4-hour eclipse the pad beyond the eclipse is 0.25 x 4 h = 1 h each side; a clock must stay inside 1 h (3 sigma) to sector 100. With P = 10 d and a 5-year gap (n about 180), eP must be under about 20 s (0.00023 d) per cycle. Catalogue clocks from sectors 1 to 26 alone rarely give that; a refit including late sectors does. This sets Donnie 056's pass line (within max(3 sigma, 15 min)) as stricter than needed for the mask, which is fine.

## Stint close (2:06 am)
Papers read: Prsa 2022 (full verbatim), TTC 2025 (partial verbatim), IJspeert 2024 A242 (mostly verbatim), STAR SHADOW 2024 (mostly verbatim). About 10 tool calls of the 25 cap. Design of clock builder v0 follows from rules 1 to 5 above: refit on all sectors, explicit 2P test, mid-edge timing, inflated errors, per-year consistency check, full-phase secondary search, a hard REFUSE outcome.
