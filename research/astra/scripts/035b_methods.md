# 035b frozen validation method, Tree node 2.1

The latest chat overrides old 035 paths: all outputs are in data/astra/035b.
The original sample and inventory in 035 are read-only. No star replacements.

The passing synthetic normal period is 4.000004514388468 d; broken alias arm is
1.9999992856949347 d. These are synthetic, not real-star measurements. The old
normal-arm failure was reproduced before implementing Stage 2. Nine unchanged
032 functions, including template and measure, are AST-compared against 032b.
The mad and fit_track functions are extracted unchanged from 032_error_model.
No pipeline/harness module is imported. The timing fit keeps the inherited
scatter and outlier model. Its two-sector usable flag is retained in the output;
035 still permits a one-sector candidate with three timed eclipses. Timing
uncertainties have no new product calibration and are not claimed calibrated.

Stage 1 retains the old box grids, durations and odd/even logic. Stage 2 measures
individual centers with 032 and fits their cycle-number slope. The reported
period is that slope. Secondary phase is measured on that final fold.

Acquisition queries exact selected target names, TESS, SPOC, 119 to 121 seconds.
Use official LC products matching the SPOC filename convention; choose the first
sorted filename per sector before flux inspection. Download all chosen sectors
for the 114 missing stars, one worker, three attempts, without authentication.
If their planned size exceeds 2,000,000,000 bytes, stop instead of selecting a
convenient subset. Also cap cumulative received file bytes, including retries.
Existing 36 stars retain their original inventory. Empty/missing stars stay in
the sample. Headers must identify the selected star, sector, 120-second cadence,
BTJD reference, days and TDB before any flux is used. PDCSAP_FLUX is the sole
flux column; QUALITY must equal zero and time/flux must be finite. No clipping.

Truth is written for all 150 before any real finder output. Count distinct
catalogue primary cycle labels whose centers intersect any quality-zero cadence
exposure [TIME - TIMEDEL/2, TIME + TIMEDEL/2], united across sectors. This uses
timestamps and flags only, no flux or finder. Internal gaps are therefore not
treated as observed eclipses. Finite-PDCSAP requirements may reduce the fitter's
data later but never remove an eclipse from this denominator. Unknown catalogue
epochs or missing files are explicit unavailable cases, never successful fits.
The snapshot hashes sample, acquisition and each input file.

Per original band, [1,5), [5,10), [10,30], count all stars with truth count >=3,
including failed fits. Accuracy must be >=85% within 0.1% relative period error.
Half/double aliases use the same 0.1% relative tolerance around P/2 and 2P;
their fraction must be strictly below 5% on that same denominator. Every truth
count-one star must be single_eclipse with no period. Zero single cases is a
vacuous gate and is labelled. Missing/unavailable sample entries make that band
PARTIAL, with measured gates still visible. Every available curve is also run
through the alias mutation. No settings change after real-light outcomes.

The one-worker supervisor freezes source hashes and refuses a changed-source
resume. All machine outputs, temporary parts, journals and logs stay in 035b.
Independent recount means a second computation, not an independent reviewer.

AS-035b API check: official MAST service docs say "Get MAST observations by
filtering based on column" and document filtered observations plus product lists:
https://mast.stsci.edu/api/v0/_services.html . The product docs distinguish obsid
from obs_id: https://docs.astropy.org/projects/astroquery/en/latest/mast/mast_obsquery.html .
Decision: query exact IDs, then get products by obsid. Two web calls used. The
two-call cap was announced after the first call, a process-order deviation.
This lookup makes no scientific-performance claim.
