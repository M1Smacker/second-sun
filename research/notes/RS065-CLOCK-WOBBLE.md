# RS-065: clock wobble round 2 (T200), eclipse timing with TESS (Claude, 13 Dec 2026, from 3:01 am)

Decision it serves: the design of the T200 discovery step (Donnie 058 parts 1 to 3, taken over by Claude while Donnie is offline). Cap 25 tool calls. Never counts toward P.

## Paper 1: Getley, Carter, King & O'Toole 2021, MNRAS 504, 4291 (arXiv:2104.12316), detectability of companions from ETVs
**Read:** full HTML verbatim (two offsets, all sections); Figs 5 to 10 only via captions.
- NOT injection into real Kepler times: N-body (rebound) eclipse times for 3 Kepler EBs (P 4.4, 8.1, 18.5 d), third bodies 0.5 to 500 Jupiter masses, 6 to 2000 d; then Kepler-like jitter added. Detection = visually acceptable fit with mass within 25 to 100% (no false-alarm statistic). Kepler timing errors used: 1.0 to 33.5 s; O-C jitter about 0.2 to 2.5 min.
- Eq. 1 (empirical): minimum detectable outer period DP = (59 e^2 + 12.1 e + 4.2) P_bin (about 4.2 binary periods for a circular orbit).
- Detections "increase significantly" at 100 d and beyond; ETVs "more sensitive to brown dwarf and stellar mass companions". TESS: periods above 27.4 d "unlikely" (one sector), work deferred.
- What it changes: no false-alarm method to copy; we must build a calibrated one (shuffled and phase-scrambled series), as brief 058 says. Their Kepler jitter (0.2 to 2.5 min) is the noise floor to compare our TESS residuals with.

## Paper 2: Borkovits et al. 2016, MNRAS 455, 4136 (arXiv:1510.08272), Kepler triples via eclipse timing
**Read:** verbatim Sections 2, 3, 4 and start of 5 (Table 2 to KIC 9007918); Secs 5.1 to 7 and Tables 3 to 10 NOT read (summary only, not relied on).
- Timing: folded template polynomial fitted to each minimum after a local 4th-order polynomial is removed (works "nearly perfectly" for primaries of detached systems).
- Model: O-C = cubic polynomial + LTTE + dynamical + apsidal terms.
- LTTE amplitude (eq. 8, days, solar masses): A = 1.1e-4 f(m)^(1/3) P2^(2/3) sqrt(1 - e2^2 cos^2 w2).
- Dynamical amplitude (eq. 12): A_dyn = (1/2 pi) (m_C/m_ABC) (P1^2/P2) (1 - e2^2)^(-3/2).
- **Spots "distort the primary and secondary ETVs in an anticorrelated way"; averaging primary and secondary cancels much of it.** Apsidal motion also moves primary and secondary in opposite directions. A third body moves BOTH the same way (secondary ETV must match primary in phase and amplitude: their validation criterion 2).
- Pulsators/oscillators flagged when primary and secondary ETVs differ significantly. Cubic term only with 3+ full outer cycles.

## Our arithmetic (CONFIRMED by algebra; inputs are illustrative)
Jupiter mass (0.001 Msun), binary 2 Msun, P1 = 10 d, P2 = 60 d, circular:
- A_dyn = (1/6.283)(0.0005)(100/60) = 1.3e-4 d = **11.5 s**.
- A_LTTE = 1.1e-4 x (0.001/2^(2/3)) x 60^(2/3) = 1.1e-6 d = **0.09 s**.
So for short outer periods the dynamical term is about 100 times the light-time term: the dynamical (tidal) route is the only one, as Donnie's ceiling table said. A 10 Jupiter-mass companion gives about 2 min.

## Design rules for the T200 discovery step (from these two papers)
1. Time primaries AND secondaries; build two O-C series.
2. Signal = the COMMON part (primary + secondary)/2; fakes from spots and apsidal motion sit in the DIFFERENCE (primary - secondary). Test: the planet model must fit both with the same phase and amplitude.
3. Fakes first on our data: measure common and difference scatter against formal errors on design binaries.
4. False alarms calibrated by shuffled and phase-scrambled series (no paper gives one).
