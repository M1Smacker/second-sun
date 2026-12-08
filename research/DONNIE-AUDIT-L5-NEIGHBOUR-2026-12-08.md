# L5 neighbour: is the eclipsing binary real? (Claude, 8 Dec 2026, 4:17 pm)

**Verdict: the dips are real and repeat. Very likely an eclipsing binary. Not a planet, not circumbinary, and not unnoticed.** Donnie's work held up on everything re-checked. Asked by Ahmed.

Star: TIC 151267227 (Gaia DR3 5545411844161226240, Tmag 14.7), 31 arcsec from L5's star TIC 151267228.

## Checked by Claude, scripts in `research/l5-neighbour-check/`
- **CONFIRMED:** a search of sectors 7, 8, 34 (TGLC light) with no input period finds four dips, 6 to 8% deep, signal to noise 12 to 17, in both the PSF and aperture light. The same search on upside-down light finds none.
- **CONFIRMED:** those four dips alone give P = 15.14137 d. Its predictions in later sectors (raw pixels, not used to fit) show loss in the neighbour's pixel at 6 of 7 times (4.6 to 22.8 sigma): sectors 61 (2), 88 (1), 109 (2), 110 (1). The miss is one sector 88 time where both pixels brighten (an instrument effect, LIKELY).
- **CONFIRMED:** in PSF light the loss is on the neighbour (6 to 8%), not on L5's star (0.1 to 0.3%).
- **Limit:** a few shifted-time controls in raw pixels also show several sigma (sectors 61, 109, 110), so raw-pixel sigmas are optimistic.
- **CONFIRMED (VizieR, CfA mirror, 8 arcsec):** listed in Kostov+ 2025 table 2 (about 900,000 unvetted eclipsing binary targets). No row in VSX (18 Oct 2026), Gaia DR3 eclipsing binaries, or Prsa+ 2022 (sectors 1 to 26).

## Not settled
- No other telescope has seen an eclipse: **NOT TESTED.**
- The true orbit may be 30.28 d instead of 15.14 d: **UNCERTAIN.**
- A faint star hidden very close to the neighbour could be the real source: **UNCERTAIN** (TESS pixels are 21 arcsec).
- Donnie's size argument (companion too big to be a planet) was read, not re-derived.

Not re-checked: his other catalogue searches, difference images, SkyMapper and LCO coverage. Nothing sent or posted; Ahmed had parked it.
