# Census batches 3 and 4 (Census Petrova 1.1, p11_fix114_d65_ramp05): found nothing (Claude, 14 Dec 2026, 11:52 pm)
Batch 3: 38 stars, 297 groups, guard 0 problems; real tier-1 2, upside-down 1. Batch 4: 408 groups, guard 0 problems; real tier-1 9, upside-down 1.
Every real tier-1 event is 1B only because the star has one usable product (c8_n 0, frozen rule), not because of D6-5.
Tools: `periodic_vet.py` (eclipse repeat), `lead_check.py` (binary phase, fold, scattered-light flags), `lead_local.py` (hourly light in every product).

| Star | Event | Firm answer | Evidence |
|---|---|---|---|
| TIC 134902657 | 5 events, 3 to 4% deep | eclipses | all repeat on 12.3745 d (light period 24.75 d; catalogue 18.11 d is wrong, so they were never masked) |
| TIC 319011942 | 2 events, 15% deep, SNR 206 and 208 | eclipses | 13.021 d apart = 2 x 6.51 d (catalogue 6.5136 d) |
| TIC 219701656 | S64 3054.794, 5,470 ppm (TESS-SPOC SAP) | SAP-only systematic | CORRECTED 15 Dec 12:09 am: QLP was never searched ('no safe windows'); the dip is in the TESS-SPOC SAP flux only; the corrected PDCSAP of the same pixels reads +0.23% at that time (flat from -18 h to 0 h); 12.1 h before a momentum dump; sky background 1.5x normal and falling until 3 h before |
| TIC 270369846 | S71 3253.076, 8,224 ppm (TESS-SPOC SAP) | SAP-only systematic on a variable star | QLP not searched ('no safe windows'); corrected PDCSAP shows the star 1.2% BRIGHTER at that time; star swings about 1% in hours; 12.3 h before a momentum dump |
| TIC 160602429 | S55 2818.363, 13,532 ppm, SNR 7.0 | stellar variability | light swings -1.5% to +2.4% within hours; a deeper trough 10 h earlier |
| TIC 437037262 | S34 2247.460, 2,248 ppm (SAP only) | ordinary fluctuation | sky background flat (1,058 to 1,061); with eclipses removed the same sector has 3 other 6 h dips as deep; PDC shows only 925 ppm |

Upside-down: batch 3 TIC 144766817 (1 event, not periodic), batch 4 TIC 237957506 (periodic, eclipse-like). Labels: CONFIRMED (counts and light values above).
Plan change: none new; the wrong-catalogue-period leak (134902657) is the same one vet 1 already catches. FIX 128 (ramp clock from the end of scattered-light flags) still motivated by batch 1's TIC 219807735 only.

## FIX 128 tested and REJECTED (11:54 pm)
Rule tested: hold a tier-1 event within 0.5 d after a TESS scattered-light flag (quality bits 2048, 4096, 32768) ends (`straylight_ramp.py`).
Seen G2+G3 tier-1 (Petrova 1.0 dev runs): held real 15 of 123, upside-down 5 of 70 (12% against 7%), so it does remove false alarms.
Cost: 4.1% of clean observing time (2.6% at 0.25 d), 400 G2 files. Decisive: the known planet TIC 172900988 b's two Sector 21 transits sit 0.09 d and 0.10 d after QLP scattered-light flags end, so the rule would hide the only real planet we have. REJECTED. Batch 1's TIC 219807735 stays handled by lead checks (its light shape: starts low at the first clean point and climbs for 9 h, no ingress). CONFIRMED (counts).

## FIX 129 (momentum-dump zone 0.5 d -> 0.6 or 0.75 d) tested: NO GAIN, not adopted (15 Dec, 12:09 am)
Motivated by both SAP leads sitting 12.1 h and 12.3 h before a dump (zone ends at 12 h). Seen G2+G3 tier-1: 0.5 to 0.6 d before a dump real 2 of 123, upside-down 2 of 70; 0.5 to 0.75 d real 6 of 123, upside-down 3 of 70 (same rate). Known planet transits are 37 to 194 h from a dump (unaffected either way). `dump_edge.py`. CONFIRMED (counts).
Note: pdc_snr passed both SAP leads (9.1 and 6.2) although the hourly PDCSAP shows no dip; why the PDC check measures a dip there is NOT TESTED yet (filed as a question).

## FIX 130 ADOPTED into Census Petrova 1.1 (15 Dec, 12:11 am; label p11_fix114_d65_ramp05_pdc1h)
Defect: the v7 PDC check (a SAP-only dip must show in the PDCSAP flux of the same file) took the best PDCSAP SNR within +-(dur/2 + 0.1 d). For both batch 3 SAP leads it matched a different feature 4.8 h away (SNR 9.13 and 6.17); at the dip itself PDCSAP read -3.05 and -7.80 (brighter). Fix: match within +-max(1 h, dur/4); tag v7w.
Test (seen G2+G3 tier-1 SAP-product events, `pdc_window.py`): drops real 2 of 7, upside-down 0 of 2. Known planet unaffected (its transit is a QLP PDC event, not SAP-only). T156 bench NOT rerun (hunt mode).
Batch 3 after re-running the PDC pass: real tier-1 0, upside-down 1. Batch 6 ran with the old check (re-run its PDC pass); batches 7 on use FIX 130.

## FIX 131 (refused clock falls back to the light-measured ephemeris) tested: REJECTED in this form (15 Dec, 12:19 am)
Mechanism found (`seed_check.py`): 7 of 25 refused clocks in batches 1, 3, 4 use a seed ephemeris whose fold at the eclipses is under 30% of the light's own (e.g. TIC 299377596 209 ppm vs 138,410 ppm), so the mask blanks empty time and the eclipses leak to tier 1 (they are then caught by `periodic_vet.py`, so nothing slips to a claim; the cost is checking time).
Fix tried: on REFUSE use periodcheck's BLS P, T0. Failed its own test: for TIC 134902657 the BLS period is not stable (24.749 d in one run, 21.838 d in the next) and the new clock lands 47 to 244 h from all five leaked eclipses. Reverted. A real fix needs a stable period (for example the periodic_vet repeat period, 12.3745 d here, plus an eccentric secondary); filed as a build item, not adopted.

## FIX 131b ADOPTED (partial) in the Census clock step (15 Dec, 12:29 am; `fallback_clock.py`, wired in `clocks.py`)
On a REFUSED clock whose seed fold is under 30% of the light's (and the light's over 2,000 ppm), use the light-measured clock: candidate periods = BLS top 6 peaks x 0.5, 1, 2; keep the one whose primary + measured-secondary windows hold the largest share of clearly eclipsed points (masked time breaks ties); secondary phase measured from the fold.
Switches on for exactly the 7 of 25 refused stars with a missing seed (batches 1, 3, 4), none of the other 18. TIC 134902657: leaked eclipses masked 3 of 5 (was 0 of 5); with the full light (no QLP-119 switch) BLS gives 24.7491 d + secondary 0.314 and masks 5 of 5, but the clock step's light does not offer that period as a candidate. Lessons on the way: fold depth as a score favours wrong long periods (32.999 d, 0 of 3 primaries); BLS top peak is light-dependent (21.84 vs 24.75 d).
Not done: re-search of the 7 affected stars in batches 1, 3, 4 (their earlier leads were already traced to eclipses, so no verdict changes). Batches 2, 5, 8, 9 get it automatically; 6 and 7 were clocked before it.
