# Census 2 rerun on Petrova 1.5, checked 19 Dec 2026, 9:18 pm (after Ahmed's power cut)
- Chain finished before the blackout: C2R_DONE, all 52 batches (101 to 152) have new readouts; all 52 leads CSVs read cleanly.
- Ten batch logs show `KeyError: 'SPOC'` in audit_all_summary.py (noise summary printed after the search, crashes when a batch has no SPOC star). Search results unaffected; the first pass had the same crash. Cosmetic, FIX item.
- Real tier-1 events: 359 before (1.3) to 72 now (1.5), down 80%. Upside-down tier-1: 68 to 52, down 24%. Real fell much faster than upside-down: the new rules remove mostly real-light false alarms.
- 72 events sit on 53 stars: 27 already closed in earlier lead notes, 26 never checked.
- Of the 26: 4 are closed on size even with no dilution (73248090 36 Re, 82807253 28, 306048396 36, 342075490 26). 22 stars left to check (literature, then pixels), about 3 to 4 points. Waits on cap (weekly 53% at 9:18 pm, cap 50%).

## The 21 stars checked, 19 Dec 2026, 9:22 to 10:11 pm (TIC 445644876 left to Ahmed, guide HOW-TO-CHECK-A-LEAD-BY-HAND.md)
Method: research/stage3/lead/lead_pix.py (literature + pixel location; passed the 4 known answers of 18 Dec after two fixes the test caught) and research/stage3/lead/star_deep.py (event phase at catalogue/derived periods, similar dips in all local light; passed the known 18.16 d case after a per-sector cadence fix). Literature: VizieR VSX, Gaia DR3 EB, Prsa 2022, Kostov 2026 (positive control passed) and ExoFOP TOI/CTOI lists (downloaded 19 Dec, data/exofop_toi_20261219, 5.9 MB). SIMBAD NOT checked (Harvard hangs, CDS "Page unavailable").

