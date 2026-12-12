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

## Paper 3: IJspeert et al. 2024 (A&A, doi 10.1051/0004-6361/202450507): NOT READ
Publisher page returned 403 to the reading helper; no arXiv id found in Donnie's notes (only 2506.05631, which is the TTC). Left UNCERTAIN; Donnie's notes cite it as the source of the 203-star reserve.
