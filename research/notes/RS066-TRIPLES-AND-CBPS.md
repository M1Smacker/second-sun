# RS-066: third stars and circumbinary planets (Claude, 14 Dec 2026, from 2:30 pm)
Decision: Census ranking rule for binaries with the triple flag (T203). Cap: 20 tool calls.

## Paper 1: Martin, Mazeh & Fabrycky 2015, MNRAS 453, 3554 (arXiv:1505.05749), "a possible fingerprint of a third star"
**Read:** full HTML, all sections (three offset reads by a fetch helper; quotes to be re-checked against the PDF before any outward use).
- Deficit: Kepler's transiting CBPs all orbit binaries with P > 7 d (7.4 to 40.1 d) while the Kepler EB median is 2.7 d.
- Mechanism: a wide inclined tertiary drives Kozai cycles with tidal friction that SHRINK a primordial binary (example 100 d -> 5 d); planets near the binary are destabilised or ejected; "most triple star systems evolving under KCTF are not conducive to hosting planets".
- Survivors biased "towards small masses, long periods and misaligned orbits"; misaligned planets may not transit every orbit.
- No period cut for 5 to 40 d binaries with a tertiary; a planet near the inner stability limit implies the binary did NOT shrink. The key quantity is tertiary STRENGTH (eq. 23: M3 / (a_out^3 (1 - e_out^2)^1.5)), not the mere presence of a third star (about 96% of sub-3 d binaries have one, Tokovinin).
- Caveats: qualitative, one example system, 36 runs.
**What it changes (Claude):** do NOT drop triple-flagged binaries. Our flag picks CLOSE, STRONG tertiaries (timing swings of 10 to 75 min over a few years means outer periods of years, not 100 AU). Those are exactly the configurations that shrink binaries and crowd the planet zone, so down-rank them (a ranking penalty, not removal), and keep their transits as normal leads; a planet there would be scientifically special (misaligned likely).

## Paper 2: Mitnyan, Borkovits et al. 2024, A&A (arXiv:2402.01486v1), new hierarchical triple candidates in the TESS northern CVZ
**Read:** verbatim abstract, Sects 1, 2, 3.1 (eqs 1 to 15), 3.2, 4 (all subsections, Tables 1 to 7), Sect. 5 up to its last paragraph; last paragraph of Sect. 5 and Appendix A (ETV plots) NOT read.
- 3,553 TESS EBs (FFI photometry, 8+ year-2 sectors); 351 picked by eye for non-linear ETVs; 135 fitted as triple candidates (3.8% of the survey); grades A/B/C with C "we do not recommend using the numerical results".
- Timing: polynomial fit to each minimum; primary and secondary O-C separately; no per-minimum precision stated; detection floor about 50 s.
- Outer periods mostly 100 to 800 d (partly TESS's observing pattern); outer period must be at most half the span for a confident solution; LTTE fit alone "does not show" a third body.
- Dynamical term switched on when A_dyn/A_LTTE > 0.25: for P1 > 5 d most confident triples needed it (28 of 41 combined solutions have P1 > 5 d, median 7.5 d) because A_dyn scales with P1^2/P2.
- **Gaia NSS lesson: 8 astrometric and 115 spectroscopic NSS matches were REJECTED because the Gaia period equals the EB period (or a multiple): Gaia sees the INNER binary.** So my RS/Block-7 reading "2 astrometric flags support a third body" is downgraded to UNCERTAIN until the NSS periods are read (Gaia archive was down).
- Mostly near-coplanar tertiaries; tertiary masses mostly under 1.8 Msun.

## Comparison with our flag (CONFIRMED arithmetic, LIKELY meaning)
Our T203 rule flagged 9 of 204 design binaries (4.4%); theirs 135 of 3,553 (3.8%, wider net incl. grade C) with a 50 s floor. Similar order: our flag is not wildly over-calling. Whether any of our 9 are in their 135: NOT TESTED (their stars are northern CVZ; ours mostly southern).

## RS-066 verdict and plan changes
1. Census rule: triple-flagged binaries are DOWN-RANKED (a penalty in the value score), never dropped; their events are vetted normally. A near-coplanar tertiary (the common TESS case) is less destructive than the Kozai case; a planet in a triple would be special.
2. Gaia NSS support needs the NSS PERIOD: only a period well above the EB period counts as a tertiary.
3. For P1 over 5 d, fit LTTE + dynamical terms together before calling any timing signal (adopt the 0.25 amplitude-ratio switch).
Stint: 6 tool calls of 20.
