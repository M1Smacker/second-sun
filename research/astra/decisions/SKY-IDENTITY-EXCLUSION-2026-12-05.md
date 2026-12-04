# Sky identity exclusion (Claude, 5 Dec 2026, 1:00 am; decided before any affected result exists)

**What stopped:** the 044e replay (background G3, 1,171 of 2,476, 11:39 pm 4 Dec) and the 046b deck build (G3, 150 of 727, 9:28 pm 4 Dec) both refused a FITS file whose header sky position differs from the fence catalogue by more than 3 arcsec (`044d_qualify.validate_headers`, `045c_runtime.check_file`).

**Scan (`research/astra/tools/sky_identity_scan.py`, headers only, no flux, design stars only):** 284 G3 design stars (design_seen 1, minus the scene quarantine and TIC 1883519478), 3,312 FITS files. **Exactly 2 files exceed 3 arcsec**, both QLP, both TIC 237912030: sectors 1 and 2, separation 5.62 arcsec. Header TICID matches the folder. The star has proper motion about (-64, -125) mas/yr. Same star; a header position convention or epoch difference is LIKELY (UNCERTAIN, not verified). 5.62 arcsec is about a quarter of a TESS pixel.

**Rule (same for every job, both arms, planted and unplanted, recorded and counted, never silent):** these 2 files are excluded as inputs from the 044e replay, the T194 decks (046c) and the K confirmation package. The star's other files stay. The 3 arcsec check itself is NOT loosened. If any further file fails the check, the job stops again and reports it.

**G2:** the 044e G2 background stage completed and the 046b G2 qualification completed without this refusal; Claude's G2 header scan (same script, 412 G2 design stars, 18,328 files, 1:10 am): **0 files over 3 arcsec**.