| TIC | Verdict | Killed by | Label |
|---|---|---|---|
| 356787834 (2 events) | own second eclipse | binary is 89.33 d (clock 15.69 wrong); 1.2% dips sit 17.1 d before every 20% eclipse in 7 cycles; other light at that phase 9,400 to 11,100 ppm | CONFIRMED |
| 396977795 | own second eclipse | P 22.8009 d fits all three deep eclipses; event 0.5 h from the second eclipse; other light there 3,227 ppm (event 3,701) | CONFIRMED |
| 358794875 | own second eclipse | P 6.3042 d; event 2.6 h from the second eclipse; other light there 2,352 ppm | CONFIRMED |
| 252687288 | own second eclipse | P 8.0426 d; event at phase 0.483, same phase as four 6,000 to 7,300 ppm dips in S57 | CONFIRMED |
| 150465032 | own second eclipse | P about 27.66 d; dips 11.6 d before the deep eclipse in three cycles (2235.35, 2982.02, event 3700.91) | LIKELY |
| 148294643 | own second eclipse | dips 15.46 d after a deep eclipse in two cycles (1513.27, event 2222.39) | LIKELY |
| 98415611 | own eclipse family | dips about 14.9 d before a deep eclipse twice (1938.08, event 2673.39); Petrova repeat 7.98 (catch line 8) | LIKELY |
| 125188768 | own eclipse, shifted and shallow | same duration as the deep eclipses (5.8 h vs 5.8 and 5.6 h), 0.62 d after the predicted primary where no 8% eclipse appears: eclipse timing and depth change (third body?) ; 20.3 Re | LIKELY |
| 184504303 (3 events) | variable star | many deep 10 to 20 h dips of mixed depth in S35, S61, S62, S89; VSX VAR; Gaia 4.91 d fold shows nothing | LIKELY |
| 350276872 | variable or systematic | several equal or deeper dips in the same sector (3106.86, 3124.12); a box 8.6 px away dips too | LIKELY |
| 194562667 | spacecraft-wide | 8 other census stars with events within 0.3 d (L11 window 0.1 d: 3 stars); in PDC only about 950 ppm | CONFIRMED |
| 348812537 | spacecraft-wide | inside the known Sector 34 window 2247.3 to 2247.9 (12 other stars within 0.1 d) | CONFIRMED |
| 322009465 | scattered-light surge (L14 type) | the whole cutout brightens about 19 e/s per pixel during the dip; SPOC background +156 e/s | LIKELY |
| 406594474 | not on target | target pixels show no dip (z -3.9) though an injected one is plain (z 13.8); also 3 other stars within 0.1 d; 23.5 Re | CONFIRMED |
| 147290591 | neighbour star | no dip on target (z -1.8); a 34% eclipse of TIC 147290523 (Tmag 13.8, 78 arcsec) at the same time | LIKELY |
| 412773046 | neighbour star | no dip on target pixels; a box 2 px away loses 8.7%; centroid shift p = 0.01 | LIKELY |
| 158272057 | neighbour star | half depth on target; a box 2.6 px away dips 10x more than the star's own eclipse leak would allow | LIKELY |
| 193824417 | not on target | target box brightens while the next box dims; aperture 875 ppm vs product 6,706 | LIKELY |
| 393898548 | not in pixels | target and aperture show no dip (z 0.5, 1.3), injected z 24; 22.7 Re | CONFIRMED |
| 170628721 | too big, known EB | 24.8 Re; VSX EA 6.375 d (= clock) | CONFIRMED |
| **260861158** | **OPEN, not checked yet** | clean flat 4,400 to 6,300 ppm, 6.3 h dip on target pixels (QLP S59, BTJD 2931.50), about 9 to 11 Earth radii if on target. Binary P 26.70707 d (only period whose predicted eclipses all exist). Not at the primary; the S19 light at the same phase shows 2,000 to 3,700 ppm over about 5 h but S19 scatter is ±5,000 per hour bin (2 to 3 sigma only). No catalogue, no TOI; SIMBAD not checked; no spacecraft event (camera 1 dip share 0.17 vs random 0.13, 90th pct 0.17). | UNCERTAIN |

Next for 260861158: SIMBAD reference list when a server answers; pixel check of the S19 dip at 1836.51; TESScut S73 and S86 at phase 0.41 (both in gaps of QLP light, check FFI); then two keys.
Petrova lessons from this batch: (1) 7 of 21 stars were the star's own second eclipse missed because the clock period was wrong (L22 filed); (2) L11 hunt-wide shared-time flag was never run on the rerun: it flags 12 of 72 real tier-1; the upside-down count first written (0 of 52) was wrong (0 of 0); recount 1 of 13 (camera known for 13 of 52 only). L22 study: real 13 of 72 vs upside-down 0 of 52; (3) pixel check (L21/T207) settled 9 stars.

