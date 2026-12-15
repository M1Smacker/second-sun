# Re-search 2 and G1: survivor triage (Claude, 15 Dec 2026, 2:16 pm)

**Plain verdict: found nothing.** No planet lead in either one-shot. Event times stay in `data\` (survivors_*_PRIVATE.csv).

## Counts
- Real tier-1: Re-search 2 66, G1 56. Removed by strict-period vet 11, by the trace's own-phase eclipse check 38. **Survivors: 73 events on 52 stars** (upside-down survivors 99).
- Literature first (lit_check.py, Harvard SIMBAD and VizieR mirrors; known-positive control TIC 286779918 found in Kostov 2026): every survivor star resolved, 0 INCOMPLETE. G1 stars are almost all Kepler KOIs and EBs; one Re-search 2 star (TIC 64832327) is a Kostov 2026 TGV quadruple.
- Published ephemerides (ephem_match.py: TOI, KOI, Kepler EB, TESS EB, Kostov times): **11 events match.**
  - **Positive control:** all 6 events on HD 191939 (TIC 269701147) match TOI-1339.02, a confirmed planet, within 0.4 h. Blind Petrova 1.1 caught a real transiting planet 6 times.
  - Kepler-953 b (confirmed) is caught once, plus 4 KOI false-positive or EB-primary times.
- Fold on published clocks (survivor_fold.py): **12 more events repeat (eclipses).**
- 50 left. 31 are deep (>= 5,000 ppm) on known EBs: eclipse-like, LIKELY eclipses on long or wrong periods, not checked one by one in pictures. Of those, TIC 307084249 has 7 dips of 12,000 to 26,000 ppm and only 1 SIMBAD reference, possibly an unpublished second eclipse family (an EB idea, not a planet).
- 19 shallow, checked on one picture sheet: 18 are noise, ramps by gaps, or the edges of big eclipses.
  - The 19th, **TIC 138638780** (KIC 6292925, Kepler EB and heartbeat star), S55: a clean 3 h dip of about 900 ppm. The Kepler check (kepler_check.py, 18 quarters, 22 ppm per point) finds nothing at that phase on the 13.61 d clock (186 ppm brighter) and no repeating single dips. **Not a lead.** The only loophole is an orbit that precessed into transit after Kepler; that would need a second TESS event.

## What the leads taught Petrova (tuning material)
1. The trace's own-phase eclipse check removed 38 of 122 real tier-1 events that the strict-period vet missed. Put it in the vet (build item).
2. 10 of the 50 unexplained events sit within 1.5 d of a deep dip in the same light: spillover beside big eclipses, a source of false alarms only in the real arm (upside-down eclipses are bumps). **A plain veto is rejected:** on a short binary every transit lies within 1.5 d of an eclipse, so it would delete real planets. The fix is better detrending next to eclipses, to be tested on the bench.
3. Positive control: HD 191939 c was recovered blind, 6 of 6. This is real evidence that Petrova 1.1 sees about 1,000 ppm, 4 h transits.
