# T201 first five, step 4 and 5: pinned Petrova search and first-key vet (Claude, 14 Dec 2026, 6:34 pm)
**Plain verdict: found nothing.** One real tier-1 event, closed by the first key as not on the target star. Second key not needed for a closure, but open to it.

Runner: census_runner c_t201 (pinned copy 835ee253db32bf1d, Petrova 1.0 code + c_ set path; gate 9/9). Clocks: builder v1 on all light with the revision-1 BLS seed, 5 of 5 OK.
Stage 1 audit: 44 usable star-sectors (22 at 30 min); injected 3,000 ppm dip back in at least 1 sector for 5 of 5 stars; a 6 Earth-radius planet visible in 22 of 44 star-sectors.
Search: 47 groups (23 SAP twins). Primary events: real tier 1B 1, tier 2 37, tier 3 1; upside-down tier 1 0, tier 2 15.
The one tier-1 event (TIC 160268701, sector 20, BTJD 1847.88, 3 h, SNR 7.7, 1,002 ppm, TESS-SPOC SAP; event row in data/t201/tier1_events_PRIVATE.csv):
- PDCSAP of the same file shows about 115 ppm in the box against about 560 in SAP (crude box), so most of the dip is removed by the systematics correction.
- QLP of the same sector: 11 of 24 cadences in the box carry quality bits (4132 = coarse point, momentum dump, scattered light).
- Not the binary's own secondary: folded at P = 11.2072 d nothing dips at phase 0.724 in 21 other cycles (median about 0 ppm).
- **Pixels (T198, TESScut 15x15, sector 20): OFF TARGET**, difference-image centre 4.1 px (87 arcsec) from the star, SNR 7.9; nearest catalogued star to the dip TIC 950798516 (Tmag 19.9, 2.1 px).
Closed: off-target systematics or neighbour. Not a planet candidate.
Note for the Census: tier 2 is real 37 vs upside-down 15 on these five; worth binning before the other ten (eclipse leftovers on the long, eccentric binaries are the likely source).

## Tier-2 excess binned (6:36 pm)
Real 37 vs upside-down 15. NOT eclipse leftovers: within 0.03 phase of a primary or secondary 3 real and 3 upside-down. The excess sits in uncorrected light: SAP twins (SPOC-SAP 9 vs 1, TESS-SPOC-SAP 11 vs 4) and QLP 12 vs 5; corrected PDCSAP is even (SPOC 3 vs 4, TESS-SPOC 2 vs 1). By star 395182898 carries 14 vs 4. Reading: flux LOSSES (pointing, scattered light, aperture) make dips, not bumps, in uncorrected light, which is the same one-sided effect as FIX 124. Tier 2 is not a lead tier, so no action for the other ten; label LIKELY (n small).


## Vet sheet rerun after FIX 128 (6:46 pm)
TESS-SPOC sector 20: SAP 1,109 ppm (SNR 8.5), PDCSAP 333 ppm (SNR 5.1), detrended kept 0.3; quality bits 164 in the box. Same-chip line abstains (only 4 other set stars). Verdict unchanged: closed.