### TIC 260861158 literature, 19 Dec 2026, 10:42 to 10:48 pm (SIMBAD still down: Harvard times out, CDS returns 404 on every service incl. VizieR and TAP)
Workarounds used: ADS full-text search through its API (the web page now shows a bot check, not bypassed) and the Harvard VizieR mirror called directly.
- Ids from the TIC: Gaia DR3 206646716452396928, 2MASS 05035405+4537165, AllWISE J050354.05+453716.5, UCAC4 679-032564; Tmag 12.31, Teff 6280 K, R 1.26 Rsun, d 542 pc.
- ADS full text and abstracts: 0 papers for any of the six ids (positive control "TIC 260128333" = 3 papers). CONFIRMED no paper names it under those ids.
- VizieR (Harvard): 0 rows in GCVS, VSX, ASAS-SN variables, ZTF periodic, ATLAS variables, Gaia DR3 variable class and EB, Prsa TESS EB, WISE periodic (10 arcsec), WDS (60 arcsec).
- Gaia DR3: the star at 0.07 arcsec, G 12.80, RUWE 1.007 (no sign of an unresolved companion). Nearest neighbour 6.0 arcsec, G 20.12: at most 0.2% of the light, so even a total eclipse of it cannot make a 0.44 to 0.63% dip. Brightest within 60 arcsec: G 17.58 at 29 arcsec (about 1% of the light), so it would need a 45%+ deep eclipse AND it is 1.4 TESS pixels away while the dip light sits on the target pixel.
- Still not checked: SIMBAD references (waits on a server), the S19 dip pixels.
Status: OPEN, not checked yet.
### TIC 260861158 closed, 19 Dec 2026, 10:51 pm
lead_pix.py on TESScut S19 at BTJD 1836.53 (5 h, 2800 ppm guess): label ON, dip 5,665 ppm on the target pixel (z 7.9), aperture 5,179 ppm (z 6.9), injected 2,800 ppm gives z 10.6, best box 0.34 px from the star. So the binary dims by about 0.5% on target at phase 0.41 of P 26.70707 d in two orbits 41 cycles apart (S19 and S59), same depth. Read: the star's own SECOND eclipse in an eccentric orbit (phase 0.41, not 0.5), about 5,000 to 6,000 ppm against a 9% primary. Other cycles at that phase fall in data gaps (S73, S86). Verdict: own second eclipse, LIKELY (SIMBAD still unchecked). All 21 stars now closed.
Petrova lesson: the L22 study missed it because the S19 QLP light shows only about 2,000 to 2,800 ppm there (less than half the S59 event depth), while the pixels show 5,665; the product light is shallower than the pixels in that sector. Added to L22's notes: compare depths in pixels, or allow a lower ratio when the product changes.

### Why L18 (Petrova 1.4/1.5 light period) missed 6 of the 7 second-eclipse leads (20 Dec 2026, 12:23 am; Ahmed asked why)
Ran Petrova 1.5's own periodcheck_l18.measure + refine on each star's light (star_deep.load):
| TIC | true P | L18 period | right? | repeat score in the lead file | why it passed |
|---|---|---|---|---|---|
| 356787834 | 89.34 | 29.78 | no | rep_f 0.61, rep_s 7.69 | search capped at 40 d (pmax=40.0) |
| 396977795 | 22.80 | 37.69 | no | rep_f 1.19, rep_s 4.83 | first BLS guess 18.73 on a 51 d stretch; 0.5/1/2x of it never reaches 22.80 |
| 260861158 | 26.71 | 18.25 | no | - | longest unbroken stretch 26.7 d, so the first search stops at 13.4 d |
| 358794875 | 6.304 | 6.304 | yes | rep_f 0.10, rep_s 0.67 | event 2.6 h from the second eclipse, the fold window is +-0.067 d (1.6 h): looks in the wrong place |
| 252687288 | 8.043 | 8.043 | yes | rep_f 0.89, rep_s 1.5 | depth matched but significance far below the line of 8 |
| 150465032 | 27.66 | 27.65 | yes | rep_f 0.99, rep_s 3.79 | depth matched, significance below 8 |
Two separate faults, both CONFIRMED by running the frozen code: (a) the period search only looks within one unbroken stretch and up to min(40 d, half that stretch), and the 0.5/1/2x step cannot reach periods it never saw; (b) the repeat rule's significance line (rep_s >= 8) is too strict for a shallow second eclipse seen on a few orbits, and its fold window is narrow. L22 fixes (a) with the deep-dip period over all sectors and (b) with a red-noise z >= 3 and a window of 0.8 x half the duration; its study gave real 13/72 vs upside-down 0/52. Bench harm running.

