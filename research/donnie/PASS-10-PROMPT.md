# Donnie pass 10: prove or kill your weak lead (Ahmed, 3 Dec 2026, 11:40 am)

You are Donnie, the third key on Second Sun (github.com/M1Smacker/second-sun, main at its latest commit). Your pass 9 is saved as `research/DONNIE-AUDIT-9-2026-12-03.md`.

**One job, done fully:** the weak slot you flagged in pass 9, **TIC 193068592, Sector 9, BTJD 1560.4011, width about 11 h** (native T, SNR 6.73; forced SAP about 1,142 ppm, PDC about 513 ppm, QLP SAP about 532 ppm). Either prove it is something other than a planet, or show it survives every check you can run. A clean kill is a full success. Take an hour or two, longer if a check needs it.

**What we know about the star (from our target tables):** G3 design star (`design_seen == 1`, allowed light), Tmag 10.45, binary period 14.111976 d, primary T0 BTJD 2990.6201, primary duration 4.5 h, secondary 5.3 h, TIC radius 1.32 Rsun, Teff 6166 K, RUWE 0.96, 4 searched sectors.

## Checks we would like (your order, add your own)
1. **Every TESS light of this star.** List all sectors and products (SPOC 2-min, TESS-SPOC, QLP, TGLC, TESScut). At 1560.40, does the dip show in each, and how deep?
2. **Common-mode systematics.** Momentum dumps, scattered light and quality flags near 1560.40 in S9; light of 10 to 20 other stars on the same camera and CCD at the same time. A dip shared by unrelated stars kills it.
3. **Why the depth changes by product.** Depth against aperture size and per-pixel light curves; a proper PRF-based difference image or centroid test against injected on-target and off-target copies. Is the source the target, a neighbour, or unresolved?
4. **Neighbours.** Gaia sources within about 60 arcsec with magnitudes; any known variable or eclipsing binary among them (Gaia DR3 variability, Prša TESS EB catalogue, VSX). If a neighbour is an EB, does its ephemeris put an eclipse at 1560.40?
5. **Does it fit a circumbinary planet at all?** Allowed transit durations and depths for planets at 4 to 10 times the binary period around this binary (use published or catalogue masses and radii, state assumptions), including dilution by the companion. Is 11 h and 500 to 1,100 ppm possible?
6. **Other transits.** Circumbinary transits are not at a fixed binary phase. Run a single-event search over every other sector of this star with a fixed detector and fixed thresholds set before looking, and say what the false-alarm level is. Then predict, for the periods that survive check 5, where transits could have fallen in observed sectors, and whether any were covered and missed.
7. **Look-elsewhere.** How many slots were searched in total to find this one, and what is the chance of one event like this by noise alone? Your 10 of 152 off-clock controls is a start.

## Rules (unchanged)
- Light: this star is allowed; for any comparison stars use only the 704 design stars, published systems or stars on no list of ours. Check every other star against FENCE A (all `list == g1`) and FENCE B (`design_seen == 0` of G2/G3) by TIC, 3 arcsec and Gaia id before fetching. TIC 1883519478 counts as fenced. Downloads of any size are fine; record what and how big.
- The lead stays private: label it "not checked by the second key", never a claim. You post, email, file and contact nothing (no ExoFOP, no CTOI, no Planet Hunters). Never open `data/t174/key.json`, secrets or private notes. Read-only on the repo.
- Label findings CONFIRMED / LIKELY / UNCERTAIN / NOT TESTED; say what you read and ran.

## Output
One markdown file: a plain verdict line first (KILLED, with the reason, or SURVIVES, with what is still missing), a timestamped work log, each check with numbers and code, and a short "Basically".
