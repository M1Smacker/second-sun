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