### Petrova 1.6 rules applied to batches 101 to 152 (20 Dec 2026, 3:07 am; no new search, the rules act after the search)
- L22, symmetric version (upside-down arm folds the upside-down light, as 1.6 does; research/stage3/census/l22/l22_study_sym.py): real 13 of 72 tier-1, upside-down 0 of 52 (same as the first, asymmetric study).
- L11 hunt-wide (pinned_p16/hunt_shared.py, both kinds with camera): real 14 of 72, upside-down 5 of 52.
- No event caught by both. Together: real tier-1 72 -> 45 (on 37 stars), upside-down 52 -> 47. All 45 real survivors were already closed by hand (19 Dec and earlier).

### Pre-check of the OLD Petrova 1.3 leads in batches 153 to 170 (20 Dec 2026, 3:51 am; lead_batch.py, data/census/lead_batch_p13_153_170_PRIVATE.jsonl)
9 real tier-1 events on 6 stars, all 19.8 to 36.4 Earth radii if on target: 142425464, 144882339, 142460505 (closed 18 Dec: off target / not in pixels); 453062738 (three events exactly one deep-dip period apart, 12.2075 d: own eclipse, about 33 Re); 360308357 (36 Re); 338683208 (19.8 Re, on target, ADS call failed once: recheck if it survives on 1.6). None is a planet candidate. The 1.6 rerun of these batches replaces this list.

### Pixel-only closures re-checked after Codex 062 (20 Dec 2026, 5:56 am)
Codex 062 pixel injection bench: the pixel check labels 40 of 150 real planted planets OFF and 5 NOT-IN-PIXELS (30%), so a pixel label alone no longer closes a lead. Closures above that rested on pixels: 147290591, 412773046, 158272057 (a neighbour that dims far more, independent); 406594474 (3 other stars within 0.1 d); 142425464, 144882339, 142460505 (24 to 36 Re if on target). Two had no strong second reason and were re-checked by product depth in the same sector (research note, numbers from the FITS files):
- 193824417 (S80, event 3485.923): TESS-SPOC PDCSAP 5,817 +- 674 ppm, SAP 5,802; QLP SAP 2,169 +- 293, QLP detrended 348 +- 257. Depth depends on aperture: not on target. Stays closed, LIKELY.
- 393898548 (S26, event 2019.359): TESS-SPOC PDCSAP 12,578 +- 389, SAP 11,836; QLP 1,219 to 1,769 +- 600 (4 points). Same sign; stays closed, LIKELY (22.7 Re if on target).

### Batches 153 to 155 on Petrova 1.6 (20 Dec 2026, 6:47 am; lead_batch.py)
5 real tier-1 events on 4 stars, all the same as the old 1.3 leads: 142425464, 144882339 (closed 18 Dec, 24 to 36 Re); 360308357 (36.4 Re); 338683208 CLOSED, LIKELY own eclipse: the S38 event (QLP SAP, 12 h, 2,677 ppm; KSPSAP shows only about 270 ppm) and two more of its alarms (3043.11, 15 h; 4081.75, 12 h; both about 2,600 ppm) each sit 14.1 d before a deep eclipse (3057.23, 4095.84, and 2354.57 in S38); evolved star, 3.5 Rsun. Filed as Petrova lesson L25.

### VERDICT batches 153 to 170 on Petrova 1.6 (20 Dec 2026, 12:00 pm): found nothing
The 1.6 bench passed (found 886 = 886, top tier 519 = 519, no trial lost or gained vs 1.5), so the 1.6 run stands. 9 real tier-1 events on 6 stars in 18 batches (153: 0, 154: 1, 155: 4, 159: 1, 163: 3, rest 0), all closed: 142425464, 144882339, 142460505, 360308357 (24 to 36 Re if on target); 338683208 (own eclipse family, 14.1 d offset in 3 cycles); 453062738 (three events one deep-dip period apart, 12.2075 d; about 33 Re). Upside-down tier-1: 6. L11 over all of Census 2 (101 to 170): real tier-1 81 -> 60 left, upside-down 57 -> 50 left.
