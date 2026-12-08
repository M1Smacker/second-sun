# NASA TESS-SPOC call: rebuilt list v2 (8 Dec 2026, Claude, for Ahmed)

Deadline: December 15, 2026 (NASA notice re-read live 8 Dec). Ahmed submits himself; nothing sent by Claude. **SENT by Ahmed (reported 9 Dec 2026, 12:01 am).**
Form: https://forms.gle/tLmiyNUmpUk49Ups9 (notice: https://heasarc.gsfc.nasa.gov/docs/tess/notice-of-call-for-community-requested-targets-expanded-tess-spoc-ffi-light-curve-processing.html)

## Upload
`data/nasa-call-rebuild-2026-12-08/NASA-TESS-SUBMIT-v2.csv`, header `TIC`, 250 rows, sha256 95aa864a9cf0737e163f4492448ea5098fad302563d8dccd0d2b3349d5d643be. Replaces Donnie's v1 (4 stars in common).

## Title (if asked)
Second Sun: TESS-SPOC FFI light curves for a circumbinary planet search

## Justification (paste)
I'm searching TESS data for planets that orbit both stars of an eclipsing binary. The known transiting circumbinary planets all orbit binaries with periods longer than about 7 days, so every target on this list has a catalogued binary period between 7 and 40 days and a TESS magnitude of 12 or brighter. By my projection, each one falls on a TESS detector in at least two sectors between 97 and 134. A circumbinary planet's transits shift in time and depth from one crossing to the next, so one sector rarely shows more than one of them. More sectors with a consistent SPOC reduction would give me a chance to catch repeat crossings and to compare them with the QLP light curves I already use.

The CSV is in priority order, brightest first. A partial list would still help: please work down from the top and process accepted stars in any sector where they are observed. If a star is already part of the standard selection, there is no need to process it again.

## Justification, humanized (8 Dec 2026, 11:56 pm; use THIS one)
I'm searching TESS data for planets that orbit both stars of an eclipsing binary. The transiting circumbinary planets known so far all orbit binaries with periods longer than about 7 days, so every star on my list has a catalogued binary period between 7 and 40 days and a TESS magnitude of 12 or brighter. By my projection, each one lands on a TESS detector in at least two sectors between 97 and 134.

The transits of these planets change in timing and depth from one crossing to the next, and one sector rarely catches more than one. SPOC light curves, reduced the same way across more sectors, would give me a chance to catch repeat crossings and to compare them with the QLP light curves I already use.

The CSV is in priority order, brightest first. Even part of the list would help, so please work down from the top and process accepted stars in any sector where they're observed. If a star is already in the standard selection, there's no need to process it twice.

## How it was built (script `research/nasa-call/rebuild_list.py`)
- Pool: our 1,759 R1 hosts with binary period 7 d or more (catalogue columns only, no light opened) plus Donnie's 5 public 7 d+ binaries: 1,764.
- Dropped: 8 scene-quarantine ids, Tmag above 13.5, TIC contamination ratio 0.5 or more, fewer than 2 on-chip sectors 97 to 134 (tess-point 0.9.5, Donnie's pointing file, which matches NASA's live table exactly for sectors 108 to 121; 15 px rim). Eligible 1,155.
- Rank: 7 to 40 d first, then brightest. First try ranked by sector count and put 97 stars on one CCD (pole zones); amended before choosing.
- Result: 250 stars, all 7.04 to 39.73 d (153 at 10 d or more), all Tmag 12 or brighter; 219 g2, 20 g1, 7 g3, 4 public; 1,092 on-chip star-sectors; at most 16 on one CCD in one sector.
- Existing products (MAST query, 8 Dec): of 307 on-chip star-sectors in sectors 97 to 110, only 13 already have a SPOC or TESS-SPOC light curve (LIKELY: recent sectors may still be in the release queue).
- Fences: nominating a star opens no light; the G1 sealed run reads only frozen data. Star ids are not private (Ahmed, 14 Nov).

## Checked by a second script
250 unique digit ids, LF endings, every id traced to r1_targets or Donnie's audit with period 7 d or more, 0 quarantined.

## Not checked
Live Google Form fields (sign-in needed). Whether NASA's default 4x selection already includes these stars for future sectors (a nomination is then just insurance).
