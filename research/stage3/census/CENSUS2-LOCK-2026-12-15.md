# Census 2 lock (Claude, 15 Dec 2026, 3:01 am). Ahmed's "Both" (2:08 am): grow the Census list. Written BEFORE any Census 2 light is downloaded or read.
Source: Gaia DR4 vari_eclipsing_binary (2,392,500 rows, our CDN copy), subset P > 5 d, G < 13, matched to TIC (data/t183_dr4_tic_2026-12-03).
Removed: every star in any targets/*.csv list (G1 blind, G2/G3 seen and fenced, R1) and every star in the Census 1 union; giants; no TIC radius; Tmag >= 13; P < 5 d; 0 TESS sectors.
Result: **3,438 binaries** (2,213 with P >= 7 d), 0 fenced or G1, 0 overlap with Census 1 (asserted by script). Median 7 TESS sectors.
Rank: snr1_6Re (6 R_earth single-transit S/N, Census 1 noise model). Batches (batch.py): 101 = snr1_6Re >= 7 (35 stars); 102 to 170 = next 50 each (70 batches).
Filter: Census Petrova 1.1 (pinned_p11) exactly as Census 1; fixes adopted in hunt mode are versioned and logged. Upside-down arm, fences and two keys unchanged. Storage ~23 GB on D:.
Files: data/census2_tic_2026-12-15/c2_ranked.csv; scripts c2_tic.py, c2_rank.py, c2_lock_prep.py.

## Batch 101 result (4:21 am)
9 real tier-1 vs 2 upside-down; guard 0 problems. 5 periodic eclipses; 332512800 x2 and 368941517 = big eclipses (7 to 13%) leaking through wrong Gaia periods (cat 18.0 vs light 4.5; cat 427 vs light 4.1); 329303722 S65 = one-product asymmetric ~3,000 ppm dip with overshoot (likely systematic; picture check). Found nothing. Clocks: 25 of 35 refused, FIX 131b rescued 17: Gaia DR4 periods are often aliases; FIX 131c matters more for Census 2.
