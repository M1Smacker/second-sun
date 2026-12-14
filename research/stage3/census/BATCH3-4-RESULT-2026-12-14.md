# Census batches 3 and 4 (Census Petrova 1.1, p11_fix114_d65_ramp05): found nothing (Claude, 14 Dec 2026, 11:52 pm)
Batch 3: 38 stars, 297 groups, guard 0 problems; real tier-1 2, upside-down 1. Batch 4: 408 groups, guard 0 problems; real tier-1 9, upside-down 1.
Every real tier-1 event is 1B only because the star has one usable product (c8_n 0, frozen rule), not because of D6-5.
Tools: `periodic_vet.py` (eclipse repeat), `lead_check.py` (binary phase, fold, scattered-light flags), `lead_local.py` (hourly light in every product).

| Star | Event | Firm answer | Evidence |
|---|---|---|---|
| TIC 134902657 | 5 events, 3 to 4% deep | eclipses | all repeat on 12.3745 d (light period 24.75 d; catalogue 18.11 d is wrong, so they were never masked) |
| TIC 319011942 | 2 events, 15% deep, SNR 206 and 208 | eclipses | 13.021 d apart = 2 x 6.51 d (catalogue 6.5136 d) |
| TIC 219701656 | S64 3054.794, 5,470 ppm | data-edge artifact | QLP data stops at the dip; TESS-SPOC of the same moment shows +479 to +1,900 ppm, no dip |
| TIC 270369846 | S71 3253.076, 8,224 ppm | gap edge on a variable star | QLP has no data from -3 h to +3 h; TESS-SPOC shows the star 1.4% BRIGHTER at that time; star swings about 1% in hours |
| TIC 160602429 | S55 2818.363, 13,532 ppm, SNR 7.0 | stellar variability | light swings -1.5% to +2.4% within hours; a deeper trough 10 h earlier |
| TIC 437037262 | S34 2247.460, 2,248 ppm (SAP only) | ordinary fluctuation | sky background flat (1,058 to 1,061); with eclipses removed the same sector has 3 other 6 h dips as deep; PDC shows only 925 ppm |

Upside-down: batch 3 TIC 144766817 (1 event, not periodic), batch 4 TIC 237957506 (periodic, eclipse-like). Labels: CONFIRMED (counts and light values above).
Plan change: none new; the wrong-catalogue-period leak (134902657) is the same one vet 1 already catches. FIX 128 (ramp clock from the end of scattered-light flags) still motivated by batch 1's TIC 219807735 only.
