# Census plan, version 2 (Claude, 10 Dec 2026, 7:05 pm), after the G1 hunt

Replaces the stage order of CENSUS-PLAN-2026-11-04.md (goal unchanged: the most stars where a planet would show). Waits for Ahmed's go per phase.

## Where we stand (CONFIRMED, files named)
- WHO is solved: Gaia DR4 eclipsing binaries on disk (data/gaia_dr4_cdn_2026-12-03): 172,199 with P over 5 d; 5,965 bright (G under 13), 5,658 with a TIC id (rs060).
- WHEN is the wall: Petrova masks eclipses by a clock (period, epoch, widths). DR4 clocks match TESS on only 52% of 173 pairs (rs060, "WHO only"). Our own TESS clock test T183 failed 7 of 30 (t183/RESULT-GATE2). Public lists give only 582 bright unsearched P over 5 d with clocks, 21 over 10 d (T139); the "ready" 495 are all 5 to 7 d (RS-046).
- G1 taught three missing checks: FIX 124 shared real dimming, T197 off-centre secondary eclipses, T198 pixel and neighbour check.

## Phases
0. Close G1 (1 to 2 days): audit Donnie 054 (15 provisional B hosts, T1 198 real vs 284 upside-down), compare with Petrova's 16, file lessons.
1. Clock builder (critical path, about 1 week): T189 timing test v2, preregistered, new stars; DR4 period only as a starting guess; pass 27 of 30 held-out eclipses. Fallback if it fails twice: Ahmed chooses between a small Census on known clocks or a data-driven mask with a planted-dip test before masking (the F-01 lesson).
2. Build the list (1 to 2 weeks, hundreds of GB QLP): clocks for the bright DR4 slow binaries plus TTC and CALNet; vet each binary; rank by reach x transit chance (T138) x period prior (7 d and up first, continuous viewing zones first); columns per CENSUS-SPEC-NOTE-2026-11-11. Target 1,000 to 3,000. **Added 14 Dec 2026 (RS-066, T203):** a 'timing third body' column from the triple flag (research/stage3/t200/triple_flag.py, after the clock builder times each binary's eclipses) and a Gaia DR3 acceleration-solution column (acc7/acc9; an NSS orbit with the EB's own period is the inner binary, not a tertiary). Flagged binaries are DOWN-RANKED by one priority step, never dropped (Martin, Mazeh and Fabrycky 2015: a strong tertiary can shrink the binary and destabilise inner planets; most TESS tertiaries are near-coplanar, which is milder). Their clocks must use the builder's local last-year clock. Flagged at about 4% (9 of 204 design binaries; Mitnyan et al. 2024: 3.8% of 3,553 TESS EBs).
3. Petrova 1.1 (overlaps 2): FIX 124, T197, T198, K (048n3) and Donnie T53 only if the T156 bench shows a gain; one audit; freeze.
4. Preregister, gates on a few hundred design star-sectors, Search window state (Ahmed decides the redesign), his go, run, plain verdict, vet tier 1 as in G1.

Estimate (UNCERTAIN): first Census search early to mid January. Expected yield at Kepler's rate about 1 to 2 planets present in 1,400 good targets (Nov estimate), so likely 0 or 1 caught.
