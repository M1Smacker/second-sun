# Two open odd dips: Killed or Could be (Claude, 9 Dec 2026, from 12:42 am)

Asked by Ahmed: "check both of these to the max until u can give a clean verdict." Both stars are clean design stars (`design_seen 1`, not scene-quarantined). Scripts were in the session scratchpad and are summarized here. Data: local light files under `data\g2\`, plus one TESScut download (below).

## Event 2: the 045 "untouched cut driver" (TIC 233390838, Tmag 9.5, sector 84)
**KILLED: it is the binary's own secondary eclipse.** CONFIRMED.
- Recovered from Donnie's 045 receipts (`work\045\anchored\...\2-note2-fair-cuts.json`, host ordinal 13): centre BTJD 3607.153, about 5,334 ppm, mono z 62.1, SPOC 2-min sector 84.
- Catalogue clock P = 12.8955415 d, T0 = 1718.051206: the event sits at phase **0.4926**.
- Folding 13 sectors of SPOC 2-min PDCSAP light: the deepest phase bins are at 0.4938 (9,652 ppm) and 0.9938 (8,596 ppm), so the primary and secondary eclipses are both about 0.006 in phase off the catalogue clock.
- At the event phase, every orbit from sector 75 on shows the dip: 11 of 11 crossings, 5,666 to 6,643 ppm. It is shallower in sectors 15 to 57 (708 to 1,980 ppm): LIKELY the window drifting onto the eclipse as the clock error grows. NOT TESTED: the eclipse depth itself changing.
- **Why Petrova let it through:** the 045 clock row carries `phs = 0.0`, so no secondary eclipse was masked at phase 0.5. This is the known second-eclipse gap (T190, the "second-eclipse fix"). This star is one more real example for T190's test.

## Event 1: the 043B odd dip (TIC 66668289, Tmag 11.2, sector 97, QLP and cutout)
Event: BTJD 3987.457, 12 h, about 2,850 ppm (Donnie's cutout photometry, SNR 8.3).
- Two earlier SPOC sectors (4, 31) show no eclipse deeper than 1% at the catalogue period of 13.926 d. The binary's eclipses are shallow or absent there.
- The event is **0.83 d before the end of sector 97 data** (data end BTJD 3988.29). The right flank is short.
- QLP products, local linear-flank depth over 12 h, ranked against all 404 same-sector windows:
  - SAP: 4,028 ppm, 18 windows as deep (z 1.0).
  - SYS_RM: 2,834 ppm, 20 windows as deep (z 0.7).
  - **DET_FLUX (QLP's own detrended light): 277 ppm, 13 windows as deep (z 0.8).**
  - In QLP light the event is ordinary.
- **Same-detector test** (TESScut 41 x 41 pixels, sector 97, camera 2, CCD 3; frame background is the median of the faintest 30% of pixels; 3 x 3 aperture; same linear-flank statistic; 457 windows):
  - Target, 3 x 3 aperture: 5,015 ppm, but **61 of 457 windows are as deep**.
  - Target, 5 x 5 aperture: 5,743 ppm, 66 of 457 windows as deep.
  - **Other stars in the same patch: 8 of 11 dim at the same time (z 3 or more)**, the faint ones by 1% to 11%. The frame background barely moves (-0.22 e/s), so a shared sky, focus or pointing effect at that time is the LIKELY cause.

## Verdict, Event 1: **KILLED. It's a shared detector effect near the end of sector 97, not a dimming of the star.**
- CONFIRMED: most stars on the same detector patch dim at the same moment (8 of 11).
- CONFIRMED: in QLP's own detrended light there is no dip (277 ppm, 13 of 404 windows as deep). In raw pixels about 13% of the sector's windows are as deep.
- CONFIRMED: no repeat. The earlier sectors show no matching event, and Donnie's sector 108 test found nothing.
- Caveat: my background is a simple median, so the faint stars' percentages are inflated. That does not change the result: the dip is shared and ordinary for this sector.
- This is the same-detector control that Donnie's 043B report marked NOT TESTED.

## Bottom line
**Both are KILLED. No circumbinary lead is open outside the sealed clues (S1 to S4) and the unsearched post-G1 stars.**

## Downloads
- TESScut, sector 97, 41 x 41 pixels around TIC 66668289, from MAST. 774,420,480 bytes. Saved at `data\odd-dip-check-2026-12-09\`.
