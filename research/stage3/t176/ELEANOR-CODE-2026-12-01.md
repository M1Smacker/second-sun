# T176: what Eleanor is, and whether it can be our base (Claude, 1 Dec 2026, 2:24 pm)

**Plain answer: yes, Eleanor can be a base for our own version, with its notice kept. But today's version should not be used as it is.**

## What was checked
- **Read:** commit `b9f35ae6` (17 July 2026, version 2.1.0rc1). In `targetdata.py`: set-up, background, light, cleaning, star-shape (PSF) model, quality flags, shared trends and aperture choice. In the other files: the parts of `source.py`, `postcard.py`, `update.py` and `maxsector.py` that get or prepare the light, plus the install script and licence. **Not read in full:** saving and plotting code, `ffi.py`, `mast.py`, `crossmatch.py`, `visualize.py` and `models.py`.
- **Licence (CONFIRMED):** MIT. We may change and share it, as long as any substantial copied part keeps the copyright and licence notice.
- **Upkeep (CONFIRMED):** last changed on GitHub on 17 July 2026. The normal install version (PyPI) is 2.0.5, from July 2022. Its sector list goes up to Sector 120, but running it on new sectors is NOT TESTED.
- **Install (CONFIRMED):** its requirements install on Python 3.12 in their own folder, `data/eleanor-venv` (845 MB). The first try failed because of my "ready-built packages only" setting, not because of Eleanor: `fbpca` only comes as source code. Petrova's setup is unchanged. **Eleanor itself is not installed as a package.** The test loaded an unchanged copy of its Python files. A normal run on a real star is NOT TESTED.

## Problems found
1. **A silent failure, CONFIRMED by a test and by the programmer who added it:** the code looks for its shared camera trends in `source.eleanorpath`, but no longer sets it. It warns and uses zeros. In our test (`made_up_check.py`), the same made-up trend was in the pixels and in the trend file. **As shipped, 85.8% of it was left. With only that setting filled in, 0.1% was left.** The programmer calls it a "major bug". The fix, pull request 297, has been open since 17 July 2026 and was last updated on 19 Nov. The bug came in July 2025, **after the ready-made Eleanor-Lite files were released in 2022, so it cannot have affected their making.** The one such file we opened says version 2.0.3.
2. **No star-position fix in this path:** the current code always uses MAST image cutouts and never sets the pointing information there. In the test, every position was zero, so that cleaning step did nothing. CONFIRMED on made-up pixels. Setting `eleanorpath` does not fix it. How much it matters on real light is NOT TESTED.
3. **Unsafe update step (CONFIRMED by reading):** the first use of a new sector calls `Update`. It downloads a script from MAST and runs one of its lines as a system command. Never run it. Any version of ours must fetch data without system commands.
4. **The aperture is chosen by short-term noise (CONFIRMED by reading):** it uses the lowest scatter after smoothing over 51 images, which is about 25.5 hours of 30-minute light, 8.5 hours of 10-minute light and **2.8 hours of 200-second light**. In newer sectors, that barely sees our 6 to 20 hour dips.
5. **Eclipses and dips can affect the cleaning (by reading; effect NOT MEASURED):** no eclipse mask is used. Sudden outliers are removed over 101 images (about 50, 17 or 5.6 hours). A long dip in new sectors can stay in the fit. T170 showed why a dip must not train the cleaning.

## What survived
In the made-up check, planted dips of 6 to 20 hours kept **98.9 to 100.0%** of their depth, with every result above the 90% warning line. This used **one smooth, made-up trend, one star, one dip, one noise seed, no eclipses and no nearby stars**. Dips went into the pixels first. **It does not show that real light is safe.** Attempt 1 failed its own check because I had saved the trend file in the wrong shape. Its output is kept. Only that shape changed, and the pass rules did not.
Before attempt 1, I also changed the safety lock twice and gave the test a fixed Greenwich location, because the code downloads a list of sites on first use. None of the earlier runs got as far as a result. The test replaces the lookups and the image download, and blocks all internet connections and system commands.

## Ready-made files
All **1,452** design star-sectors with a planted crossing in Sectors 1 to 26 have a file (149 MB in total). The two files that should exist were found, and the two made-up ones were missing. 365 of them are for magnitude 12 to 14. Step A compares that light with ours under `STEP-A-RULES-2026-12-01.md`.

[Eleanor on GitHub](https://github.com/afeinstein20/eleanor) | [The open fix, pull request 297](https://github.com/afeinstein20/eleanor/pull/297)
