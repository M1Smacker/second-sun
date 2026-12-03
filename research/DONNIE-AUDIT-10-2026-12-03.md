KILLED as a planet lead: the Sector 9 dip is shared across the detector, and its local pixel pattern does not support a clean transit.

**Second Sun · Donnie Pass 10 · private vetting · not checked by the second key**  
TIC 193068592, S9, BTJD 1560.4011. This closes the Pass 9 detection. It does not rule out planets in this system or a smaller event superposed on the artifact. Do not publish, alert or register a candidate on the strength of this event.

| Test | Decision evidence | Status |
|---|---|---|
| Same exposure, same CCD, unrelated stars | **19/20** dimmed, **13/20 by >500 ppm**, median **639 ppm** vs target **1,028 ppm** in the same SAP reduction. Background trace matches at **r=.992**. A disjoint backup group was 9/9. | CONFIRMED common mode |
| Calibrated pixels | Center pixel contributes **114%** of net aperture loss vs **29%** expected from a transit. Remove it and the aperture brightens. Real eclipse localizes to **2.1″**, unlike this event. | CONFIRMED spatial failure |
| Residual | An ~0.5–0.65 ppt remainder survives selected corrections without robust stellar localization. | CONFIRMED remainder; UNCERTAIN cause |
| Other clocks and epochs | Measured binary eclipses occur elsewhere. Five other sectors give no clean repeat. | CONFIRMED within tested data |
| Physical or statistical proof | An 11 h, ~926 ppm crossing is physically possible; exact pure-noise survey false-alarm probability is unknown. | Conditional example CONFIRMED; global FAP NOT TESTED |

## Timestamped work log

UTC on 3 Dec 2026. Kuwait time is UTC+03:00. Times are execution records, not a claim of prescribed elapsed hours.

| UTC | Work |
|---|---|
| 08:42:27–08:42:40 | Attached cloud, found prior public receipts and start-stamped Pass 10. |
| ~08:43–08:46 | Read-only public main clone, checked full fence, queried CAOM/TESScut/Gaia/TIC. Locked the five-sector detector at **08:45:23**, before inspecting new-sector flux. |
| 08:44–08:52 | Generic PRF retrieval; nearby-variable catalogue joins and parser checks; published eclipses clocked independently. |
| ~08:46–08:49 | Pass 9 trial recount, exact same-scene time-area integration, and run of the frozen repeat detector. Built and computed moving-star feasibility model. |
| 08:46:59–08:50:08 | Locked comparison metadata, fetched fence-cleared files, measured exact-cadence camera controls. |
| 08:47:52–08:54 | Retrieved all allowed target cutouts and TESS-SPOC TPFs; replayed masked pixels, eclipse positive controls, PRF and empirical injections, custom apertures and S62 follow-up. |
| ~08:52–08:58 | Trained off-event camera corrections, removed both eclipse clocks from placebo sample, checked spacecraft engineering and backup controls, and completed conditional orbit coverage. |
| 09:03:18Z | Verified deliverable and embedded the code and input receipts. |

**Fence and scope, CONFIRMED.** Public main pinned to [643732ab11cad774270de231f374e20afb2049fb](https://github.com/M1Smacker/second-sun/commit/643732ab11cad774270de231f374e20afb2049fb). Project inputs: [targets/r1_targets.csv:1724](https://github.com/M1Smacker/second-sun/blob/643732ab11cad774270de231f374e20afb2049fb/targets/r1_targets.csv#L1724), [g3_targets.csv:272](https://github.com/M1Smacker/second-sun/blob/643732ab11cad774270de231f374e20afb2049fb/targets/g3_targets.csv#L272), [g3_chain_targets.csv:271](https://github.com/M1Smacker/second-sun/blob/643732ab11cad774270de231f374e20afb2049fb/targets/g3_chain_targets.csv#L271) and [host_radii_g2_g3.csv:1164](https://github.com/M1Smacker/second-sun/blob/643732ab11cad774270de231f374e20afb2049fb/targets/host_radii_g2_g3.csv#L1164). Reconciled the latest A/B/allowed sets exactly to the retained catalogue reference: 549 / 803 / 704. Before new stellar-light requests required TIC not fenced, no matching Gaia alias, matching pointing and >3″ clearance. Actual nearest forbidden source is **6,856.94″** from the target and **5,056.54″** from the closest primary comparison. Also blocked 1883519478 and quarantined 329864959. All recorded comparator identities were outside the project target lists; selection metadata and header guard preceded scoring. No new-host planet search, prohibited light, blind answer key, desk access, repo edits, contact or outreach. Neighbor catalogue reads and synthetic PRF projections were not neighbor light searches.

## 1. Available TESS data and forced depths

**CONFIRMED.** The MAST footprint and catalogue identify six observed sectors. No direct mission-targeted SPOC 2-minute or 20-second light curves returned. TESS-SPOC below is FFI photometry, not 2-minute SPOC. These are archive returns, not proof that no unindexed extraction exists elsewhere.

| Sector | Camera/CCD | FFI sampling | Confirmed products |
|---:|---|---:|---|
| 9 | 2/4 | 1800 s | TESS-SPOC LC and TPF, QLP, TGLC, GSFC-ELEANOR-LITE, T16 image subtraction, TARS, TESScut |
| 36 | 2/4 | 600 s | TESS-SPOC LC and TPF, QLP, TARS, TESScut |
| 62 | 2/3 | 200 s | TESS-SPOC LC and TPF, QLP, TARS, TESScut |
| 89 | 2/3 | 200 s | QLP, TARS, TESScut |
| 99 | 2/3 | 600 s in these files | QLP, TESScut |
| 100 | 1/1 | 200 s | QLP, TESScut |

**CONFIRMED forced depths.** Fixed 11 h center, quality zero, local linear flank fit; positives are losses. Product differences are measurements of extraction sensitivity, not uncertainty intervals or independent confirmations.

| S9 series | Apparent depth in ppm | Notes |
|---|---:|---|
| TESS-SPOC SAP / PDC | +980 / +507 | Identical aperture. The camera-control implementation uses different robust flanks and gives +1,028 / +504. |
| QLP SAP / detrended / small / large | +453 / +219 / −22 / +247 | One 4096-flagged row inside. Including all flagged data flips the simple depth sign; that is not a valid rescue. |
| ELEANOR raw / corrected / PCA | +1,389 / +187 / +519 | Same FFI epoch, preprocessing dependent. |
| TGLC aperture / cal-aperture / PSF / cal-PSF | +953 / +486 / +2,716 / +1,161 | Sensitivity only: using TESS flags but not TGLC flags. The strict TGLC selection lacks bilateral flank support; it supplies no secure detection. |
| T16 raw apertures 1 / 2 / 3 | +919 / +151 / +90 | EPD +265 / −179 / −103; TFA −603 / −98 / −446. Time is the FITS-documented BJD_TDB minus 2457000. |
| TARS archive flux | +3,135 | Different reduction of same FFI family. |
| TESScut, 5/8/13-pixel apertures | +2,131 / +872 / +919 | With ring subtraction; exact TESS-SPOC mask tested separately in §3. |

Read [TESS-SPOC](https://archive.stsci.edu/hlsp/tess-spoc), [TGLC](https://archive.stsci.edu/hlsp/tglc), [T16](https://archive.stsci.edu/hlsp/t16), [TARS](https://archive.stsci.edu/hlsp/tars), and [QLP archive notes](https://archive.stsci.edu/hlsp/qlp). Latter-half S99 and S100 QLP timestamps are flagged by MAST pending redelivery; broad exploratory windows only, not precise eclipse timing or transit exclusion. Ignoring both does not change the absence of a clean repeat. Same-aperture SAP vs PDC depth changes show that aperture size cannot be the only cause. No original PDC ensemble replay was run, so attenuation of an injected transit by archival PDC specifically is **NOT TESTED**.

Code: inventory.py, pixels_fetch.py, product_probe.py, cutprobe.py. Receipts and executable snippets below.


## 2. Same-detector comparison and spacecraft telemetry

**CONFIRMED: the raw event fails the same-detector common-mode veto.** At the fixed 11 h event, 19/20 separately sourced Cam 2 CCD 4 comparison stars dim in TESS-SPOC SAP and 13/20 dim by >500 ppm, versus +1,028 ppm for the target. The median individual control is +639 ppm and the same-cadence median curve +632 ppm, with target versus ensemble residual Pearson r=0.731 across ±22 h. Control depths range −214 to +1,278 ppm. None of 19 assessable daily offset centres (equal star coverage, no shape optimization) has a larger median common dip: the strongest is +637 ppm elsewhere in S9. These windows share flank data, so not independent P-values. Different stars across 0.345–0.548° dim in the same exposures, coupled with shared sky/pointing diagnostic changes. A planet on one star cannot cause the shared pattern. This does not exclude an overlapping shallower effect in the target aperture.

The estimated local aperture background **decreases** by 0.956% (roughly 9 e−/s; baseline 939 e−/s) versus median peer decrease 0.989%, 20/20 same sign, and r=0.992 versus the cadencewise ensemble. A measured decline in removed background does not itself identify background *over*-subtraction as the cause of SAP dimming. PDC removes most of the median camera dip (individual controls median **−89 ppm**, 0/20 dimming >500 ppm, ensemble r=−0.131), while the target has a residual **+504 ppm**. SAP, PDC, QLP and other reductions from the same underlying FFIs are not independent photon observations.

**CONFIRMED limited check, UNCERTAIN residual source.** Fit local ±2 d and ±4 d regressions *outside* ±7.7 h, with catalogue stellar eclipse masks and training-only robust clipping. Linear-only SAP +1,023/+1,023 ppm; adding the 20-star median SAP regressor leaves +714/+739 ppm; including local background and x/y pointing +627/+647 ppm. PDCSAP +494/+494 ppm with linear baseline and +600/+559 ppm with full raw-SAP nuisance predictors. Nuisance terms trained off-event explain a material fraction of raw apparent loss, not every ppm. After excluding documented primary and secondary eclipses, event residual exceeds all 18/18 integer-day and 17/17 half-offset assessable same-star placebo windows, for both target SAP and PDC. The grids are interleaved and share training/flanks, not 35 independent samples, and these are fixed 11 h trials rather than a discovery scan. Applying the same held-out procedure with leave-one-out ensemble to the comparison stars, 1/20 fully corrected SAP remainders match or beat the target and 0/20 fully corrected PDC remainders do. The leftover is not dismissed just because the raw dip has a camera contribution, nor promoted to a candidate. The original event is killed as a follow-up trigger by the prescribed common-mode veto.

**CONFIRMED telemetry; specific culprit UNCERTAIN.** All 22 target TESS-SPOC FFI measurements (CADENCENO 15970–15991) are QUALITY=0; nearest reaction-wheel bit 6 or manual exclusion bit 8 is BTJD 1559.911574, 11.75 h early (6.25 h before the 11 h window), cadence 15957. Nearest SPOC severe scattered-light bit 13 is 66.25 h earlier. Original [Sector 9 DRN11 Table 2](https://ntrs.nasa.gov/api/citations/20200001165/downloads/20200001165.pdf) lists a separate 120 s cadence index for Cam2/CCD4 bright stray-light exclusion 237073–237774 near the start of orbit 26. [2021 reprocessing summary](https://heasarc.gsfc.nasa.gov/docs/tess/sector9_summary.html) confirms changed timestamps, flags and background model. DRN11’s documented column-640 smear on Cam2/CCD4 is outside the 11×11 TESS-SPOC target aperture stamp x=482–492. Older QLP v01 has one in-window QUALITY=4096 at BTJD 1560.286593 (cadence 15975). [MIT QLP revision notes](https://tess.mit.edu/qlp/) state that in old QLP products this was an *internal QLP quality bit*, not independent SPOC severe scattered-light evidence; a single QLP flag cannot create the multi-star TESS-SPOC dip.

[Official TESSVectors extraction](https://github.com/tessgi/tessvectors/) and [S9 Cam2 FFI engineering CSV](https://heasarc.gsfc.nasa.gov/docs/tess/data/TESSVectors/Vectors/FFI_Cadence/TessVectors_S009_C2_FFI.csv) match all 22 exposures after target BTJD−TIMECORR; Cam2 engineering midpoint relative to target is −0.06 s. Earth is 100.61–104.73° and Moon 64.18–68.18° from Cam2 boresight (both outside DRN11’s indicative 37° proximity angle; patchy weaker stray light is not forbidden). The minimum pointing figure of merit is 236 throughout in Cam1/2/4 binned series. Cam2: 198–199 guide stars. Quaternion clipped medians rise mildly within the slot from flanks (2.71, 1.99, 2.66) ×10⁻⁶ to (3.14, 3.18, 3.36) ×10⁻⁶ for components 1–3, no loss of fine pointing. Target POS_CORR shifts about +0.00043,+0.00086 pixels, similar to local camera controls. These do not identify the exact physical cause for the common-mode pattern. The controls are local to that detector, not a claim of a dip on all of TESS.

**Fence and reproduction.** Latest cloned main 643732ab11cad774270de231f374e20afb2049fb; both protected membership sets unchanged since guarded Pass 9 receipts, per main Pass 10 log. Metadata only until guard: public [S9 TESS-SPOC target list](https://archive.stsci.edu/hlsps/tess-spoc/target_lists/s0009.csv) SHA256 27e582cf21c6ecde435e461f11394f0909fc2e79b2038522bdc65f1a98cbf0e9 (8,119,704 bytes), 8 azimuth wedges, 176 TIC lookups from 268 candidates, locked 8.5≤Tmag≤12.3 and separated apertures. Checked A=549/B=803 and both explicitly hard-blocked TICs by TIC, Gaia alias and >150″ before FITS request; header validation for sector/TIC/RA/Dec separately. Compared 20 out of 29 metadata-priority guarded downloads. Each is 152,640 bytes; total 4,426,560 bytes; analyzed 20 = 3,052,800 bytes. Nearest protected position in analyzed controls 5,056.536″. Target cached TESS-SPOC 152,640 bytes, SHA256 5a41b06cdc6be550593d54ec0fa0343b8a77821a4e6a96fe37a34b52e96df24a. Engineering CSVs total 1,973,914 bytes. No other control flux looked at. Reproduction: cammeta.py, camfetch.py, analysis.lock.md, camscore.py, products.receipts.json, nuisance.lock.md, nuisance_both_ecl.py, and engscore.py. UTC: metadata 08:46:59–08:47:40; fetch 08:48:24–08:49:36; lock before control flux 08:49:25; first common-mode test 08:50:08; conditional tests 08:52:03–08:54:44.

**CONFIRMED same-exposure reserve (08:58:23–08:58:25 UTC).** Applied the unchanged fixed statistic only after the primary analysis to the remaining nine guards already downloaded; no extra downloads or new selection. Raw SAP 9/9 dim, 8/9 by >500 ppm, median +714 ppm and r=0.766 against target. Background again 9/9 dips, median −1.000% and r=0.990 vs target. PDC median +232 ppm; one independent comparison has a very large source-specific feature in SAP and PDC, separate from the subtle common pattern and not investigated. Primary 20-star values and diagnostic residual unchanged. Reproduce by running camscore_reserve.py rather than camscore.py with the same inputs.


## 3. the sector-nine aperture sum is real; a stellar dimming is not supported by the pixels

**CONFIRMED** (photometry/mechanism separation). Within the guarded target scene, a fixed ~11 h box at BTJD 1560.4011 is a loss in the standard TESS-SPOC aperture, but its pixel distribution is inconsistent with a clean loss from the target and instead looks like local redistribution mixed with sky variation. No Gaia neighbor is positively localized. The cause of the redistribution is **UNCERTAIN**; this check does not prove no smaller overlapping transit could exist.

* **Fence/provenance.** Revalidated Pass 9 cached FENCE A (549) and FENCE B (803), hard-excluded IDs, full-catalogue Gaia ID distinctness and 6,856.94″ clearance to the nearest protected position (larger than either 11×11-pixel footprint), TIC 193068592 explicitly among 704 allowed design IDs. No other sources' light was fetched. TPF S9 Cam 2 CCD 4, BTJD/TDB 2457000, 3,003,840 bytes, archive original SHA-256 `50c7126385b4ccec44bd46d72a4ab53e0e28baf5d2de1a6b10e391fc74673764`; cached independent-format 11×11 TESScut camera/CCD same, sha256 `5f4a547ff04b0ca5ac789e2a308ae00b05f64aed64901a2fd11bc784a16d3423`. These are alternative presentations of substantially the **same exposures**, not independent observations. Four public generic PRF grid FITS assets, 921,600 bytes, no sky science content and no need for a source query: [MAST camera/CCD-calibrated models](https://archive.stsci.edu/missions/tess/models/prf_fitsfiles/start_s0004/cam2_ccd4/), [MAST calibration convention](https://outerspace.stsci.edu/plugins/viewsource/viewpagesrc.action?pageId=14563420), [Bell/Higgins interpolation code](https://github.com/keatonb/TESS_PRF/tree/ae1d06c28429df4b136952dbe09d521a9f8eba10). Download 08:44–08:45 UTC; initial cut analysis ~08:47–08:49 UTC; added SPOC CAL TPF and diagnostic comparison ~08:50–08:53 UTC, Dec 3, 2026.
* **Apertures and sky.** For calibrated pedestal-subtracted `FLUX`, average difference inside 22 quality-zero midpoints versus local linear flanks gives 9.0565 e−/s in the exact SPOC aperture, ~1,006 ppm. Aperture sums agree with archived SAP on all 85 usable local cadence pairs to max 0.0020 e−/s; `SAP_BKG` to max 0.00019 e−/s. Original TESScut exact same physical 11 pixels appear 1,784 ppm before subtracting outer-ring sky; after sky subtraction 1,020 ppm linear, 737 ppm quadratic. SPOC CAL exact aperture 1,006 ppm linear and ~771 ppm quadratic after additional ring median; includes already pipeline-subtracted sky. The SPOC removed sky model itself has a ~0.793 e−/s/pix local dip, total 8.719 e−/s in aperture (approximately as large as residual aperture dip). The larger-aperture reduction is substantial: 6 px 1,923 ppm; 11 px exact 1,006; 17 px 689; 28 px 533; 41 px 522 in CAL with no second sky subtraction. These apertures share pixels and noise. This reproducibly explains a substantial fraction of sensitivity to extraction, not a decomposition into identified astrophysical and instrumental sources.
* **Aperture sum is dominated by the wrong pixels.** CAL TPF zero-based pixel (5,5) alone loses 10.324 e−/s, 114% of the aperture's net loss, versus a true target PRF expectation of 29.0% (predicted 2.630 for this total). Adjacent (4,5), which should carry 16.4% of an on-target loss, instead brightens by 3.834 e−/s; (4,4) loses 5.692 e−/s (63% vs 6.6% predicted). Four exact-mask pixels brighten in the signed linear difference, including other surrounding pixels. Omitting only (5,5) changes net loss to **−1.268 e−/s**, a brightening; removing both big contributing pixels leaves −6.959 e−/s. Raw counts have the same sign in those key pixels before CAL background subtraction. 8–14 hour fixed template stress preserves a central loss of 10.48–11.55 e−/s throughout the width range, despite total losses of 8.41–9.80; quadratic flanks at 11 h give 6.25 central vs 6.61 total. Relative to aperture sum, the (5,5) excess is +7.69 e−/s, reached by 0/34 overlapping control windows in the same orbit and 7/106 in both. These are empirical comparisons, not independent trials or a false-alarm probability.
* **Point-source fit.** Fitted a linear or quadratic local time baseline outside the fixed transit window, delta = out minus in. In the 4.55-pixel-radius fitting disk fit signed direct-source flux after marginalizing constant and two sky gradients, with or without PRF x/y derivative modes. Regularize empirical covariance towards its diagonal (65%), training alternating baseline windows from same spacecraft orbit (17 train/17 test) or the complete two-orbit scene (53/53). Windows need supported flanks, are spaced five clean cadences (~2.5 h) and exclude event ±1.85 d and broad binary eclipse neighborhoods; deliberately overlapping controls are not independent. TPF fixed-target linear **−8.80 e−/s** (matched amplitude score −1.96; negative means brightening), quadratic **−6.90** (−1.66), linear with pixel-motion derivative **−8.25** (−1.77), linear with reported pointing regressors **−11.03** (−2.61). Learn weights on both orbits and result becomes weak **+1.59 e−/s** (0.32; 13/53 held windows at least as large). Pure-point free fits choose weak edge maxima 76–77″ under local calibration and change direction with baseline; this does not locate a source. Equal pixel weighting can give a positive point amplitude, which is sensitive to the bright core already seen to dominate; strong results do not persist across weighting. Genuine primary at BTJD 1551.19855 yields ~1,090 e−/s and localizes within 2.1″ under the same local fit. Independent empirical same-sector target-only templates from the actual primary eclipse near 1551.19855 and 1565.31052 both give −8.91 and −8.79 e−/s at the event under robust per-pixel weights; its nominal TIC/Gaia epoch shift of just 0.74″ doesn't change that result.
* **Location injection checks, not Planet recovery.** Insert official-PRF difference images into held controls at the fixed event scale (spatial injections commute with this fixed-box linear time fit). Fiducial target total rate 10,431 e−/s from local clean SAP, archived crowding 0.9897 and flux fraction 0.8543. At 500/1100 ppm apparent on-target, the same-orbit TPF fitted centroid is within 10″ in **3/17 and 9/17**, and **0/17** signal-present controls at either amplitude project as small/negative at the target as the actual event. In the two-orbit TPF weights the corresponding low projections are not zero. Nearest TIC 193068594 at 22.11″ (Gaia epoch) has actual fit **−2.57 e−/s**, whereas aperture-equivalent 500/1100 ppm injected there have median location error 4.52″/2.16″, giving better fit than target by Δχ²≥9 in **3/17 and 17/17**. That source has enough photons in principle: 0.7393/0.8485 relative PRF throughput, Tmag 15.8729 vs 10.4517, so a rough 8.5%/18.6% eclipse could give 500/1100 ppm. Bright TIC 193068602 at 62.78″ has nominal PRF fraction 0.0386 in exact aperture (Tmag 13.7032), needs roughly 22%/49% dimming, but the actual fit **−0.478 e−/s**; injected versions need 115/252 e−/s intrinsic loss and produce a strong distinct alternative in **17/17** residual scenes at both levels. In a complementary cube-injection check, scaling each of the two observed real primary eclipse images to 500 or 1100 ppm in the same aperture again yielded 0/17 projections as negative as the event for each amplitude and each template; explicit cadence-cube injections verified the linear difference-space injection algebra numerically. No independent optical epochs were collected. Unresolved companions can't be individually located. Do not use the fitted offsets, χ² differences or overlapping windows as planet false-positive probabilities.
* **Reproducible scripts.** `pixel.py` under `Pass10-work/pixel`: default cutout; `USE_TPF=1` calibrated TPF; pinned PRF, aperture, controls and PRF location/injections. `static_test.py` independently uses empirical eclipse footprints and robust diagonal pixel weights, positive-sign comparison and hot-core removal. `contributor.py` checks same masked TPF, raw and calibrated pixels, sky and sign-combined aperture contributors, with `metrics_tpf.json`, `static_tpf.log`, `contrib.json`, and `images_tpf.png` receipts. If portability is needed, include scripts in the report and substitute local paths to named public products and generic models. Fits alone don't uniquely identify CCD/readout, pointing, calibrated background, scattered light, nor do they estimate the probability of a smaller overlapping real transit.


## 4. Neighbours and independently published eclipses

**CONFIRMED: No catalogued neighbouring eclipsing binary was found in the catalogues actually checked; the target's catalogued primary and secondary cannot explain this slot under their linear clock. UNCERTAIN: An uncatalogued eclipsing blend or another source of aperiodic stellar variation is not excluded.** The closest Gaia source bright enough to be relevant is 22.11″ away and requires a large intrinsic fractional drop; the brighter source at 62.78″ could be relevant if it leaks even 1–2.3% as efficiently into the target aperture. This is a testable pixel hypothesis, not proof of an eclipsing neighbour.

### Catalogue scene, at the event's proper-motion epoch

[MAST catalogue services](https://mast.stsci.edu/api/v0/_services.html), `Mast.Catalogs.Tic.Cone` and `Mast.Catalogs.GaiaDR3.Cone`, came back with ten objects at 61.2″ and 51 entries each at 150″ around TIC J2000 RA 156.344732465902°, Dec −25.3469006759141°. TIC and Gaia source numbers agree for 50/51 in the larger cone; faint TIC 874690665 uses 5472490240135276032, while Gaia DR3 has 5472490240136871040 at the same position to <0.001″ (adopted as a **LIKELY positional alias**, not an archive-certified cross-release neighbor). This source is outside 60″ and too faint to change the conclusions. Target TIC identity also matches 2MASS J10252272−2520488 and TYC 6623-00909-1. Target Gaia DR3 RUWE in MAST was 1.2651, not the TTC/target-table 0.96; do not mix releases or infer single-star status. Nominal TIC v8 attributes R=1.3228 R☉, M=1.175 M☉, Teff 6166 K to the unresolved target; Gaia DR3 GSP-Phot Teff=6051 K, independently not a two-star solution. All ten DR3 sources within 60″, **including the known eclipsing target itself**, return variability flag `NOT_AVAILABLE` and NSS flag zero. Neither flag is evidence of constancy.

Separations below are target-relative at J2019.207 (about the Sector 9 observation) after linear Gaia J2016 proper-motion propagation, treating missing motion as zero, versus quoted cone distances measured from the TIC J2000 position. The target itself moves >0.6″ relative to that cone's center. TIC magnitudes are used for optimistic dilution budgets; Gaia G and RP illustrate stellar colour and no filter width equivalence is assumed.

| Sep ″ | TIC | Gaia DR3 | G | RP | Tmag | Complete extinction at equal throughput, max observed ppm | q min at 500 / 1142 ppm |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.00 | 193068592 | 5472491545806560384 | 10.835 | 10.393 | 10.452 | — | — |
| 22.11 | 193068594 | 5472490068337810048 | 16.663 | 15.790 | 15.873 | 6739 | 0.074 / 0.169 |
| 31.64 | 874690699 | 5472491541509687936 | 20.656 | 18.425 | 19.444 | 253 | 1.978 / 4.521 |
| 39.05 | 874690698 | 5472491472790208512 | 19.038 | 18.524 | 18.595 | 553 | 0.905 / 2.067 |
| 39.73 | 193068587 | 5472491575869427200 | 20.005 | 18.941 | 18.992 | 383 | 1.305 / 2.982 |
| 42.36 | 193068591 | 5472490274496240128 | 19.342 | 18.312 | 18.358 | 688 | 0.727 / 1.661 |
| 48.85 | 193068586 | 5472491575869427456 | 18.009 | 17.419 | 17.479 | 1544 | 0.324 / 0.739 |
| 51.80 | 874690659 | 5472490068336259840 | 20.594 | — | 20.299 | 115 | 4.345 / 9.931 |
| 53.50 | 874690658 | 5472490064040934656 | 19.567 | 18.590 | 18.794 | 460 | 1.087 / 2.484 |
| 57.97 | 193068588 | 5472490274496240512 | 17.137 | 16.608 | 16.680 | 3215 | 0.155 / 0.354 |
| 62.78 | 193068602 | 5472491477087147520 | 14.191 | 13.636 | 13.703 | 47664 | 0.010 / 0.023 |
| 89.25 | 874690667 | 5472490274494692480 | 19.956 | 18.903 | 19.336 | 279 | 1.790 / 4.090 |
| 120.14 | 193068576 | 5472491889403945984 | 13.402 | 12.945 | 13.011 | 86502 | 0.005 / 0.012 |

The last three rows are outside the requested 60″ but useful checks for aperture wings. For a neighbour-to-target intrinsic flux ratio `r=10**(-0.4*(T_nei-T_tgt))` and relative aperture throughput `q=eta_nei/eta_tgt`, an intrinsic eclipse fractional depth `D` makes an observed fractional dip no larger than `D*q*r/(1+q*r)` (set all other constant sources to zero to maximize the dip). Thus `qmin=d/((1-d)*r)` if the neighbor turns completely dark. At equal throughput the 22.11″ source would need a 7.42–16.95% intrinsic eclipse; if its relative throughput were q=0.25 this rises to 29.5–67.4%. TESS-SPOC S9 `CROWDSAP=0.98966503` and `FLFRCSAP=0.85426837` are model-derived headers: total contamination is about 10,335 ppm, not a localisation, and nominal `q<=1/0.8543=1.171` even if the neighbour's entire flux somehow fell in the target mask. The one DR3 variable in the 150″ cone, TIC 874690667, is 89.25″ away and nominally too faint to account for even 500 ppm at that maximal throughput (Tmag 19.3357, ≈327 ppm bound); the catalogue-mean-flux bound does not hold if its actual S9 flux was materially brighter. Gaia `vari_summary` has VAGN=1, VEB=0, and `vari_classifier_result` labels it AGN (classifier score 0.2823, not a posterior). Do not call this either an EB or a confirmed galaxy solely from the label.

### Known variables and the binary clock

| Catalogue snapshot and search | Result |
|---|---|
| [Gaia DR3 variability](https://cdsarc.cds.unistra.fr/viz-bin/cat/I/358), Harvard VizieR ASU mirror, `I/358/veb`, `varisum`, `vclassre` | 0 EBs at 61.2″ and 150″. An independent catalog-only positive cone, RA 295° Dec +44° radius 1200″, returned 29 VEB data rows through the same endpoint. The single variable classification in 150″ is described above. |
| [AAVSO VSX as distributed by VizieR](https://cdsarc.cds.unistra.fr/viz-bin/cat/B/vsx) `B/vsx/vsx`, dates in the response 2026-10-19 release metadata, Harvard mirror | 0 rows in both cones. Same request/parser at Algol returns beta Per (EA/SD, 2.867343 d), confirming query and parser response. Direct AAVSO endpoint returned HTTP 403; not counted as a null. |
| [Prša et al. TESS-EBs MAST release v1.0 S1–26](https://archive.stsci.edu/hlsp/tess-ebs) | All 4,584 rows; 0 matches by 150″ coordinate or scene TIC; nearest catalog row ≈6,857″ away. Fresh official CSV exactly matches the previous cached copy, not a separate measurement. |
| Kostov et al. TESS Ten Thousand Catalog [Table 3 new](https://content.cld.iop.org/journals/0067-0049/279/2/50/revision1/apjsade2d8t3_mrt.txt), [Table 4 known](https://content.cld.iop.org/journals/0067-0049/279/2/50/revision1/apjsade2d8t4_mrt.txt) | Full 7,936+2,065 records searched geographically and by matched scene TIC. The target alone is inside 150″, Table 3 line 3244. Next Table 3 row is ≈382″; no Table 4 match. |
| [CALNet `outputs/newecl.dat`](https://raw.githubusercontent.com/wangleon/CALNet/main/outputs/newecl.dat), 10,531 catalogue rows | 0 inner 150″/scene TIC matches; nearest catalogue row ≈274.5″. |
| [ASAS-SN Variables II/366](https://cdsarc.cds.unistra.fr/viz-bin/cat/II/366) `II/366/catv2021` Harvard mirror | 0 rows within 150″. |

From TTC Table 3 line 3244: P=14.111976 d; independent reference times Tprimary=2990.6201 and Tsecondary=2997.7622 BTJD, reported depth and duration 171 ppt/4.5 h and 12 ppt/5.3 h. Secondary phase computed from the exact reference times is 0.506102, not a stored 0.5 assumption. Nearest primary to the private slot at 1560.4011: **1565.310524** at cycle −101, slot is **117.826 h early**. Nearest secondary: **1558.340648** at cycle −102, slot is **49.451 h late**. Catalogue nearest half-phase approximation would be 1558.254536, 51.518 h earlier. Even including the half-lengths of both the tested 11 h box and the 5.3 h secondary, the closest nominal secondary is still >41 h clear. No neighbouring published eclipse epoch to propagate was found. This only excludes the specific periodic catalogue eclipses under the linear clock, not all binary-linked variability, an unknown companion, or a rare new neighbour eclipse.

### Reproducibility and limits

Scope: catalogue downloads only for comparators; no light inspected from a neighbouring or fenced source, no private files and no external communication. Target/design membership and aperture fence preflight are handled separately. Consulted actual MAST public cone payloads and official TESS-EB catalog metadata, column definitions and complete tables above, not an abstract-based secondary source. VizieR header-only payloads were validated by catalogue/table metadata and explicit `rs=...` echo. TAP failures were retained separately and not treated as empty data: ESA HTTP 429, AIP HTTP 200 maintenance HTML, CDS TAP HTTP 503, one ASU alias HTTP 404. MAST official Prša file name includes `lcf-ffi` despite header documentation elsewhere saying `lcf`; the old URL returned 404 before the 200 file was retrieved. At analysis time Gaia DR4 was **NOT TESTED** (not required to establish DR3 results).

Core commands and numerical reduction:
```python
# Catalogue requests: public MAST GET/Invoke via fence.mast; no photometry.
for svc in ('Mast.Catalogs.Tic.Cone', 'Mast.Catalogs.GaiaDR3.Cone'):
    rows = mast(svc, dict(ra=156.344732465902, dec=-25.3469006759141,
                          radius=150/3600))
# Public VizieR mirror: same format for Gaia, VSX and ASAS-SN cone receipts.
params = {'-source': 'I/358/veb', '-c': '156.344732465902 -25.3469006759141',
          '-c.rs': 150, '-out.all': 1}
r = requests.get('https://vizier.cfa.harvard.edu/viz-bin/asu-tsv',
                 params=params, timeout=20)
# Require HTTP 200, selected table and echoed cone, strip # metadata and
# the column / unit / dashed rows; the remainder is the data count.
epoch = Time(2457000+1560.4011, format='jd', scale='tdb').jyear
ra_epoch = ra2016 + (pmra or 0)*(epoch-2016) / (3.6e6*cos(radians(dec2016)))
dec_epoch = dec2016 + (pmdec or 0)*(epoch-2016) / 3.6e6
centre = ref_btjd + round((1560.4011-ref_btjd)/period_d)*period_d
r_flux = 10**(-0.4*(T_nei - T_tgt))
max_same_ap_ppm = 1e6*r_flux/(1+r_flux)
q_min_if_totally_dark = observed_fraction / ((1-observed_fraction)*r_flux)
```

UTC receipts: 08:44:13–08:44:18 TAP attempt and service statuses; 08:46:05–08:46:16 validated MAST and first VizieR 61.2″ cones; 08:47:33–08:47:46 expanded 150″ scene/cones, TTC and CALNet; 08:51:09–08:51:14 corrected official Prša CSV, Gaia classifier, ASAS-SN and VSX positive parser check; 08:52:21 Gaia VEB positive parser check. Core payload bytes: MAST Gaia DR3/TIC enlarged cone JSON 254,450/134,171 locally serialized bytes; Gaia DR3 VEB/summary/classifier Harvard 7,087/11,655/3,043; VSX 3,853; ASAS-SN 9,401; TTC 2,002,473 + 309,972; CALNet 1,263,960; Prša 1,898,138. Exact checksums in `analysis.log` beside `catalogs.py`, `mirrors.py`, `follow.py`, `more_catalogs.py`, `analyze.py`, and `scene.csv`.


## 5. Is that duration and depth physically possible?

**CONFIRMED as a feasibility calculation, actual orbital solution NOT TESTED.** A moving star changes the projected crossing velocity: approximately `T14 = 2 sqrt((R_*+Rp)^2−b²R_*²) / |v_p,sky−v_*,sky|` when the straight-line approximation holds. This is the mechanism in [Kostov et al., equations 3–5](https://arxiv.org/pdf/1210.3850). I used the exact two-dimensional projected separation instead, solving both first/fourth contact roots. Depth for uniform brightness and a non-grazing crossing: `delta = f_* (Rp/R_*)²` where `f_*` is the star's fraction of total aperture light. The TIC mass/radius are estimates of an unresolved source, not two individually measured masses. For 1.32 solar radii, a 500–1,100 ppm dip needs 3.2–4.8 Earth radii if the occulted component supplies all the light, 4.6–6.8 at half the light, or 6.4–9.6 at a quarter. Limb darkening, grazing and dilution alter these. A smaller secondary can produce the same diluted loss with a different planet radius.

I used nominal component masses 1.2/0.6 solar and radii 1.32/0.60 solar, coplanar nodes, and fit a hypothetical binary to the catalogue 4.5/5.3 h eclipse widths and 7.14210 d secondary delay, not to the weak event. The fit gives e=.31759, argument 88.36° under the code's convention, inclination 87.667°. Widths are catalogue estimates, treated as contact widths solely in this model. The inferred e is **not a measurement** and the almost-half-phase secondary by itself does not imply a circular orbit.

| Period ratio | Period (d) | Near-maximum central transit duration (h) in construction | Can make 11 h? | Passes this example's empirical spacing screen? |
|---:|---:|---:|---|---|
| 4 | 56.448 | 11.27 | yes geometrically | no |
| 5 | 70.560 | 12.55 | yes | no |
| 6 | 84.672 | 13.75 | yes | no |
| 8 | 112.896 | 15.99 | yes | yes |
| 10 | 141.120 | 18.09 | yes | yes |

At period ratio 8, a circular prograde 4.5 Earth-radius planet with sky inclination 89.3184°, impact parameter ~.749 and primary aperture flux fraction .95 yields **11.000 h and 926 ppm**. Contacts are at about −0.239/+0.220 d around the reported box center; no requirement that the box and contact mean coincide exactly. Spacing uses [Holman & Wiegert Eq. 3](https://physics.uwo.ca/~pwiegert/papers/1999AJ.117.621.pdf#page=7), an empirical circumbinary radius screen; critical period ratio 6.278 for the illustrative masses and eccentricity, not a universal stability limit. No long-term N-body fit or precession model was performed. For moving-star timing and precession I read [Armstrong et al., §§2.1 and 4.3–4.4](https://arxiv.org/pdf/1307.1076); for this report the cited derivations/sections, not all historical papers in full, were read. Code: physics.py.

**CONFIRMED independent clock sanity check.** The event phase is .652109, not near the catalogued secondary phase .50610. A half-period kludge alone could not prove that: an appropriately oriented eccentric binary can have a secondary at .652. The actually measured eclipse clock is what excludes it. Recovered in S9 fixed-box PDC: two primary depths ~102,932 and 102,757 ppm at predicted 1551.198548 and 1565.310524, and the real secondary ~7,425 ppm at 1558.340648. These are mean box depths, not mid-eclipse depths, so do not confuse them with TTC 171 and 12 ppt. The secondary center is **49.451 h** before the event and has an entirely different depth. Later sectors show the same known eclipses, not a sustained event-phase dip.

## 6. Other sectors and conditional transit coverage

**CONFIRMED fixed repeat search; no reliable repeat.** Excluded S9 from this search. Chose TESS-SPOC PDC when present, QLP detrended otherwise. QLP uses DET_FLUX at these later epochs, rather than the old KSPSAP_FLUX name; this is a schema adapter, not a different stream chosen after looking. Half-hour robust bins, quality zero, both TTC clocks ±0.37 d excluded, support ≥70% for the in-window and both flanks, 8/11/14 h boxes, local linear fit. Require |z|≥5 and signed 400–4,000 ppm; z divides by the larger of local MAD propagation and visit-specific empirical off-eclipse scatter for that width. Merge width/time duplicates within 0.625 d separately for each sign. Positive sign is a dip, flip sign a brightening. Threshold registered before inspecting new-sector flux. Rates are one-star nuisance measurements and not an upside-down global false-alarm model.

| Sector | 8 / 11 / 14 h window slots | Best dip z | Merged real / flip above threshold | 11 h known-time box recovery at 500 / 800 / 1,100 ppm (24 draws each) |
|---:|---|---:|---|---|
| 36 | 722 / 649 / 577 | 3.62 | 0 / 0 | 9 / 24 / 24 |
| 62 | 579 / 475 / 370 | 5.60 | 1 / 0 | 1 / 9 / 22 |
| 89 | 853 / 794 / 727 | 4.23 | 0 / 1 | 9 / 22 / 24 |
| 99 | 462 / 389 / 321 | 3.16 | 0 / 0 | 2 / 19 / 24 |
| 100 | 492 / 412 / 384 | 3.81 | 0 / 0 | 1 / 4 / 12 |
| Total | 3,108 / 2,719 / 2,379 = **8,206 dependent slots** | | **1 / 1** | **22 / 78 / 106 of 120** |

The injections were fixed independently spaced clock-eligible centers, a mean 11 h box into the **analysis input stream** and forced at known time; these are optimistic detectability checks, not blind recovery or upstream PDC transfer tests. Completeness at ~500 ppm is weak. Quality/exposure gaps, eclipses and product selection matter.

**S62 real alert, LIKELY local systematics; not checked by the second key.** BTJD 3007.17708, fixed 14 h, PDC 733 ppm; SAP 1,869, TARS 771, QLP detrended 177, QLP small 75 ppm. Nearest candidate-phase recurrence is not here. Twelve 200-s in-window TESS-SPOC samples marked 128, and half-hour support at 10 h fails; there is a large nearby brightening (−643 ppm at BTJD 3006.13542, z=−4.92, not a trigger). At pixel level the calibrated 16-pixel aperture loses 16.68 e−/s with wildly mixed signs (−30 to +25 e−/s per pixel). Independent same-sector eclipse template weighted cosine ~.43 for linear baseline falls to **.002** after adding the recorded x/y pointing and a quadratic baseline; the projected star-shaped aperture loss becomes **0.05 e−/s** even while the summed aperture loses **6.38 e−/s**. Inside/flank pointing shifts ~−.0043/−.0072 pixels. This is not an independent corroborated transit; we do not infer a planet period from the pair. File: tpf_repeats.py and product_probe.py.

**Fixed binary-phase controls, CONFIRMED.** Same phase in S9 one orbit earlier is +151 ppm PDC (weaker), S36 has a data hole, S62 first valid recurrence −55 ppm (brightening; second unusable), and S89 first usable recurrence −443 ppm (brightening; second unusable for the fixed full window). S99/S100 are unassessable for the locked PDC/QLP geometry at those phase sites. This does not support a second binary-locked shallow dip at phase .652. It also does not help a CBP model to ignore known photometric systematics.

**Forward windows, CONFIRMED conditional arithmetic, actual orbit UNCERTAIN.** A single transit does not date future transits to a few hours. For circular orbits with mass ratio .5 the stellar displacement makes same-conjunction envelopes about ±1.19–1.61 d for A, ±2.41–3.24 d for B, across 4–10 binary periods. Code anchors barycentric conjunction phase to the S9 time, steps r=4.00–10.00 in 0.01 and checks 81 locations in each branch window against actual quality/cadence plus the eclipse mask. At **516/601** ratios some A or B window has some usable 11 h support, but only **61/601** have any window wholly covered (all sampled locations), and 469/601 have any usable A coverage. Example nominal barycentric centers: 6× gives S62 near 2998.71; 7× gives S89 near 3732.47; 8× neither branch is covered in any other sector under this geometry; 9× grazes the S89 start around 3718.26. These overlapping ratios are not equal probability models or orbital exclusions.

Separately propagate the exact §5 Keplerian projection family for the example stability-allowed 6.28–10.00 grid, refitting the impact param for 11 h at S9 for each ratio; the model requires star in front/rear in the correct sense and actual circle overlap. **88/373** ratios allow a further primary crossing with support for an 11 h template; actual predicted durations at those opportunities need not themselves be 11 h. The demonstrated 8× fixture has no assessable repeat in these sectors. The only primary crossing in the fixed model grid within 0.3 d of the S62 anomaly, at 7.90×, predicts a **2.19 h**, grazing loss centered near BTJD 3007.36237, not the observed 14 h feature; forced depth at that predicted event is −170 ppm. This is a finite grid of an osculating two-body approximation, no derivatives of the real solution, no period posterior, no N-body precession or blanket exclusion. Keep S99/100 as geometry only. Code: repeat.py, forward.py, tpf_repeats.py and cutprobe.py.

## 7. Look-elsewhere, local controls and closure

**CONFIRMED denominator.** The original native fourth panel selected one TESS-SPOC visit each for 90 allowed design hosts; 85 completed. It searched the continuous usable light with **21 detrending widths**, overlapping centers and shared flags, not 340 independent trials. The **340** were injection opportunities for recovery only. Recount of the prepared timestamps gives **279,933** retained cadences pre-SAP intersection and rebin, nominal 1,678.93 exposure-days or 3,616 floored 11 h-equivalents across visits; split cadence interruptions and this becomes 3,102 fully contained blocks by the stated binning rule. Neither is the true number of effective trials. [Pass 9 accepted report, lines 163–182](https://github.com/M1Smacker/second-sun/blob/643732ab11cad774270de231f374e20afb2049fb/research/DONNIE-AUDIT-9-2026-12-03.md#L163-L182) and its embedded veto transfer, native search and shallow-localization code specify that branch. Five actual native review cards from the untouched real arm, zero flip. This was the weakest at 6.73; the other SNRs 14.85, 17.59, 29.01, 1,188.25. The four stronger cards were known eclipse or binary-clock recurrent cases. This pass supplies evidence for the fifth management disposition without changing the locked queue count.

**CONFIRMED fixed same-scene statistic.** Replayed the old target-template fit amplitude 6.66322 (old native projection units, not a sigma), with **10/152** off-clock random windows ≥ that value. With window membership changes at actual cadence ± inner/flank offsets, evaluate one center per continuous interval of constant membership. There are **5,364** elementary intervals in the partition, **10.46968 d** of eligible center time and **0.87165 d** above the chosen value: **8.3255%** of this fixed scene. Three disjoint qualifying ranges: 1549.6581–1549.9464, 1552.8106–1553.2623, 1563.4913–1563.6230. Holding a wider exclusion around the candidate of ±1.25/1.50 d gives 8.58/8.80%. These are not three planet events. For the original 152 centers only 149 distinct full cadence memberships exist; about 28% of all pairs share a used cadence. The result is conditional on this scene, the template and amplitude nominated after discovery, not a frequentist survey candidate p-value. It need not equal the stricter late-stage camera-flank residual rank quoted earlier; different statistic, noise model, sample and spatial gate.

**NOT TESTED: exact survey-wide probability of an accidental score ≥6.73 from pure noise alone.** There is no calibrated null for the full combination of cohort choices, tested native widths, masks, shape filters and real detector systematics. Do not turn 6.73 into a Gaussian six-sigma claim, multiply 152 in-scene controls by 85, or interpret a spotless flip arm as zero real false positives. Here a shared detector artifact is directly observed; noise-only probabilities cannot explain it more cleanly than the same-exposure evidence. A useful future false-alarm calculation would lock the full selection, inject smooth transits separately, preserve correlated spacecraft state in day/block surrogates, and compare whole-panel maxima across new allowed matched product/era groups. No retuning on this event.

**Operational decision.** Close the S9 and S62 slots for follow-up. Preserve S9 as a *known false trigger for vetting*, not as a perfectly modeled photons-only null. Before adopting a common-mode auto-hold, replay this case plus true injected dimmings during camera dips and the catalogued target-primary eclipses; measure missed target signals and flagged false calls at fixed review load. No pipeline edit is made and gain in real planets is unknown. Reopen only for a new clock/epoch with a convincingly localized transit, or a demonstrably target-shaped independent re-extraction at S9 that survives a locked background/pointing model, not a different aperture sum of the same corrupted frames.

## Reproduction and receipts

The embedded listings identify what ran, not a claim of bundled FITS data. Preserve both fences and target/product IDs if rerunning. Run the target inventory before the target-scene analyses, cammeta/camfetch before camera tests, and repeat before forward. Pass 9 data used here were already fence-guarded; the earlier report embeds fence.py, products.py and the exact old-image analysis. Its fourth-panel NPZ files are derived outputs, not distributed in this one-file report. Some program paths expect those products in a local folder named Pass9-work; place the public inputs there or adjust paths. Source paths below are relative. Catalogue scripts only query metadata. Entries labelled as Pass 10 in the pixel manifest are same-pass previously downloaded bytes, not a separate second observation. The archive may redeliver files; hashes identify the bytes tested.

### Byte ledger, UTC products snapshot
Accepted science payloads in this pass: **3,660,480 bytes** new target LC products, **1,684,800 bytes** reused target LC products, **39,121,920 bytes** newly acquired target TPFs, **26,410,890 bytes** new target TESScuts, **2,911,942 bytes** reused S9 cut, and **4,426,560 bytes** new guard-cleared control light curves. Accepted new target+control science assets total **73,619,850 bytes**. Separately 921,600 B of generic calibration PRFs, 8,119,704 B public control target-list metadata, 1,973,914 B engineering vectors, plus source catalogue and repo metadata; a full on-wire byte tally was not measured. Requests rejected during TESScut header-schema verification could transfer an extra set of cuts that was not retained; the recorded accepted sizes are not total attempted download sizes. A cached target LC is marked as such, not a fresh independent reduction.

#### Recorded LC and pixel products
| Sector | Product / URI basename | Bytes | SHA-256 | Provenance |
|---:|---|---:|---|---|
| 9 | QLP: `hlsp_qlp_tess_ffi_s0009-0000000193068592_tess_v01_llc.fits` | 74,880 | `a37b92cf2d523756480b69503d40955303254bf47768e56584688d0b85234fd2` | MAST |
| 9 | TESS-SPOC: `hlsp_tess-spoc_tess_phot_0000000193068592-s0009_tess_v1_lc.fits` | 152,640 | `5a41b06cdc6be550593d54ec0fa0343b8a77821a4e6a96fe37a34b52e96df24a` | Pass9 cache (release identity checked against archive later) |
| 36 | QLP: `hlsp_qlp_tess_ffi_s0036-0000000193068592_tess_v01_llc.fits` | 204,480 | `d685342095e105dc6ed71b90a3a431c405f2e6d905b431aa5c6365e44e447522` | MAST |
| 36 | TESS-SPOC: `hlsp_tess-spoc_tess_phot_0000000193068592-s0036_tess_v1_lc.fits` | 391,680 | `6756de9cca69b6b11a2683fff5e9bb852d9bb1b991278fdffa52a525b6b38d03` | Pass9 cache (release identity checked against archive later) |
| 62 | QLP: `hlsp_qlp_tess_ffi_s0062-0000000193068592_tess_v01_llc.fits` | 659,520 | `63e89db2601f26b6b73f4e0908ffbd9f2ee6fad16d937cb5170c8b5afc922500` | MAST |
| 9 | GSFC-ELEANOR-LITE: `hlsp_gsfc-eleanor-lite_tess_ffi_s0009-0000000193068592_tess_v1.0_lc.fits` | 100,800 | `56cfc7da6905055b18dbe12908f274acfc403cea3294445794dd0cdde8004413` | MAST |
| 62 | TESS-SPOC: `hlsp_tess-spoc_tess_phot_0000000193068592-s0062_tess_v1_lc.fits` | 1,140,480 | `c953f902578857a85cb4f8390e910de151320484b8a3a00ee4da876219806c70` | Pass9 cache (release identity checked against archive later) |
| 89 | QLP: `hlsp_qlp_tess_ffi_s0089-0000000193068592_tess_v01_llc.fits` | 696,960 | `79db51248876ad67bb0b5faad1a11d6d2d034ef2001711ba88c92c69b8d6d487` | MAST |
| 9 | TGLC: `hlsp_tglc_tess_ffi_gaiaid-5472491545806560384-s0009-cam2-ccd4_tess_v1_llc.fits` | 51,840 | `348fb4c39b37999a4f6c810268abd0ff426caf4f1b6f76ebfbe4487a73998dc9` | MAST |
| 99 | QLP: `hlsp_qlp_tess_ffi_s0099-0000000193068592_tess_v01_llc.fits` | 527,040 | `8272be5c452ecff5024ace9389898342e80c4c4428c030fb103d249a11f140c8` | MAST |
| 100 | QLP: `hlsp_qlp_tess_ffi_s0100-0000000193068592_tess_v01_llc.fits` | 679,680 | `e788e7edfb37cb44c0bcf27e74b59f6f2e5d9d554e9264328a582e8c13f2b6b5` | MAST |
| 9 | TARS: `hlsp_tars_tess_ffi_s0009-0000000193068592_tess_v01_lc.fits` | 25,920 | `0335bd0d15e351d2f957384511d289211eeaf52c007c53ebb3cb7b82a6890f28` | MAST |
| 9 | T16: `hlsp_t16_tess_ffi_s0009-cam2-ccd4-05472491545806560384_tess_v01_llc.fits` | 285,120 | `1613a2c4c09908d1b338cc44725a06d413a3e0eb28ea35bdcdc8c763dbefbb48` | MAST |
| 36 | TARS: `hlsp_tars_tess_ffi_s0036-0000000193068592_tess_v01_lc.fits` | 54,720 | `ac9d063b45aba5d219979e5cee7ed46b7447507e9a8a7d018029df70e3096a08` | MAST |
| 62 | TARS: `hlsp_tars_tess_ffi_s0062-0000000193068592_tess_v01_lc.fits` | 144,000 | `87ec5f0b6d64c58584f23d9286da0033cb640f15f05bebbf369739987a286c4b` | MAST |
| 89 | TARS: `hlsp_tars_tess_ffi_s0089-0000000193068592_tess_v01_lc.fits` | 155,520 | `b68d8f505817b645d09c13f3a38f6536f7c393f9b2d25863179ae34b6b487fa8` | MAST |
| 9 | cut: `TESScut` | 2,911,942 | `5f4a547ff04b0ca5ac789e2a308ae00b05f64aed64901a2fd11bc784a16d3423` | Pass9 |
| 36 | cut: `TESScut` | 2,010,498 | `2ec41eb7bb4838f452e290fee7f60fb012878f7762086bcfe10465293a271792` | MAST |
| 62 | cut: `TESScut` | 6,174,978 | `1f921bbc46e8fb9b41a60254b6d9aa3c5679a08a360af20c25d68656b05bf12b` | MAST |
| 89 | cut: `TESScut` | 6,932,418 | `767111767f6c16dc1c356002e26edd6f4f8220a8cf887402bf265da87d1fe13b` | MAST |
| 99 | cut: `TESScut` | 4,925,058 | `7d27d803662974351e0c3b2448ef6eba2e69075653fba3b6d98ef790b8373a3d` | MAST |
| 100 | cut: `TESScut` | 6,367,938 | `d9db406e1e5290a2a2a11ca32edc529e8e0f603b3242b5a056c0fd90db64c91e` | MAST |
| 9 | tpf: `TESS-SPOC archive TPF` | 3,003,840 | `50c7126385b4ccec44bd46d72a4ab53e0e28baf5d2de1a6b10e391fc74673764` | Pass10 |
| 36 | tpf: `TESS-SPOC archive TPF` | 8,881,920 | `6e046164d9b05d67989cd47faa0761aff774fe4935230b39e279db09ed9e1639` | Pass10 |
| 62 | tpf: `TESS-SPOC archive TPF` | 27,236,160 | `e501f56e73624a2ed4d3d6f735dd8afb5cba86b4d0eff1e5247056b9c6718388` | Pass10 |

#### Control receipts (positive comparison sample and disjoint reserve)
| TIC | sample | Gaia ID used for fence | nearest protected position, arcsec | SHA-256 |
|---:|---|---:|---:|---|
| 193095236 | primary 20 | 5469573716823872512 | 8477.79 | `36d0520d7b9f02448c8fca1822d41d0b4fcf57d2e9ea5dc0dc23bdf5d5480a7a` |
| 193068374 | primary 20 | 5472648982127335936 | 7631.77 | `3dc46d8cc5396ee2f7a058011e5a0b5f9a7d3d5125aa5c5f1eeb0764648f4086` |
| 193041528 | primary 20 | 5472550708979123328 | 6653.01 | `bd65a4ebd33603583ac5d1c5d8b075488b96c9e69c35d9eb9710bae261c217a4` |
| 193040389 | primary 20 | 5472524320700459648 | 5862.21 | `f6e2c8379a5acad80829267151f895efa4761e65bf3eccd5f6a12bce6c198643` |
| 193040199 | primary 20 | 5472462340027176960 | 5338.85 | `3663f202af52dea64a4c3c425153848ba7846573fe2232e975a9da1510381b53` |
| 193041935 | primary 20 | 5472443167294905600 | 5699.00 | `27ca1a3e0b5ccfa319fbd9a4d91f264c4fe5c5c1acc7ff243e2dc57d86deefb9` |
| 193068853 | primary 20 | 5469438957930708352 | 6808.17 | `368f21da1ed101447e06c1bb8d7ea755b60dd785ee2a8496cb750adef410f4d1` |
| 193095332 | primary 20 | 5469473248949686656 | 8263.32 | `d8b565c02aa11c4cea0709f206652970fba1d0f7c5a007e3084f746c98414d13` |
| 193093994 | primary 20 | 5472584214020655488 | 8511.39 | `9eb6989a843988ee36881e6a6974d9be4a817e3f0eaefc17fcbcc87123b5165b` |
| 193087619 | primary 20 | 5472648050117721984 | 7860.44 | `8afa7417451340a921ba1c02ee3b20ec0e869d987c8fbbb7b4ee6cd6ce77248f` |
| 193040482 | primary 20 | 5472562219491476352 | 6356.95 | `b7a1201b66582636f3d39a9a9e052eac4930eabca94a6cebdb32afc51bf97441` |
| 193028406 | primary 20 | 5472523672161781376 | 5608.09 | `e606d735086d1418f535c0cc1eb4e70d5a57652cb0a015776e13b301c1c71fad` |
| 193028632 | primary 20 | 5472459419451077120 | 5056.54 | `f36360cb5b73b8f28914f51906d6def201bbd5f1ee1c9d1de344f669c4198af3` |
| 193066936 | primary 20 | 5472446671988294528 | 6123.39 | `deb0f57d35d95a40ca04c9f1a06909770837040df29aaf2caa792c32a0c348a2` |
| 193089086 | primary 20 | 5469427752358846080 | 7403.54 | `9e87cdb501976210c3e4f6a3a7ff60b8b161e5b1838dae3595bffc3682cf0364` |
| 193095299 | primary 20 | 5469475688491114880 | 8402.03 | `6d6d0ffbf4cb3d6f8e4452c8795d3c5fa2096aed82e23d2f6734a55ad5679648` |
| 193041555 | primary 20 | 5472549162790898560 | 6553.78 | `ed49ec8dc83ce48aca01ee630df0237f9c2bdbace261566933aaec9586760390` |
| 193028454 | primary 20 | 5472520785943821952 | 5586.03 | `38de9ab4b57ad42f658968d64847c4c3ebc05e9c3d94a9bb40fe0af91f5b7aa2` |
| 193040229 | primary 20 | 5472468486125625856 | 5540.56 | `027dc7080f336b7937faac3c90f3d79ec15321f5a2901b54fec8bb83e2963176` |
| 193041841 | primary 20 | 5472462958504213888 | 5791.96 | `57f21399882b3a6ec3ec3a91f4845332c23c1d5af91a8a1b99d8281f887285b2` |
| 193087147 | reserve 9 | 5469437201286898944 | 6968.20 | `6c3f3089f3ba878d7e27603b0f43db8e717879eaea3dbc5b4f626dfb14a433ce` |
| 193094019 | reserve 9 | 5472585347891956992 | 8487.61 | `28007039b7df72907bbe05acce1bcb49655f3333c8d0a98def0fd4e64c9626dd` |
| 193088643 | reserve 9 | 5472601668765979136 | 8362.11 | `14cb7f5bd102ed371090002664048074ed9633ef9c0af9088dd4540ff0c7d96f` |
| 193040510 | reserve 9 | 5472563598177786240 | 6546.28 | `775d7b0ba70bb37e04b99f6a3adb185212755e4a2c4dc0f9a1f26203d003be1d` |
| 193027126 | reserve 9 | 5472533563470085120 | 5141.85 | `72c9dcc0f8f962f76e73c38314d16f2e542ad31834d35817460f19ccb51a0be4` |
| 193028674 | reserve 9 | 5472083249035619968 | 4841.16 | `5c81da9b3010288592ea01105948f5086c08c4025df77f43a3e5e553ccb96fc7` |
| 193041987 | reserve 9 | 5472438047692025088 | 5590.41 | `d2c2f8ae636c6092d4952a379884af77ae98077889e61ad3e3af3e727b20813d` |
| 193093630 | reserve 9 | 5469450777680772992 | 7888.22 | `f9a87af071dc60be80a776261a1b40a356304ab3b935dfaf4634aeadbcc34ec2` |
| 193088990 | reserve 9 | 5469467025540332800 | 7627.01 | `a40a505265c96ab2072dd2544a49caff79eaf31b34795e5d701bf9dde4ecb5e4` |

#### UTC experiment locks and executed code

##### repeat_lock.md

```text
# Pass 10 exploratory repeat search: fixed before opening any new-sector flux
Original event excluded from search. One preferred primary stream per S36, S62, S89, S99, S100 based on inventory availability only: TESS-SPOC PDCSAP when present; QLP KSPSAP_FLUX otherwise. SAP and other products are not trial selectors; measure at triggered centres after locking. Sector 99 flagged timing issue; retain for broad event windows, with provenance and explicit sensitivity excluding it. Times BTJD_TDB as in FITS. S9 is forced/vetted separately and not a blind repeat.
Use finite time/flux quality==0, aggregate in half-hour bins (require >=half expected cadences or one at 30-min), exclude ±0.37 d around each published primary and secondary, no time bridging. Freeze clock from TTC metadata (or independently fit eclipses without looking at residual transit search); report clock consequence. Fixed box 8, 11, 14 h centred every half-hour, include at least 70% cadence occupancy in box and each flank, flanks from |dt|=0.65 W to 1.8 W; separate counts before/after. Fit local linear nuisances on flanks, measure in-event drop; use the larger of MAD-white propagated error and scatter of equal-width forced depths measured at eligible off-eclipse centers in each visit (iterate no clipping beyond 1.4826 MAD). Trigger signed z>=5.0 or <=−5.0, abs depth 400–4000ppm, retained separately by sign with 0.625 d within-visit merging; no candidate-driven retuning. Show full unmerged & signed trial/opportunity counts, site-free 11 h event-tallies, and 500/800/1100 ppm model injection recovery per period hypothesis and sector if feasible. A repeat requires another product with same-sign forced fit AND evidence beyond single-sector pattern, not significance multiplication.
Coverage does not infer a period: use circular conjunction-clock scenarios at 4–10 Pbin with a crossing envelope from stellar barycentric motion (allow approximate ±3 d; show exact scenario from physics separately), distinguish no coverage, some phases/times covered, and whole window covered. Quote visibility likelihood only under specified geometry, not a blanket exclusion of periods. No light from any other target in this script.
```

##### inventory.py

```python
import sys,os,hashlib,datetime,io,re,json,math
from pathlib import Path
from urllib.request import urlopen
from urllib.parse import urlencode,quote
from concurrent.futures import ThreadPoolExecutor
H=Path(__file__).resolve().parent
P9=H.parent/'Pass9-work';sys.path.insert(0,str(P9));os.environ['P8_ROOT']=str(P9)
from products import mast,angular,csvrows,coords
from astropy.io import fits
I=193068592
F=json.loads((P9/'meta/fence_reference.json').read_text())
r1=csvrows(H/'sun/targets/r1_targets.csv')
assert {int(r['tic']) for r in r1 if r['list']=='g1'}==set(F['A'])
assert {int(r['tic']) for r in r1 if r['list'] in ('g2','g3') and r['design_seen']=='0'}==set(F['B'])
assert {int(r['tic']) for r in r1 if r['list'] in ('g2','g3') and r['design_seen']=='1'}==set(F['design'])
assert F['catalogue'][str(I)]['GAIA'] and I not in (1883519478,329864959) and I in F['design']
A=coords(I,F,'science');assert A and A['nearest_fence_arcsec']>500
ra,dec=A['J2000_ra'],A['J2000_dec']
print('TARGET FENCE',A, F['catalogue'][str(I)],flush=True)
def dump(x,p): (H/p).write_text(json.dumps(x,indent=2,default=str))
def urljson(url):
 with urlopen(url,timeout=60) as h:return json.load(h)
def targets():
 return mast('Mast.Caom.Filtered',{'columns':'*','filters':[{'paramName':'obs_collection','values':['TESS','HLSP']},{'paramName':'target_name','values':[str(I)]}]})
def caomcone():
 return mast('Mast.Caom.Cone',{'ra':ra,'dec':dec,'radius':2/3600})
def footprint():
 return urljson('https://mast.stsci.edu/tesscut/api/v0.1/sector?'+urlencode({'ra':ra,'dec':dec}))
def tglc():
 return mast('Mast.Catalogs.GaiaDR3.Cone',{'ra':ra,'dec':dec,'radius':6/3600})
def call(z):
 k,f=z
 try:
  o=f();dump(o,k+'.json'); print(k,len(o),flush=True)
 except Exception as e: print(k,repr(e),flush=True)
with ThreadPoolExecutor(4) as e:list(e.map(call,[('caom_target',targets),('footprint',footprint),('gaia_near',tglc)]))
def grab(x):
 uri=x.get('dataURL') or ''; p=x.get('provenance_name'); s=int(x.get('sequence_number') or -1)
 if p not in ('QLP','SPOC','TESS-SPOC','GSFC-ELEANOR-LITE','TGLC','T16','TARS') or not uri.endswith(('_lc.fits','_llc.fits')):return
 if p in ('TGLC','T16'):
  g=F['catalogue'][str(I)]['GAIA']
  assert g in uri and f's{s:04d}' in uri
  gs=json.loads((H/'gaia_near.json').read_text())
  assert len(gs)==1 and str(gs[0]['source_id'])==g
  gx=gs[0]['ra']-16*gs[0]['pmra']/3.6e6/math.cos(math.radians(gs[0]['dec']))
  gy=gs[0]['dec']-16*gs[0]['pmdec']/3.6e6
  assert angular(gx,gy,ra,dec)<.1
 elif p=='TARS':
  assert f'{I:016d}' in uri and f'sec_{s}_' in uri
 else:assert f'{I:016d}' in uri and f's{s:04d}' in uri
 dist=angular(x['s_ra'],x['s_dec'],ra,dec); assert dist<=2 and A['nearest_fence_arcsec']-dist>500
 d=H/'lc';d.mkdir(exist_ok=True)
 out=d/uri.split('/')[-1]; cache=P9/'lc'/str(I)/f'{s:04d}-{p}.fits'
 q='https://mast.stsci.edu/api/v0.1/Download/file?uri='+quote(uri,safe='')
 try:
  if out.exists():b=out.read_bytes(); src='Pass10 cache'
  elif cache.exists() and p=='TESS-SPOC':
   b=cache.read_bytes();src='Pass9 cache (release identity checked against archive later)'
  else:
   print('REQUEST',datetime.datetime.now(datetime.UTC).isoformat(),p,s,q,flush=True)
   with urlopen(q,timeout=120) as f:b=f.read()
   src='MAST'
  with fits.open(io.BytesIO(b),memmap=False) as h:
   he=h[0].header;hl=h[1].header
   if p in ('SPOC','QLP','TESS-SPOC'):
    assert int(he['TICID'])==I and int(he['SECTOR'])==s and hl['TIMESYS']=='TDB' and int(hl['BJDREFI'])==2457000
    assert angular(he['RA_OBJ'],he['DEC_OBJ'],ra,dec)<2
   else:
    print('ALT HEAD PRIVATE',p,s,{k:he.get(k,hl.get(k)) for k in ['TICID','TIC_ID','GAIAID','GAIA_ID','SECTOR','RA_OBJ','DEC_OBJ','RA','DEC','BJDREFI','TIMESYS']},h[1].columns.names,flush=True)
   heads={k:he.get(k,hl.get(k)) for k in ['CAMERA','CCD','DATA_REL','PROCVER','DATE','EXPOSURE','TIMEDEL','CROWDSAP','FLFRCSAP','TSTART','TSTOP']}
  if src=='MAST':out.write_bytes(b)
  return {**heads,'p':p,'s':s,'uri':uri,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'source':src,'path':str(cache if src.startswith('Pass9') else out)}
 except Exception as e:return {'p':p,'s':s,'uri':uri,'error':repr(e)}
paths={}
for x in json.loads((H/'caom_target.json').read_text()):
 uri=x.get('dataURL') or ''
 if uri:paths[uri]=x
with ThreadPoolExecutor(6) as e:
 results=[v for v in e.map(grab,paths.values()) if v]
dump(results,'lc_receipts.json');print(json.dumps(results,indent=1),flush=True)
```

##### product_probe.py

```python
from pathlib import Path
import json, numpy as np
from astropy.io import fits
# Load the functions without rerunning the repeat selector.
exec(open('repeat.py').read().split('R=json.loads')[0])
C2=3007.177083333333
for z in json.loads((H/'lc_receipts.json').read_text()):
 if z.get('s') not in (9,62) or 'error' in z:continue
 p=z['p'];s=z['s'];c=C if s==9 else C2;w=11 if s==9 else 14
 print('\nPRODUCT',p,s)
 with fits.open(z['path'],memmap=False) as q:
  t,g,cols,n,head=lc(z)
  if p=='T16':
   a=q[1].data;t=np.asarray(a['TMID_BJD'],float)
   g=np.zeros(len(t),int); cols={}
   for k in ['IFL1','IFL2','IFL3','IRM1','IRM2','IRM3','EPD1','EPD2','EPD3','TFA1','TFA2','TFA3']:
    yy=np.asarray(a[k],float)
    if k.startswith('IFL'):cols[k]=yy
    else:
     # Relative magnitudes: small astronomical magnitude increases correspond to flux decreases.
     cols[k]=10**(-.4*(yy-np.nanmedian(yy)))
   for k in ('FSV','FDV','FKV'):
    a0=np.asarray(a[k]);i=abs(t-c)<.5*w/24
    print(k,'in',int(i.sum()),'stats',np.nanmedian(a0[i]),np.unique(a0[i])[:20])
  if t is None:continue
  ss=abs(t-c)<.5*w/24
  print('QUALITY in',np.unique(g[ss],return_counts=True))
  if p=='TGLC':
   a=q[1].data
   for k in ('TESS_flags','TGLC_flags'):print(k,'in',np.unique(a[k][ss],return_counts=True))
   tt0=np.asarray(a['TESS_flags'],int);gg=np.asarray(a['TGLC_flags'],int)
   print('TGLC t range',float(t.min()),float(t.max()))
   policy=[('strict',tt0|gg),('only_tess',tt0),('only_tglc',gg),('unfiltered',np.zeros(len(t),int))]
  else:policy=[('strict',g),('unfiltered',np.zeros(len(t),int))]
  for name,mask in policy:
   for k,y in cols.items():
    m=np.nanmedian(y[(mask==0)&np.isfinite(y)])
    if not np.isfinite(m) or m<=0:continue
    tt,f,dt=rebin(t,(y/m-1)*1e6,mask)
    a=local(tt,f,c,w)
    print(name,k,([round(n,2) for n in a] if a else None),'10h',([round(n,2) for n in b] if (b:=local(tt,f,c,10)) else None))
```

##### pixels_fetch.py

```python
from pathlib import Path
import re,json,io,hashlib,datetime,zipfile
from concurrent.futures import ThreadPoolExecutor
from urllib.request import urlopen
from urllib.parse import urlencode,quote
import numpy as np
from astropy.io import fits
H=Path(__file__).resolve().parent
P9=H.parent/'Pass9-work'
i=193068592
f=json.loads((P9/'meta/fence_reference.json').read_text())
t=json.loads((P9/'meta/authorized_science.json').read_text())['targets'][str(i)]
assert i in f['design'] and i not in set(f['A'])|set(f['B'])|{1883519478,329864959}
assert t['nearest_fence_arcsec']>500 and not t['TIC_crossrelease_DR2_aliases']
assert f['catalogue'][str(i)]['GAIA'] not in {f['catalogue'][str(n)]['GAIA'] for n in f['A']+f['B']}
ra,dec=t['J2000_ra'],t['J2000_dec']
def run(q):
 s,p,cache,url=q
 try:
  if (H/'pixel_downloads'/(f'{s:04d}-{p}'+('.zip' if p=='cut' else '.fits'))).exists():
   fn=H/'pixel_downloads'/(f'{s:04d}-{p}'+('.zip' if p=='cut' else '.fits'));b=fn.read_bytes();src='Pass10'
  elif cache and cache.exists(): b=cache.read_bytes(); fn=cache; src='Pass9'
  else:
   print('REQUEST UTC',datetime.datetime.now(datetime.UTC).isoformat(),s,p,t['nearest_fence_arcsec'],url,flush=True)
   with urlopen(url,timeout=95) as f:b=f.read()
   src='MAST';fn=H/'pixel_downloads'/(f'{s:04d}-{p}'+('.zip' if p=='cut' else '.fits'))
  if p=='cut':
   with zipfile.ZipFile(io.BytesIO(b)) as z:
    a=[x for x in z.namelist() if x.endswith('.fits')];assert len(a)==1
    raw=z.read(a[0])
  else:raw=b
  with fits.open(io.BytesIO(raw),memmap=False) as f:
   h=f[0].header; h1=f[1].header
   assert h['SECTOR']==s and (p=='cut' or str(h.get('TICID',i)).strip()==str(i)), (s,p,h.get('SECTOR'),h.get('TICID'))
   assert abs(h['RA_OBJ']-ra)*3600<2 and abs(h['DEC_OBJ']-dec)*3600<2
   assert h.get('TIMESYS',h1.get('TIMESYS'))=='TDB' and h.get('BJDREFI',h1.get('BJDREFI'))==2457000
   tt=f[1].data['TIME'];g=f[1].data['QUALITY']
   assert np.count_nonzero(np.isfinite(tt))>10
   fields=[dict(h0=dict(f[0].header).get(k),h1=dict(f[1].header).get(k),key=k) for k in ['CAMERA','CCD','DRN','DATA_REL','DATE','EXPOSURE']]
   n=len(tt);trange=[float(np.nanmin(tt)),float(np.nanmax(tt))]
  if src=='MAST':fn.write_bytes(b)
  return dict(s=s,p=p,bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),src=src,fn=str(fn),n=n,trange=trange,fields=fields)
 except Exception as e:return dict(s=s,p=p,error=repr(e))
rows=[]
for s in json.loads((H/'footprint.json').read_text())['results']:
 s=int(s['sector']);url='https://mast.stsci.edu/tesscut/api/v0.1/astrocut?'+urlencode(dict(ra=ra,dec=dec,sector=s,x=11 if s==9 else 5,y=11 if s==9 else 5,units='px'))
 rows.append((s,'cut',P9/'card_pixels'/f'cut_{i}_{s}.zip',url))
for r in json.loads((H/'caom_target.json').read_text()):
 if r['provenance_name']!='TESS-SPOC':continue
 u=r['dataURL'].replace('_lc.fits','_tp.fits')
 assert str(f'{i:016d}') in u
 rows.append((int(r['sequence_number']),'tpf',None,'https://mast.stsci.edu/api/v0.1/Download/file?uri='+quote(u,safe='')))
(H/'pixel_downloads').mkdir(exist_ok=True)
with ThreadPoolExecutor(6) as e:o=list(e.map(run,rows))
(H/'pixel_fetch.json').write_text(json.dumps(o,indent=1));print(o,flush=True)
```

##### cutprobe.py

```python
from pathlib import Path
import json, zipfile,io
import numpy as np
from astropy.wcs import WCS
H=Path(__file__).resolve().parent
exec(open('repeat.py').read().split('R=json.loads')[0])
for z in json.loads((H/'pixel_fetch.json').read_text()):
 if z.get('p')!='cut' or 'error' in z:continue
 s=z['s']
 with zipfile.ZipFile(z['fn']) as v:
  raw=v.read(next(k for k in v.namelist() if k.endswith('.fits')))
 with fits.open(io.BytesIO(raw),memmap=False) as h:
  h0=h[0].header; a=h[1].data; w=WCS(h[2].header)
  x0,y0=w.all_world2pix(h0['RA_OBJ'],h0['DEC_OBJ'],0); t=np.asarray(a['TIME'],float)
  f=np.asarray(a['FLUX'],float);g=np.asarray(a['QUALITY'],int);y,x=np.indices(f.shape[1:]);r=np.hypot(x-x0,y-y0)
  ring=r>=4 if s==9 else r>=2.1
  base=np.median(f[:,ring],axis=1)
  wanted=[('primary',T0,4.5),('secondary',S0,5.3),('S9-phase',C,11)]
  if s==62:wanted.append(('S62-flag',3007.177083333333,14))
  qq=[]
  for n in (1.2,1.65,2.10) if s==9 else (1.65,):
   ap=r<n
   for label,y in [('raw',f[:,ap].sum(axis=1)),('ring',f[:,ap].sum(axis=1)-base*ap.sum())]:
    tt,ff,dt=rebin(t,1e6*(y/np.nanmedian(y[g==0])-1),g)
    for k,k0,d in wanted:
     lo=int(np.ceil((tt.min()-k0)/P));hi=int(np.floor((tt.max()-k0)/P))
     for j in (range(lo,hi+1) if k!='S62-flag' else [0]):
      ct=k0+j*P
      a=local(tt,ff,ct,d)
      qq.append(dict(k=k,n=j,t=ct,model=label,n_ap=int(ap.sum()),d=d,a=a))
  print(json.dumps(dict(s=s,origin=[float(x0),float(y0)],rows=qq)))
```

##### camera/analysis.lock.md

```text
Set before reading any control flux: compare first 20 metadata-ordered stars with verified Cam2 CCD4 TESS-SPOC files (same aperture extraction pipeline and 30-minute FFI cadence). No replacement based on a light curve. Equal weight across stars to prevent domination. Use exact TESS CADENCENO alignment, convert target BTJD−TIMECORR for same-exposure timing. Event: centered at supplied 1560.4011 with duration 11h, no offset/width selection. Require ≥14 valid in-window and ≥30 total flank rows. Primary quality excludes any nonzero SPOC quality value; secondary sensitivity drops only invalid flux. Robust linear slope/intercept through fixed symmetrical flanks 7.7–22h; use residual mean and report median as summary for comparators. Primary concordance: count depth >500 ppm and negative flux at target, and median camera common mode. Off-time calibration: every other independently stepped 1.0-day centre relative to event (nonoverlapping core times, potential flank dependencies), compare equal-coverage stars and standardized series; do not infer independent P-values. Pointing and background covariates have different units; report physically with shared-clock scatter, but don't infer causal fit merely from fixed-window excursion.
```

##### camera/nuisance.lock.md

```text
Conditional audit after primary camera share was seen. Fixed width and centre remain 11h and 1560.4011 (host TIME−TIMECORR), no recenter/duration scan. TESS-SPOC exact CADENCENO, QUALITY=0 exclusively. Off-event robust regressions in ±2 and ±4 days, reserve center and 7.7h either side, plus exclude catalog primary and any |flux−2d local median|>0.8% on training only (blind to core portal). Trends linear and coefficients fit alongside them, not trained inside event. Equal star camera SAP median built after each control's own ±1d running median; compare 3 nested feature sets: linear only, linear+median SAP, linear+median SAP+local SAP_BKG+pointing x+y. Score robust flank-calibrated event means for residual SAP and PDC. Recalibrate same pipeline for Sector 9 daily disjoint event cores (with overlapping training sets), and independently score half-offset daily disjoint cores; beyond ±one event width and skip target eclipses using data-independent catalog primary and sensitivity excluding large observed excursions separately. Purpose is classify residual after instrumental contamination, not estimate chance of a planet; all intervals/calibrations conditional.
Measured stellar centers 1551.198548/1565.310524 primary and 1544.228772/1558.340648 secondary (catalogue ephemerides, not fitted using event). Refined nightly calibration omits any event core within (11+stellar duration)/48 d from either predicted stellar midtime, and omits all training cadences within stellar half-duration plus 0.15d buffer. This correctly removes the known secondary at -2d that the primary-only calibration retained, then independently ranks the surviving candidate-S9 residual. Shape, depth and time threshold unchanged.
```

##### camera/cammeta.py

```python
import sys, csv, json, hashlib, re
from pathlib import Path
from math import *
from collections import Counter
import numpy as np
D=Path(__file__).resolve().parent
H=D.parent.parent/'Pass9-work'
import os
os.environ['P8_ROOT']=str(H)
sys.path.insert(0,str(H))
from fence import tic,mast
from products import angular
R=json.loads((H/'meta/fence_reference.json').read_text())
A=set(R['A']); B=set(R['B']); hard={1883519478,329864959}
assert len(A)==549 and len(B)==803
fences=A|B|hard
P=R['catalogue']['193068592']
def validgaia(x):
 return str(x or '').strip() not in ('','0','None','nan')
guard=[(k, R['catalogue'][str(k)]) for k in sorted(fences) if str(k) in R['catalogue']]
fgaia={str(x.get('GAIA')) for k,x in guard if validgaia(x.get('GAIA'))}
assert len(guard)==len(fences), sorted(fences-set(k for k,_ in guard))
assert all(isfinite(x['ra']) and isfinite(x['dec']) for _,x in guard)
def nearest(ra,dec):return min((angular(ra,dec,x['ra'],x['dec']),k) for k,x in guard)
rows=[]
for line in csv.reader((D/'s0009.csv').open()):
 if line[0].startswith('#'):continue
 i=int(line[0]);ra=float(line[1]);dec=float(line[2]);rr=angular(ra,dec,P['ra'],P['dec'])/3600
 if i in fences or not .07<rr<1.15:continue
 th=atan2((dec-P['dec']), (ra-P['ra'])*cos(radians(P['dec'])))%(2*pi)
 wedge=int(th/(2*pi)*8)
 # Distributed in azimuth; starting with radius 0.35 compared to target radius.
 rows.append((wedge,abs(rr-.45),i,ra,dec,rr))
rows.sort()
print('metadata file candidate list',len(rows), 'fence hash',R['targets_sha256'],flush=True)
# Use first ~22 in each wedge in a deterministic order without examining flux.
pool=[r for w in range(8) for r in [q for q in rows if q[0]==w][:22]]
print('TIC lookup',len(pool),flush=True)
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(4) as e:
 C={int(q['ID']):q for part in e.map(tic,[[r[2] for r in pool[j:j+44]] for j in range(0,len(pool),44)]) for q in part}
reasons=Counter()
qual=[]
for w,key,i,ra,dec,rr in pool:
 c=C.get(i,{})
 if not c or not validgaia(c.get('GAIA')):reasons['no TIC/Gaia']+=1;continue
 if str(c['GAIA']) in fgaia:reasons['Gaia fence']+=1;continue
 p=angular(ra,dec,c['ra'],c['dec'])
 if p>1:reasons['list position >1 arcsec']+=1;continue
 m,k=nearest(c['ra'],c['dec'])
 if m<=150:reasons['fence or scene']+=1;continue
 if not 8.5<=float(c.get('Tmag') or 99)<=12.3:reasons['magnitude']+=1;continue
 if i in R['design'] or str(i) not in R['catalogue']:
  qual.append(dict(wedge=w,i=i,rr=rr,listdelta=p,nearest=m,near_tic=k,**c))
 else:reasons['listed outside design']+=1
print('filter',dict(reasons),'wedge pool',dict(Counter(r['wedge'] for r in qual)),flush=True)
# Dedupe Gaia and space shots; 3 per wedge before detector crop and availability guard.
selected=[]
for n in range(8):
 for w in range(8):
  rr=[r for r in qual if r['wedge']==w]
  if n>=len(rr):continue
  r=rr[n]
  if any(z['GAIA']==r['GAIA'] or angular(z['ra'],z['dec'],r['ra'],r['dec'])<150 for z in selected):continue
  selected.append(r)
 if len(selected)>=26:break
print('metadata lock pool',len(selected),flush=True)
(D/'metadata.lock.json').write_text(json.dumps(selected,indent=1))
def products(sub):
 return mast('Mast.Caom.Filtered',{'columns':'*','filters':[{'paramName':'obs_collection','values':['HLSP']},{'paramName':'target_name','values':[str(r['i']) for r in sub]},{'paramName':'dataproduct_type','values':['timeseries']},{'paramName':'provenance_name','values':['TESS-SPOC']},{'paramName':'sequence_number','values':[9]}]})
with ThreadPoolExecutor(3) as e:
 sky=[q for grp in e.map(products,[selected[j:j+9] for j in range(0,len(selected),9)]) for q in grp]
S=[]
for r in selected:
 i=r['i']
 candidates=[q for q in sky if str(q['target_name'])==str(i) and q['sequence_number']==9 and re.fullmatch(r'mast:HLSP/[A-Za-z0-9_/.-]+_lc\.fits',q.get('dataURL') or '') and f'{i:016d}' in q['dataURL'] and 's0009' in q['dataURL']]
 candidates=[q for q in candidates if angular(q['s_ra'],q['s_dec'],r['ra'],r['dec'])<1 and nearest(q['s_ra'],q['s_dec'])[0]>149]
 if len(candidates)==1:
  q=candidates[0]
  S.append({**r,'obs_id':q['obs_id'],'uri':q['dataURL'],'archive_delta':angular(q['s_ra'],q['s_dec'],r['ra'],r['dec'])})
 else: print('metadata product skip',i,len(candidates),flush=True)
(D/'products.lock.json').write_text(json.dumps(S,indent=1)); print('metadata products',len(S),flush=True)
```

##### camera/camfetch.py

```python
import os,io,json,csv,sys,hashlib
from pathlib import Path
from urllib.parse import quote
from urllib.request import urlopen
from concurrent.futures import ThreadPoolExecutor
D=Path(__file__).resolve().parent
H=D.parent.parent/'Pass9-work'
os.environ['P8_ROOT']=str(H)
sys.path.insert(0,str(H))
from products import angular
from astropy.io import fits
from astropy import __version__ as astropy_version
R=json.loads((H/'meta/fence_reference.json').read_text())
A,B,design=map(lambda k:set(R[k]),('A','B','design'))
assert (len(A),len(B),len(design))==(549,803,704)
F=A|B|{1883519478,329864959}
meta={int(k):v for k,v in R['catalogue'].items()}
G={str(meta[i]['GAIA']) for i in F if meta[i]['GAIA']}
listed=set()
for path in (D.parent/'sun'/'targets').glob('*.csv'):
 with path.open() as f:
  reader=csv.DictReader(line for line in f if not line.startswith('#'))
  names=[name for name in reader.fieldnames or [] if name.lower() in ('tic','ticid','tic_id')]
  for row in reader:
   for name in names:
    s=(row.get(name) or '').strip()
    if s.isdigit(): listed.add(int(s))
def safe(r):
 i=r['i']; x,y=r['ra'],r['dec']; uri=r['uri']
 assert i not in F and (i in design or i not in listed)
 assert r['GAIA'] and str(r['GAIA']) not in G
 assert r['nearest']>150 and r['archive_delta']<1 and f'{i:016d}' in uri and 's0009' in uri
 assert min(angular(x,y,meta[j]['ra'],meta[j]['dec']) for j in F)>150
 print('pre-request guard:',i, r['GAIA'],round(r['nearest'],3),round(r['archive_delta'],4), flush=True)
 url='https://mast.stsci.edu/api/v0.1/Download/file?uri='+quote(uri,safe='')
 with urlopen(url,timeout=35) as f: raw=f.read()
 result={**r,'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw)}
 with fits.open(io.BytesIO(raw),memmap=False) as h:
  t=h[0].header; c=h[1].header; p=h[2].header
  assert t['TICID']==i and t['SECTOR']==9 and c['TIMESYS']=='TDB' and c['BJDREFI']==2457000
  assert angular(x,y,t['RA_OBJ'],t['DEC_OBJ'])<1
  result.update(camera=t['CAMERA'],ccd=t['CCD'],x=p.get('CRVAL1P'),y=p.get('CRVAL2P'),width=p.get('NAXIS1'),height=p.get('NAXIS2'))
  if (t['CAMERA'],t['CCD'])!=(2,4):
   result['skipped']='different detector';return result
  dest=D/'cache'/f'{i}.fits'
  dest.write_bytes(raw)
 return result
def run(r):
 try:return safe(r)
 except Exception as e:return {**r,'error':repr(e)}
if __name__=='__main__':
 (D/'cache').mkdir(exist_ok=True)
 a=json.loads((D/'products.lock.json').read_text())
 with ThreadPoolExecutor(8) as e:b=list(e.map(run,a))
 for r in b:
  print(r.get('i'),r.get('camera'),r.get('ccd'),r.get('x'),r.get('y'),r.get('bytes'),r.get('error'),r.get('skipped'),flush=True)
 print('download bytes',sum(r.get('bytes',0) for r in b), flush=True)
 (D/'products.receipts.json').write_text(json.dumps(b,indent=1))
```

##### camera/camscore.py

```python
from pathlib import Path
import numpy as np,json,sys,hashlib
from astropy.io import fits
from scipy.stats import pearsonr
from scipy.optimize import least_squares
D=Path(__file__).resolve().parent
H=D.parent.parent/'Pass9-work'
TREF=1560.4011
TT=193068592
def load(p,cols):
 with fits.open(p,memmap=False) as h:
  a=h[1].data
  z={c:np.array(a[c], dtype=(int if c in ('QUALITY','CADENCENO') else float)) for c in cols}
  z['size']=p.stat().st_size
  z['sha256']=hashlib.sha256(p.read_bytes()).hexdigest()
 return z
cols=['TIME','TIMECORR','CADENCENO','QUALITY','SAP_FLUX','PDCSAP_FLUX','SAP_BKG','POS_CORR1','POS_CORR2','MOM_CENTR1','MOM_CENTR2']
z=load(H/'lc'/str(TT)/'0009-TESS-SPOC.fits',cols)
cz=load(H/'lc'/str(TT)/'0009-QLP.fits',['TIME','CADENCENO','QUALITY','SAP_FLUX','KSPSAP_FLUX','SAP_BKG'])
raw={TT:z}
# Header-confirmed controls in immutable metadata-priority order.
recs=json.loads((D/'products.receipts.json').read_text())
controls=[r['i'] for r in recs if (r.get('camera'),r.get('ccd'))==(2,4)][:20]
for i in controls:raw[i]=load(D/'cache'/f'{i}.fits',cols)
t=z['TIME']
k=z['CADENCENO']
t0=t-z['TIMECORR']
expected=np.arange(-16,9)
def mad(x):return 1.4826*np.median(np.abs(x-np.median(x)))
def calc(r,c,f,clean=True, times=None,relative=True):
 ts=r['TIME']-r.get('TIMECORR',0) if times is None else times
 y=r[f]; dt=ts-c
 good=np.isfinite(ts)&np.isfinite(y)
 if clean:good&=r['QUALITY']==0
 inside=good&(abs(dt)<=11/48)
 flank=good&(abs(dt)>=7.7/24)&(abs(dt)<=22/24)
 if inside.sum()<14 or flank.sum()<30:return None
 level=np.median(y[flank])
 yy=y-level; xs=dt[flank];ys=yy[flank]
 coef=least_squares(lambda a:ys-(a[0]+a[1]*xs),[0,0],loss='soft_l1',f_scale=max(mad(ys),1e-7)).x
 v=yy-(coef[0]+coef[1]*dt)
 scale=(1e6/level if relative else 1)
 vv=v*scale
 series={int(ca):float(q) for ca,q,j in zip(r['CADENCENO'],vv,good&(abs(dt)<=22/24)) if j}
 return dict(depth=float(-np.mean(vv[inside])),med=float(-np.median(vv[inside])),inside=int(inside.sum()),flank=int(flank.sum()),mad=float(mad(vv[flank])),level=float(level),series=series,min_cad=int(r['CADENCENO'][inside].min()),max_cad=int(r['CADENCENO'][inside].max()))
center=float(TREF-np.interp(TREF,t[np.isfinite(t)],z['TIMECORR'][np.isfinite(t)]))
offset=abs(t-TREF)
qout=[]
for bit in range(16):
 v=(z['QUALITY']&(1<<bit))!=0
 if (v&np.isfinite(t)).any():
  j=np.nanargmin(np.where(v,offset,np.nan))
  qout.append((bit+1,1<<bit,float(t[j]),int(k[j]),float((t[j]-TREF)*24)))
qqlp=[(float(cz['TIME'][i]),int(cz['CADENCENO'][i]),int(cz['QUALITY'][i])) for i in np.flatnonzero(abs(cz['TIME']-TREF)<=11/48) if cz['QUALITY'][i]]
depths={}
for i,r in raw.items():
 depths[i]={f:calc(r,center,f,relative='CORR' not in f and 'CENTR' not in f) for f in cols[4:]}
summ={}
for f in ('SAP_FLUX','PDCSAP_FLUX','SAP_BKG','POS_CORR1','POS_CORR2'):
 ds=[(i,depths[i][f]['depth'],depths[i][f]['mad']) for i in controls if depths[i][f]]
 per=[x[1] for x in ds]
 summ[f]=dict(n=len(ds),median=float(np.median(per)),range=[float(min(per)),float(max(per))],n500=sum(y>500 for y in per),npositive=sum(y>0 for y in per),individual=ds)
 # camera ensemble time series: median in physical unit or ppm, same exposure
 d=depths[TT][f]
 if not d: continue
 series=d['series']; ensemble={}
 if f in ('SAP_FLUX', 'PDCSAP_FLUX', 'SAP_BKG'):
  for ki in series:
   widths=[depths[i][f]['series'][ki] for i,_,__ in ds if ki in depths[i][f]['series']]
   if len(widths)>=len(ds)/2: ensemble[ki]=float(np.median(widths))
 if ensemble:
  x=list(ensemble)
  summ[f]['ensemble_depth']=float(-np.mean([ensemble[j] for j in x if d['min_cad']<=j<=d['max_cad']]))
  summ[f]['r_target_vs_ensemble_all_pm22h']=float(pearsonr([series[j] for j in x],[ensemble[j] for j in x]).statistic)
  summ[f]['cadencewise_ensemble']=ensemble
place={}
for f in ('SAP_FLUX','PDCSAP_FLUX'):
 rows={}
 for delta in expected:
  if not delta:continue
  zz=[calc(raw[i],center+delta,f) for i in controls]
  per=[v['depth'] for v in zz if v]
  zz=calc(z,center+delta,f)
  rows[int(delta)]=dict(n=len(per),median=(float(np.median(per)) if per else None),target=(zz['depth'] if zz else None),n500=sum(p>500 for p in per))
 place[f]=rows
target_output={f:{k:v for k,v in d.items() if k!='series'} for f,d in depths[TT].items() if d}
out=dict(controls=controls, target_file_bytes=z['size'],target_file_sha256=z['sha256'],qnearest_spoc=qout,qindices_qlp=qqlp,
 nearest=f'{t[np.nanargmin(offset)]:.8f}', exact_utc_center_without_barycentric_correction=center,
 target=target_output, event_cadences=[int(j) for j in k[np.isfinite(t)&(abs(t0-center)<=11/48)]],
 cont=summ,place=place)
(D/'result.json').write_text(json.dumps(out,indent=1))
print('N/IDs',len(controls),controls)
print('target',json.dumps(target_output))
print('quality nearest',qout, 'qlp',qqlp)
print('group',{f:{k:r for k,r in v.items() if k not in ('individual','cadencewise_ensemble')} for f,v in summ.items()})
print('placebos',place)
```

##### camera/camscore_reserve.py

```python
from pathlib import Path
import numpy as np,json,sys,hashlib
from astropy.io import fits
from scipy.stats import pearsonr
from scipy.optimize import least_squares
D=Path(__file__).resolve().parent
H=D.parent.parent/'Pass9-work'
TREF=1560.4011
TT=193068592
def load(p,cols):
 with fits.open(p,memmap=False) as h:
  a=h[1].data
  z={c:np.array(a[c], dtype=(int if c in ('QUALITY','CADENCENO') else float)) for c in cols}
  z['size']=p.stat().st_size
  z['sha256']=hashlib.sha256(p.read_bytes()).hexdigest()
 return z
cols=['TIME','TIMECORR','CADENCENO','QUALITY','SAP_FLUX','PDCSAP_FLUX','SAP_BKG','POS_CORR1','POS_CORR2','MOM_CENTR1','MOM_CENTR2']
z=load(H/'lc'/str(TT)/'0009-TESS-SPOC.fits',cols)
cz=load(H/'lc'/str(TT)/'0009-QLP.fits',['TIME','CADENCENO','QUALITY','SAP_FLUX','KSPSAP_FLUX','SAP_BKG'])
raw={TT:z}
# Header-confirmed controls in immutable metadata-priority order.
recs=json.loads((D/'products.receipts.json').read_text())
controls=[r['i'] for r in recs if (r.get('camera'),r.get('ccd'))==(2,4)][20:]
for i in controls:raw[i]=load(D/'cache'/f'{i}.fits',cols)
t=z['TIME']
k=z['CADENCENO']
t0=t-z['TIMECORR']
expected=np.arange(-16,9)
def mad(x):return 1.4826*np.median(np.abs(x-np.median(x)))
def calc(r,c,f,clean=True, times=None,relative=True):
 ts=r['TIME']-r.get('TIMECORR',0) if times is None else times
 y=r[f]; dt=ts-c
 good=np.isfinite(ts)&np.isfinite(y)
 if clean:good&=r['QUALITY']==0
 inside=good&(abs(dt)<=11/48)
 flank=good&(abs(dt)>=7.7/24)&(abs(dt)<=22/24)
 if inside.sum()<14 or flank.sum()<30:return None
 level=np.median(y[flank])
 yy=y-level; xs=dt[flank];ys=yy[flank]
 coef=least_squares(lambda a:ys-(a[0]+a[1]*xs),[0,0],loss='soft_l1',f_scale=max(mad(ys),1e-7)).x
 v=yy-(coef[0]+coef[1]*dt)
 scale=(1e6/level if relative else 1)
 vv=v*scale
 series={int(ca):float(q) for ca,q,j in zip(r['CADENCENO'],vv,good&(abs(dt)<=22/24)) if j}
 return dict(depth=float(-np.mean(vv[inside])),med=float(-np.median(vv[inside])),inside=int(inside.sum()),flank=int(flank.sum()),mad=float(mad(vv[flank])),level=float(level),series=series,min_cad=int(r['CADENCENO'][inside].min()),max_cad=int(r['CADENCENO'][inside].max()))
center=float(TREF-np.interp(TREF,t[np.isfinite(t)],z['TIMECORR'][np.isfinite(t)]))
offset=abs(t-TREF)
qout=[]
for bit in range(16):
 v=(z['QUALITY']&(1<<bit))!=0
 if (v&np.isfinite(t)).any():
  j=np.nanargmin(np.where(v,offset,np.nan))
  qout.append((bit+1,1<<bit,float(t[j]),int(k[j]),float((t[j]-TREF)*24)))
qqlp=[(float(cz['TIME'][i]),int(cz['CADENCENO'][i]),int(cz['QUALITY'][i])) for i in np.flatnonzero(abs(cz['TIME']-TREF)<=11/48) if cz['QUALITY'][i]]
depths={}
for i,r in raw.items():
 depths[i]={f:calc(r,center,f,relative='CORR' not in f and 'CENTR' not in f) for f in cols[4:]}
summ={}
for f in ('SAP_FLUX','PDCSAP_FLUX','SAP_BKG','POS_CORR1','POS_CORR2'):
 ds=[(i,depths[i][f]['depth'],depths[i][f]['mad']) for i in controls if depths[i][f]]
 per=[x[1] for x in ds]
 summ[f]=dict(n=len(ds),median=float(np.median(per)),range=[float(min(per)),float(max(per))],n500=sum(y>500 for y in per),npositive=sum(y>0 for y in per),individual=ds)
 # camera ensemble time series: median in physical unit or ppm, same exposure
 d=depths[TT][f]
 if not d: continue
 series=d['series']; ensemble={}
 if f in ('SAP_FLUX', 'PDCSAP_FLUX', 'SAP_BKG'):
  for ki in series:
   widths=[depths[i][f]['series'][ki] for i,_,__ in ds if ki in depths[i][f]['series']]
   if len(widths)>=len(ds)/2: ensemble[ki]=float(np.median(widths))
 if ensemble:
  x=list(ensemble)
  summ[f]['ensemble_depth']=float(-np.mean([ensemble[j] for j in x if d['min_cad']<=j<=d['max_cad']]))
  summ[f]['r_target_vs_ensemble_all_pm22h']=float(pearsonr([series[j] for j in x],[ensemble[j] for j in x]).statistic)
  summ[f]['cadencewise_ensemble']=ensemble
place={}
for f in ('SAP_FLUX','PDCSAP_FLUX'):
 rows={}
 for delta in expected:
  if not delta:continue
  zz=[calc(raw[i],center+delta,f) for i in controls]
  per=[v['depth'] for v in zz if v]
  zz=calc(z,center+delta,f)
  rows[int(delta)]=dict(n=len(per),median=(float(np.median(per)) if per else None),target=(zz['depth'] if zz else None),n500=sum(p>500 for p in per))
 place[f]=rows
target_output={f:{k:v for k,v in d.items() if k!='series'} for f,d in depths[TT].items() if d}
out=dict(controls=controls, target_file_bytes=z['size'],target_file_sha256=z['sha256'],qnearest_spoc=qout,qindices_qlp=qqlp,
 nearest=f'{t[np.nanargmin(offset)]:.8f}', exact_utc_center_without_barycentric_correction=center,
 target=target_output, event_cadences=[int(j) for j in k[np.isfinite(t)&(abs(t0-center)<=11/48)]],
 cont=summ,place=place)
(D/'reserve_result.json').write_text(json.dumps(out,indent=1))
print('N/IDs',len(controls),controls)
print('target',json.dumps(target_output))
print('quality nearest',qout, 'qlp',qqlp)
print('group',{f:{k:r for k,r in v.items() if k not in ('individual','cadencewise_ensemble')} for f,v in summ.items()})
print('placebos',place)
```

##### camera/nuisance_both_ecl.py

```python
from pathlib import Path
import json,numpy as np
from astropy.io import fits
from scipy.optimize import least_squares
from scipy.ndimage import generic_filter
D=Path(__file__).resolve().parent
x=json.loads((D/'result.json').read_text())
T=193068592
controls=x['controls']; ids=[T]+controls
f=['SAP_FLUX','PDCSAP_FLUX','SAP_BKG','POS_CORR1','POS_CORR2']
data={}
for i in ids:
 p=(D/'../../Pass9-work/lc'/str(T)/'0009-TESS-SPOC.fits') if i==T else D/'cache'/f'{i}.fits'
 with fits.open(p,memmap=False) as h:
  z=h[1].data
  d={name:np.array(z[name]) for name in ('TIME','TIMECORR','CADENCENO','QUALITY',*f)}
  d['good']=np.isfinite(d['TIME'])&(d['QUALITY']==0); data[i]=d
t=data[T]['TIME']-data[T]['TIMECORR']; k=data[T]['CADENCENO']
e=x['exact_utc_center_without_barycentric_correction']
target={}
for i,d in data.items():
 m={int(k):j for j,k in enumerate(d['CADENCENO']) if d['good'][j]}
 target[i]={name:np.array([float(d[name][m[j]]) if j in m else np.nan for j in k]) for name in f}
target_medians={}
def nm(a):return np.nanmedian(a) if np.isfinite(a).any() else np.nan
for i,v in target.items():
 a=v['SAP_FLUX']
 target_medians[i]=1e6*(a/generic_filter(a,nm,97,mode='nearest')-1)
def mad(a):return 1.4826*np.nanmedian(abs(a-np.nanmedian(a)))
def evaluate(i,epoch,W,cov,flux):
 dt=t-epoch; inmask=abs(dt)<=11/48; guard=abs(dt)>7.7/24; outmask=guard&(abs(dt)<W)
 if inmask.sum()<14:return None
 y=target[i][flux]; lvl=np.nanmedian(y[outmask]); y=1e6*(y/lvl-1)
 mask=outmask&np.isfinite(y)
 # Catalog centers interpreted on target's BTJD; conservative eclipse exclusion for training:
 if i==T:
  for ec,dd in ((1565.310524,4.5),(1558.340648,5.3)):
   mask&=abs((data[T]["TIME"]-ec+14.111976/2)%14.111976-14.111976/2)>dd/48+.15
 # Loose clipping of strong intrinsic variation or a documented binary eclipse; no clip in event.
 trend=generic_filter(y,nm,97,mode='nearest')
 mask&=abs(y-trend)<8000
 test=inmask&np.isfinite(y)
 cross=np.nanmedian(np.array([target_medians[j] for j in controls if j!=i]),axis=0)
 if cov==0:C=np.array([np.ones(len(t)),dt]).T
 elif cov==1:C=np.array([np.ones(len(t)),dt,cross]).T
 else:C=np.array([np.ones(len(t)),dt,cross,*[target[i][name] for name in f[2:]]]).T
 valid=np.all(np.isfinite(C),axis=1)
 mask&=valid; test&=valid
 if min(mask.sum()/30,test.sum()/14)<1:return None
 X=C.copy(); sc=np.nanstd(X[mask,1:],axis=0); shift=np.nanmedian(X[mask,1:],axis=0)
 X[:,1:]=(X[:,1:]-shift)/np.maximum(sc,1e-10)
 coef=least_squares(lambda a:(y[mask]-X[mask]@a),np.zeros(X.shape[1]),loss='soft_l1',f_scale=250).x
 # Re-baseline fixed ±22h local out-of-event offset, to match primary statistic; slope retained from fit.
 r=y-X@coef
 baseline=mask&(abs(dt)<22/24)
 if baseline.sum()<25:return None
 amp=np.mean(r[baseline])-np.mean(r[test]); unc=mad(r[baseline])
 raw=np.mean(y[baseline])-np.mean(y[test]); predicted=np.mean((X@coef)[baseline])-np.mean((X@coef)[test])
 return dict(depth=float(amp),range=float(unc),raw=float(raw),predicted=float(predicted),nin=int(test.sum()),ntrain=int(mask.sum()),nbase=int(baseline.sum()),coeff=list(coef),r2=float(1-np.var(r[mask])/np.var(y[mask])))
def check_time(c):
 obs=c+np.interp(c,t[np.isfinite(t)],data[T]['TIMECORR'][np.isfinite(t)])
 return all(abs((obs-ec+14.111976/2)%14.111976-14.111976/2)>(11+dd)/48+.15 for ec,dd in ((1565.310524,4.5),(1558.340648,5.3)))
out={}
for i in ids:
 out[i]={f'{flux}/{W}/{m}':evaluate(i,e,W,m,flux) for flux in f[:2] for W in (2,4) for m in range(3)}
times0=list(range(-16,9)); times1=[j+.5 for j in range(-16,8)]
other={}
for d in sorted(times0+times1):
 if abs(d)<.8 or not check_time(e+d):continue
 other[d]={f'{flux}/{W}/{m}':evaluate(T,e+d,W,m,flux) for flux in f[:2] for W in (2,4) for m in range(3)}
print('TARGET with sample 20')
print(json.dumps(out[T],indent=1))
for k1,r in out[T].items():
 if r is None:continue
 c=[o[k1]['depth'] for j,o in out.items() if j!=T and o[k1] is not None]
 print(k1, 'target',round(r['depth'],1),'else',len(c),round(np.median(c),1) if c else None,'num_ge',sum(p>=r['depth'] for p in c))
 for typ,grid in [('daily',times0),('shifted',times1)]:
  arr=[(d,v[k1]['depth']) for d,v in other.items() if d in grid and v[k1] is not None]
  print(' ',typ,len(arr),'num_ge',sum(p>=r['depth'] for d,p in arr),'top',sorted(arr,key=lambda t:t[1],reverse=True)[:4])
(D/'nuisance_both_ecl.json').write_text(json.dumps(dict(target=T,rows=out,controls=other),indent=1,allow_nan=False))
```

##### camera/engscore.py

```python
import json,hashlib
from pathlib import Path
import numpy as np
from astropy.io import fits
D=Path(__file__).resolve().parent
R=json.loads((D/'result.json').read_text())
center=R['exact_utc_center_without_barycentric_correction']
f=D/'../../Pass9-work/lc/193068592/0009-TESS-SPOC.fits'
def detect(radio,name):
 p=D/name
 if not p.exists():return {}
 a=np.genfromtxt(p,delimiter=',',names=True,dtype=None,encoding='utf8',skip_header=42)
 if 'MidTime' not in a.dtype.names:
  print(a.dtype.names); return {}
 t=np.asarray(a['MidTime'],float); dt=t-center; ins=abs(dt)<=11/48
 with fits.open(f) as h:
  l=h[1].data;c=[int(j) for j in R['event_cadences']]
  tf=np.array([q['TIME']-q['TIMECORR'] for q in l if int(q['CADENCENO']) in c])
  match=((abs(t[:,None]-tf)).argmin(axis=0))
  assert np.array_equal(np.where(ins)[0],match), (np.where(ins)[0],match)
  seconds=(t[match]-tf)*86400
 res={'file':name,'bytes':p.stat().st_size,'sha':hashlib.sha256(p.read_bytes()).hexdigest(),'seconds_midpoint_mismatch':list(map(float,[seconds.min(),seconds.max()])),
      'n':int(ins.sum()), 'time':list(map(float,[t[ins].min(),t[ins].max()])), 'FFI': [a['FFIFile'][ins][0],a['FFIFile'][ins][-1]]}
 cols=('Quat_MIN_FOM','Quat_MIN_NUM_GSUSED','Quat_NBinned','Quat1_StdDev_SigClip','Quat2_StdDev_SigClip','Quat3_StdDev_SigClip','Quat4_StdDev_SigClip','Earth_Camera_Angle','Moon_Camera_Angle','Earth_Camera_Azimuth','Moon_Camera_Azimuth','Earth_Distance','Moon_Distance')
 for g in cols:
  y=np.asarray(a[g],float); flanks=(abs(dt)>=7.7/24)&(abs(dt)<=22/24)
  p0=y[ins]; p1=y[flanks]
  caps=lambda v: [float(np.nanmin(v)),float(np.nanmedian(v)),float(np.nanmax(v))] if np.isfinite(v).any() else None
  res[g]=dict(event=caps(p0),flank=caps(p1))
 return res
out={cam:detect(cam,n) for cam,n in [(1,'engineering_c1.csv'),(2,'engineering.csv'),(4,'engineering_c4.csv')]}
print(json.dumps(out,indent=1));(D/'engineering.json').write_text(json.dumps(out,indent=1))
```

##### pixel/pixel.py

```python
"""Pass10 fixed width, local pixel depth, empirical differential image and MAST-PRF replay.
Run from this containing directory with ../../Pass9-work/venv/bin/python.
Public stock TESS_PRF at commit ae1d06c; FFI cut is guarded prior Pass 9 archive TPF.
"""
import json,sys,hashlib,os
from pathlib import Path
from zipfile import ZipFile
from io import BytesIO
import numpy as np
from scipy.linalg import cholesky, solve_triangular
from scipy.stats import beta
from scipy.interpolate import CubicSpline
from astropy.io import fits
from astropy.wcs import WCS
from astropy.coordinates import SkyCoord
import astropy.units as u
sys.path.insert(0,str(Path('prf/src').resolve()))
from PRF.prf import TESS_PRF
P9=Path('../../Pass9-work')
id=193068592
geo=json.loads((P9/'meta/fence_reference.json').read_text())
a=json.loads((P9/'meta/authorized_science.json').read_text())['targets'][str(id)]
cat=geo['catalogue'][str(id)]
forb=set(geo['A']+geo['B']+[1883519478,329864959])
assert id in geo['design'] and id not in forb and cat['GAIA'] and str(cat['GAIA']) not in {
  str(geo['catalogue'][str(t)].get('GAIA')) for t in forb if str(t) in geo['catalogue']}
assert a['nearest_fence_arcsec']>500
use_tpf=os.environ.get("USE_TPF")=="1"
tag="_tpf" if use_tpf else ""
if use_tpf:
 path=Path('../pixel_downloads/0009-tpf.fits')
 h=fits.open(path)
 assert h[0].header['TICID']==id
else:
 path=P9/f'card_pixels/cut_{id}_9.zip'
 with ZipFile(path) as z:
  f=next(n for n in z.namelist() if n.endswith('.fits'))
  h=fits.open(BytesIO(z.read(f)))
hh=h[0].header
vref=h[1].header if use_tpf else hh
assert (hh['SECTOR'],hh['CAMERA'],hh['CCD'],vref['BJDREFI'],vref['TIMESYS'])==(9,2,4,2457000,'TDB')
w=WCS(h[2].header); ra,dec=cat['ra'],cat['dec']
assert np.hypot(hh['RA_OBJ']-ra,hh['DEC_OBJ']-dec)*3600<1
px,py=map(float,w.all_world2pix(ra,dec,0)); yy,xx=np.indices((11,11))
print("target pix",px,py,"phys origin",h[1].header['1CRV5P'],h[1].header['2CRV5P'])
data=h[1].data; t0=np.array(data['TIME'],float); q0=np.array(data['QUALITY'],int)
F0=np.array(data['FLUX'],float); 
corr0=np.column_stack([data['POS_CORR1'],data['POS_CORR2']])
C=1560.4011; D=11/24
for lo,hi in [(0,D/2),(D/2,0.9),(.9,1.4)]:
 sl=(abs(t0-C)<hi)&(abs(t0-C)>=lo)
 print('raw prep',lo,hi,sl.sum(),np.unique(q0[sl],return_counts=True),np.isfinite(corr0[sl]).sum(axis=0))
ok=np.isfinite(t0)&np.isfinite(F0).all(axis=(1,2))&((q0&24319)==0)
t,F=t0[ok],F0[ok]; corr=corr0[ok]
print('finite pointing corrections',np.isfinite(corr).sum(axis=0), 'time span',len(t))
P=14.111976; E=2990.6201
# Calendar mask for control windows only. Includes fixed nominal 0.5 secondary with generous margin.
pdelta=lambda x,phase=0: ((x-E)/P-phase+.5)%1-.5
assert abs(pdelta(C))*P>.6 and abs(pdelta(C,.5))*P>.6
r=np.hypot(xx-px,yy-py)
meta_near=json.loads((P9/'meta/shallow_gaia_guarded_cone.json').read_text())
_, fitid = fits.getdata(P9/f'lc/{id}/0009-TESS-SPOC.fits',1,header=True)
TLC=fits.open(P9/f'lc/{id}/0009-TESS-SPOC.fits')
td=TLC[1].data
print("SPOC aperture",[(k,TLC[0].header.get(k,TLC[1].header.get(k))) for k in ['CROWDSAP','FLFRCSAP','CROWDSAP','CAMERA','CCD']])
print('SPOC HDUs',[(a.name,getattr(a.data,'shape',None)) for a in TLC])
# Marginal distribution in each pixel is estimated on same duration, not independent-cadence shot noise.
def linfit(c,d=D, flex=False, point=False):
 dt=t-c
 inside=abs(dt)<d/2; flanks=(abs(dt)>.7*d)&(abs(dt)<.9)
 if min(sum(inside),sum(flanks&(dt<0)),sum(flanks&(dt>0)))<6:return None
 mask=inside|flanks
 if np.max(np.diff(t[mask]))>max(d*.7,.12):return None
 w0, w1 = [np.ones(len(t)),dt]
 X0=np.column_stack((w0,w1,dt**2) if flex else (w0,w1))
 if point:
  Z=corr-np.median(corr[flanks],axis=0)
  X0=np.column_stack((X0,Z*50))
  if not np.isfinite(X0[mask]).all():return None
 base=np.linalg.lstsq(X0[flanks],F[flanks].reshape(-1,121),rcond=None)[0]
 coef=np.linalg.lstsq(np.c_[X0,inside][mask],F[mask].reshape(-1,121),rcond=None)[0]
 return -coef[-1].reshape(11,11),base[0].reshape(11,11),inside,flanks
# A local straight line is the primary model; controlled windows from same spacecraft orbit.
cs=[float(t[j]) for j in range(0,len(t),5) if abs(t[j]-C)>1.85 and abs(pdelta(t[j]))*P>1.1 and abs(pdelta(t[j],.5))*P>1.25]
cs=[c for c in cs if linfit(c) is not None]
# Use separate spellings for all and same orbital segment, avoiding calibration on the event.
cs2=[c for c in cs if c>1556]
print('controls',len(cs),len(cs2),'all tv',t.min(),t.max())
# Fit controls and event separately. Terms are constant, x/y sky gradients and target-pointing derivative.
prf=TESS_PRF(2,4,9,h[1].header['1CRV5P']+px,h[1].header['2CRV5P']+py,localdatadir="models")
def model(x,y):return prf.locate(float(x),float(y),stampsize=(11,11))
event=linfit(C); assert event
Dmap,base,inside,flank=event
# Star's target-centered reference from a strong independent primary eclipse in this cut.
ep=E+P*np.round((1550-E)/P)
ecli=linfit(ep,4.5/24)
print("binary primary clk at",ep,"diff available",ecli is not None)
for ep1 in [1551.198548,1558.340648,1565.310524]:
 print("eclipse control",ep1,linfit(ep1,4.5/24) is not None)
prm=model(px,py)
dx=(model(px+.02,py)-model(px-.02,py))/.04
dy=(model(px,py+.02)-model(px,py-.02))/.04
# Local static photometry aperture with bg nearest independent outer ring. For this check design labels pre-existing.
ring=r>=4
print("Apertures; visual trend cannot be independent between sizes:")
aperout=[]
# Exact archive SPOC aperture from physical FITS origins (TESScut starts one row/col below SPOC).
k=(TLC[2].data&2)!=0
offx=TLC[2].header['CRVAL1P']-h[1].header['1CRV5P']
offy=TLC[2].header['CRVAL2P']-h[1].header['2CRV5P']
ky,kx=np.where(k)
assert offx==offy== (0 if use_tpf else 1) and k.sum()==11
exact=np.zeros((11,11),bool); exact[ky+offy,kx+offx]=True
print('Position corrections raw inside-minus-flank', np.median(corr[inside],axis=0)-np.median(corr[flank],axis=0))
for name,aperture in [(str(radius),r<=radius) for radius in [.60,1.01,1.27,1.60,1.9,2.3,3.0,3.6]]+[('TESS-SPOC',exact),('Sky r>=4',ring)]:
 n=aperture.sum()
 def ppm(a,b,sky=True):
  k=np.sum(a[aperture])
  m=np.sum(b[aperture])
  bg=np.median(a[ring])
  f=k-n*bg*sky
  den=m-n*np.median(b[ring])*sky
  return None if den<=0 else float(1e6*f/den)
 d,b,*_=linfit(C,flex=True); e,f,*_=linfit(C,point=True); k,l,*_=linfit(C,flex=True,point=True)
 depths=[ppm(Dmap,base,False),ppm(Dmap,base),ppm(d,b),ppm(e,f),ppm(k,l)]
 ctrl=[z for c in cs2 if (z:=ppm(*linfit(c)[:2])) is not None]
 n90= float(np.quantile(abs(np.asarray(ctrl)),.90)) if ctrl else None
 print(name,n,'linear raw, linear bg, quad bg, linear pointing bg, quad pointing bg ppm',
  [None if g is None else round(g,1) for g in depths],
  '90% absolute controls',n90,'PRF fraction',prm[aperture].sum(),'mean e/s raw difference',Dmap[aperture].mean())
 aperout.append(dict(aperture=name,n_pixels=int(n),depths_ppm=depths,control_abs_p90=n90,prf_fraction=float(prm[aperture].sum()),raw_loss_e_s_avg=float(Dmap[aperture].mean())))
t_sp=t<=C+D/2
target_rate=float(np.median(td['SAP_FLUX'][(abs(td['TIME']-C)<.9)&(td['QUALITY']==0)]))*TLC[0].header.get('CROWDSAP',TLC[1].header['CROWDSAP'])/TLC[0].header.get('FLFRCSAP',TLC[1].header['FLFRCSAP'])
print('estimated target e/s',target_rate)
if use_tpf:
 assert np.array_equal(td['CADENCENO'],data['CADENCENO'])
 aps=data['FLUX'][:,exact].sum(axis=1)
 bg=data['FLUX_BKG'][:,exact].sum(axis=1)
 same=(abs(t0-C)<.9)&np.isfinite(aps)&np.isfinite(td['SAP_FLUX'])&np.isfinite(bg)
 print('TPF exact aperture reproducibility vs archive sidecar N',sum(same),'max diffs SAP/BKG',np.max(abs(aps[same]-td['SAP_FLUX'][same])),np.max(abs(bg[same]-td['SAP_BKG'][same])))
 print('TPF sky-plane background removed by archive projected change e/s per pixel')
 x=(t-C); fbg=np.array(data['FLUX_BKG'],float)[ok]
 for ar in [exact,ring]:
  vbg=fbg[:,ar]
  mm=(inside|flank)&np.isfinite(vbg).all(axis=1)
  X=np.column_stack((np.ones(len(t)),t-C,inside))
  print(ar.sum(),sum(mm),'median per-pixel',np.nanmedian(-np.linalg.lstsq(X[mm],vbg[mm],rcond=None)[0][-1]))
# Position likelihood grid: central 4.6 px sphere; normalize fitted point source for sign and shape comparison.
# Fit pixels radius <=4.5, sufficient to contain near Gaia-source PRF. Nuisance directions whitened
# with empirical same-spell covariance, shrink toward per-pixel uncertainties. Scale in e/s.
sel=r<4.55
v=lambda x: x[sel]
pack=lambda arr: np.stack([v(x) for x in arr])
locs=[(float(x),float(y)) for x in px+np.arange(-3.6,3.61,.1) for y in py+np.arange(-3.6,3.61,.1) if np.hypot(x-px,y-py)<=3.7]
neigh=[]
for s in meta_near:
 if 0.05<s['distance']<=90/60:
  dyear=2019.208-2016.
  r0=s['ra']+(s.get('pmra') or 0)*dyear/(3.6e6*np.cos(np.deg2rad(s['dec'])))
  d0=s['dec']+(s.get('pmdec') or 0)*dyear/3.6e6
  x,y=map(float,w.all_world2pix(r0,d0,0))
  if np.hypot(x-px,y-py)<=3.7: neigh.append((str(s['source_id']),x,y,s['distance']*60,s['phot_g_mean_mag'],s.get('phot_rp_mean_mag')))
fixedloc=[(px,py)]+[(x,y) for n,x,y,*_ in neigh]
allps=pack([model(*xy) for xy in locs+fixedloc])
sky=[np.ones(r.shape),xx-px,yy-py]
def analyze(flex=False, subset=None, shrink=.65, motion=False, point=False):
 allctrl=np.stack([linfit(c,flex=flex,point=point)[0] for c in subset if linfit(c,flex=flex,point=point) is not None])
 ctrl=pack(allctrl)
 # Learn covariance on every other slot and measure matched scores on remaining. Report both roles
 # by repeated analysis, recognizing that 2h-separated control windows overlap.
 train,held=ctrl[::2],ctrl[1::2]
 V=np.cov(train,rowvar=False)
 sd=np.sqrt(np.diag(V)); sf=np.maximum(sd,1e-3)
 Sigma=(1-shrink)*V+shrink*np.diag(sf**2)
 chol=cholesky(Sigma,lower=True)
 whit=lambda m: solve_triangular(chol,np.asarray(m).T,lower=True).T
 H=whit(pack(sky+[dx,dy] if motion else sky))
 Q=np.linalg.qr(H.T)[0]
 res=lambda V: V-(V@Q)@Q.T
 S=res(whit(allps))
 ns=np.linalg.norm(S,axis=1)
 U=S/ns[:,None]
 fixed=v(linfit(C,flex=flex,point=point)[0])
 Efit=res(whit(fixed)); Z=Efit@U.T
 Hfit=res(whit(held)); Hz=Hfit@U.T
 pidx=len(locs)
 def imgrows(Zrow,j):return dict(x=float(locs[j][0]),y=float(locs[j][1]),offset_arcsec=float(np.hypot(locs[j][0]-px,locs[j][1]-py)*20.75),z=float(Zrow[j]),lost_e_s=float(max(Zrow[j],0)/ns[j]))
 best=imgrows(Z,int(np.argmax(Z[:pidx])))
 et=Z[pidx]/ns[pidx]
 tail=int(np.sum(Hz[:,pidx]>=Z[pidx])); 
 print('version',flex,len(subset),shrink,motion,point,'D target',float(et),float(Z[pidx]),'held tail',tail,len(held),'best',best)
 print('fit candidate controls tail free>=',int(np.sum(np.max(Hz[:,:pidx],axis=1)>=best['z'])),len(held))
 def src(k):
  return dict(z=float(Z[pidx+k]),delta_chi2_to_best=float(best['z']**2-max(Z[pidx+k],0)**2),lost_e_s=float(Z[pidx+k]/ns[pidx+k]))
 fixedrows=[src(k) for k in range(len(fixedloc))]
 # Fix same *measured aperture loss* for target and all test neighbors (given
 # a measured approximate apparent depth). Scale the off-target point-source loss
 # as 1/fraction in exact aperture. Large scales can exceed physically available light.
 # Inject into residual difference images from same orbit before repeating the fit.
 inj=[]
 frac=np.array([model(*xy)[exact].sum() for xy in fixedloc])
 for depth in [500,1100]:
  for k in range(len(fixedloc)):
   inj_flux=target_rate*depth*1e-6*frac[0]/frac[k]
   delta=Hfit+inj_flux*S[pidx+k]
   A=delta@U.T
   farg=np.array([locs[j] for j in np.argmax(A[:,:pidx],axis=1)])
   dst=np.linalg.norm(farg-np.array(fixedloc[k]),axis=1)*20.75
   tar=np.linalg.norm(farg-np.array(fixedloc[0]),axis=1)*20.75
   p0=np.maximum(A[:,pidx],0); pa=np.maximum(A[:,pidx+k],0)
   confirm=pa**2-p0**2 if k else np.full(len(pa),float('nan'))
   targ_recovery=A[:,pidx]/ns[pidx]
   inj.append(dict(position_index=k, depth_apparent_ppm=depth, injected_lost_e_s=float(inj_flux),
    aperture_fraction=float(frac[k]), sep_arcsec_median_p90=list(map(float,np.quantile(dst,[.5,.90]))),
    within10arcsec_of_target=int(sum(tar<10)), n=len(delta),
    target_fit_as_small_as_real=int(sum(targ_recovery<=et)),
    beats_target_delta_chi2_9_count=(int(sum(confirm>=9)) if k else None)))
 if not motion and not flex and ecli:
  Ecl=res(whit(v(ecli[0])))
  z=Ecl@U.T
  print('known primary eclipse localization',imgrows(z,int(np.argmax(z[:pidx]))))
 return dict(quadratic=flex,ncontrol=len(ctrl),nheld=len(held),shrink=shrink,motion=motion,point=point,held_target_range_e_s=list(map(float,np.quantile(Hz[:,pidx]/ns[pidx],[0,.1,.5,.9,1]))),best=best,target=fixedrows[0],fixed_neighbors=fixedrows[1:],target_tail=tail,free_tail=int(np.sum(np.max(Hz[:,:pidx],axis=1)>=best['z'])),injected=inj, covariance_nominal_chi2_target=float(np.sum(Efit**2)-max(Z[pidx],0)**2))
packs=[analyze(a,b,.65,c,d) for a,b,c,d in [
 (False,cs,False,False),(False,cs2,False,False),(True,cs2,False,False),
 (False,cs2,True,False),(False,cs,False,True),(False,cs2,False,True),
 (True,cs2,False,True)]]
print('neighbors',neigh)
for k,n in enumerate(neigh):
 if n[4] < 18.1: print(n,'primary strict same orbit',packs[1]['fixed_neighbors'][k], 'offtarget injected most relevant', [j for j in packs[1]['injected'] if j['position_index']==k+1])
for i in [0,1,2,3,4,5,6]:
 print('inject target',i,packs[i]['held_target_range_e_s'],[j for j in packs[i]['injected'] if j['position_index']==0])
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
fig,ax=plt.subplots(1,3,figsize=(12,4))
for A,Z,title in zip(ax,[Dmap,prm,Dmap-prm*packs[1]['target']['lost_e_s']],['event difference (e/s)','normalized target PRF','raw residual (e/s; sky retained)']):
 q1=A.imshow(Z,origin='lower',cmap='RdBu_r'); A.plot(px,py,'k+')
 for name,x,y,sep,g,rp in neigh: A.plot(x,y,'gx',alpha=.5)
 A.set_title(title); fig.colorbar(q1,ax=A,shrink=.7)
fig.savefig('images'+tag+'.png',dpi=140)
result=dict(tic=id,scene_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),scene_bytes=path.stat().st_size,center=C,width_hour=D*24,target_xy=[px,py],target_fence_separation_arcsec=a['nearest_fence_arcsec'],phase=float(pdelta(C)%1),target_e_s=target_rate,control_centres=cs,same_orbit_control_centres=cs2,neighbors=neigh,apertures=aperout,packs=packs)
Path('metrics'+tag+'.json').write_text(json.dumps(result,indent=2))
```

##### pixel/contributor.py

```python
"""Per-pixel flux and background contributors for exact 11-pixel TESS SPOC mask."""
import os
os.environ['USE_TPF']='1'
from pixel import *
# Raw exposure scale from primary header or FFI seconds; reported counts in original units.
qq=t0-C
raw=data['RAW_CNTS'][ok]; bg=data['FLUX_BKG'][ok]
# Force same epochs and time basis for all matrices.
def coef(q, quad=False, point=False, dur=D, focus=None):
 c=C if focus is None else focus
 dt=t-c
 e=(abs(dt)<dur/2); f=(abs(dt)>.7*dur)&(abs(dt)<.9)
 X=[np.ones(len(t)),dt]
 if quad: X.append(dt**2)
 if point:X.extend(corr.T)
 X.append(e)
 X=np.asarray(X).T
 k=e|f
 y=np.asarray(q).reshape(len(t),-1)
 cs=[]
 for ry in y.T:
  f=k&np.isfinite(ry)
  c=np.linalg.lstsq(X[f],ry[f],rcond=None)[0]
  cs.append(-c[-1])
 return np.array(cs).reshape(q.shape[1:])
A,B,R=[coef(x) for x in [F,bg,raw]]
As=coef(F,point=True)
Bsum=np.nansum(B[exact]); Asum=np.nansum(A[exact]); Rsum=np.nansum(R[exact]);
print("A/B/R aperture losses",Asum,Bsum,Rsum)
print("x,y, fracPRF (% sum), CAL loss e/s, point-adjusted, BKG loss, RAW_CNTS loss")
rows=[]
for y,x in zip(*np.where(exact)):
 z=[int(x),int(y),float(prm[y,x]*100/np.sum(prm[exact])),float(A[y,x]),float(As[y,x]),float(B[y,x]),float(R[y,x])]
 rows.append(z); print(list(np.round(z,5)))
se=lambda x:np.sum(x[exact])
col,row=int(np.argmax(prm)%11),int(np.argmax(prm)//11)
print("central fraction of exact nominal sum",A[row,col]/Asum, "nominal from PRF",prm[row,col]/se(prm))
c=[coef(F,dur=.33),coef(F,dur=.375),coef(F,dur=.50),coef(F,dur=.58),coef(F,quad=True)]
print("width/baseline robustness aperture",[(float(se(a)),float(a[row,col])) for a in c])
# Assess paired pixel surplus/deficit in each event with the same exact aperture.
# For celestial dimming, PRF weights specify the expected fractions; use the observed
# aperture total so this statistic is sensitive to shape even if the depth fits.
# Omit arbitrary electron scaling: e/s change projected by f_j and the total sum.
selxy=[(5,5),(4,5),(4,4)]
shape=[]
for ctrl in ['last','all']:
 selcs=cs2 if ctrl=='last' else cs
 ctrl_maps=np.stack([linfit(cc)[0] for cc in selcs])
 for x,y in selxy:
  a0=prm[y,x]/se(prm)
  difference=A[y,x]-Asum*a0
  distribution=ctrl_maps[:,y,x]-np.sum(ctrl_maps[:,exact],axis=1)*a0
  shape.append(dict(group=ctrl,x=x,y=y,diff_e_s=float(difference),
   median=float(np.median(distribution)), q10q90=list(map(float,np.quantile(distribution,[.10,.9]))),
   empirical_as_extreme=int(sum(abs(distribution)>=abs(difference))),n=len(distribution)))
for a in shape: print('shape',a)
print("no-centre exact aperture lost e/s",Asum-A[row,col],"two positive anomalous pixels removed", Asum-A[row,col]-A[4,4])
Path('contrib.json').write_text(json.dumps(dict(columns=['x','y','expected_aperture_loss_percent','cal_loss_e_s','cal_point_loss_e_s','bkg_model_loss_e_s','raw_counts_loss'],rows=rows,shape_errors=shape),indent=2))
```

##### pixel/static_test.py

```python
"""Supplement: known-eclipse template, weighted fits, robustness to hot central pixel.
Import pixel.py (runs core receipt); run environment/path as with pixel.py, set OpenBLAS threads=1.
"""
from pixel import *
gaia=next(s for s in meta_near if str(s['source_id'])==str(cat['GAIA']))
dt_year=2019.208-2016
ga=(gaia['ra']+(gaia.get('pmra') or 0)*dt_year/(3.6e6*np.cos(np.deg2rad(gaia['dec']))),gaia['dec']+(gaia.get('pmdec') or 0)*dt_year/3.6e6)
pxg,pyg=map(float,w.all_world2pix(*ga,0))
print('Gaia target nominal on-silicon shift', (pxg-px,pyg-py),np.hypot(pxg-px,pyg-py)*20.75)
# build strong known eclipse templates from independent same-sector epochs. Normalize to
# an identical total target-only change on central radius 3 px (excluding any pedestal).
em={}
for c,d in [(1551.198548,4.5/24),(1565.310524,4.5/24)]:
 em[str(c)]=linfit(c,d)[0]
 print('known eclipse integrated e/s, sky ring median',np.sum(em[str(c)][r<3]),np.median(em[str(c)][ring]))
em={k:(d-np.median(d[ring]))/np.sum((d-np.median(d[ring]))[r<3])*prm[r<3].sum() for k,d in em.items()}
points={'catalogue_target':prm,'gaia_epoch_target':model(pxg,pyg),**em}
cent=np.unravel_index(np.argmax(prm),prm.shape)
stat=[]
for flexible in [False,True]:
 for s in ['all','last','first']:
  ctr=cs if s=='all' else cs2 if s=='last' else [c for c in cs if c<1555]
  dv=np.stack([linfit(c,flex=flexible)[0] for c in ctr])
  for rej in [False,True]:
   keep=(r<4.55)
   if rej:keep[cent]=False
   sig=1.4826*np.median(abs(dv-np.median(dv,axis=0)),axis=0)
   dmap=linfit(C,flex=flexible)[0]
   for key,m in points.items():
    X=np.stack([m,*sky],axis=-1)
    X=X[keep]/sig[keep,None]
    # Solve source coefficient independently of total aperture photometry or free position.
    P=np.linalg.pinv(X)[0]
    v0=float(P@(dmap[keep]/sig[keep]))
    vc=(dv[:,keep]/sig[keep])@P
    stat.append(dict(template=key,all_or_last_or_first_orbit=s,centrej=rej,quad=flexible,
      amplitude_e_s=v0, percentile_e_s=list(map(float,np.quantile(vc,[.10,.50,.90]))),
      n_ge=int(sum(vc>=v0)),n_ctrl=len(vc),n_ge_plant500=int(sum(vc+target_rate*.0005<=v0)),n_ge_plant1100=int(sum(vc+target_rate*.0011<=v0))))
 # Cadence-dependent full 11px sky (annular fit) and core; coefficient on 1st/2nd half template vs same fixed flanks.
 var=[]
 for k,m in points.items():
  X=np.stack([m,*sky],axis=-1)
  X=X[sel]
  pm=np.linalg.pinv(X)[0]
  of=np.linalg.lstsq(np.column_stack([np.ones(len(t)),t-C])[flank],F[flank][:,sel],rcond=None)[0]
  rem=F[:,sel]- np.column_stack([np.ones(len(t)),t-C])@of
  coef=rem@pm
  var.append(dict(template=k,depth_firsthalf_e_s=-float(coef[inside&(t<C)].mean()),
    depth_lasthalf_e_s=-float(coef[inside&(t>C)].mean())))
 print('linear temporal model independent estimate first-half vs second-half',var)
 print('aperture summaries',[(tuple(row),round(float(Dmap[tuple(row)]),3),round(float(prm[tuple(row)]),5)) for row in np.argwhere(prm>.05)])
# Validate injection transfer on *empirical* stellar eclipse images, not only an ideal PRF.
# Calibrate held-out same-orbit on one width, forward insert scaled true eclipse into real 11h
# comparison cadence frames, then recompute frozen spatial and temporal projection.
ctrl=cs2[1::2]
D0=np.array([linfit(cc)[0] for cc in ctrl])
T0=np.array([linfit(cc)[0] for cc in cs2[::2]])
sig=np.maximum(1e-6,1.4826*np.median(abs(T0-np.median(T0,axis=0)),axis=0))
for ep,oldpr in em.items():
 X=np.stack([oldpr,*sky],axis=-1)[sel]/sig[sel,None]
 Y=np.linalg.pinv(X)[0]
 op=lambda z: z[...,sel]/sig[sel] @ Y
 eventamp=float(op(Dmap))
 for ppm in [500,1100]:
  target=target_rate*ppm*1e-6*prm[exact].sum()/oldpr[exact].sum()
  U=np.array([linfit(cc)[2] for cc in ctrl])
  observed=np.array(op(D0+target*oldpr))
  print('known eclipse remapped controls',ep,ppm,'drop<=event',int(sum(observed<=eventamp)),'count',len(observed),'event fit',eventamp)
  for K in range(min(3,len(U))):
   before=F.copy()
   F[U[K]]-=target*oldpr
   after=linfit(ctrl[K])[0]
   F[:]=before
   np.testing.assert_allclose(after,D0[K]+target*oldpr,atol=1e-11)
Path('static'+tag+'.json').write_text(json.dumps(stat,indent=2))
for r in stat:
 if not r['quad'] and r['all_or_last_or_first_orbit']=='last':print(r)
```

##### neighbors/catalogs.py

```python
import requests
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from datetime import datetime, timezone
ra,dec=156.344732465902,-25.3469006759141
g="https://gea.esac.esa.int/tap-server/tap/sync"
a="https://gaia.aip.de/tap/sync"
v="https://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync"
cone=lambda r,d,a=ra,b=dec: f"1=CONTAINS(POINT('ICRS',{r},{d}),CIRCLE('ICRS',{a},{b},0.0170))"
ga=f"SELECT source_id,ra,dec,pmra,pmdec,parallax,ruwe,phot_g_mean_mag,phot_bp_mean_mag,phot_rp_mean_mag,phot_variable_flag,non_single_star,DISTANCE(POINT('ICRS',ra,dec),POINT('ICRS',{ra},{dec}))*3600 AS sep FROM gaiadr3.gaia_source WHERE {cone('ra','dec')} ORDER BY sep"
queries={
'gaia_esa':(g,ga),'gaia_aip':(a,ga),
'vsx':(v,f'SELECT TOP 100 * FROM "B/vsx/vsx" WHERE {cone("RAJ2000","DEJ2000")}'),
'tic':(v,f'SELECT TOP 200 * FROM "IV/39/tic82" WHERE {cone("RAJ2000","DEJ2000")}'),
'gaiaeb':(g, f"SELECT e.* FROM gaiadr3.vari_eclipsing_binary e JOIN gaiadr3.gaia_source s ON e.source_id=s.source_id WHERE {cone('s.ra','s.dec')}"),
'gaia_varclass':(g, f"SELECT e.* FROM gaiadr3.vari_classifier_result e JOIN gaiadr3.gaia_source s ON e.source_id=s.source_id WHERE {cone('s.ra','s.dec')}"),
'gaiaDR4':(a, f"SELECT e.* FROM gaiadr4.vari_eclipsing_binary e JOIN gaiadr4.gaia_source s ON e.source_id=s.source_id WHERE {cone('s.ra','s.dec')}"),
}
def run(entry):
 name,(url,q)=entry
 try:
  resp=requests.get(url,params={'REQUEST':'doQuery','LANG':'ADQL','FORMAT':'csv','QUERY':q},timeout=45)
  print(datetime.now(timezone.utc).isoformat(),name,resp.status_code,len(resp.content),resp.url,flush=True)
  Path(name+(".csv" if resp.ok else ".error")).write_bytes(resp.content)
 except Exception as e:
  print(datetime.now(timezone.utc).isoformat(),name,repr(e),flush=True)
if __name__=='__main__':
 with ThreadPoolExecutor(max_workers=8) as ex:list(ex.map(run,queries.items()))
```

##### neighbors/mirrors.py

```python
from catalogs import *
from math import sin,cos,radians,degrees,acos
import sys,json
sys.path.insert(0,'../../Pass9-work')
from fence import mast
def mrun(name,service):
 try:
  z=mast(service,dict(ra=ra,dec=dec,radius=0.0170))
  Path(name+'.json').write_text(json.dumps(z,indent=1))
  print(datetime.now(timezone.utc).isoformat(),name,service,len(z),flush=True)
 except Exception as e:print(datetime.now(timezone.utc).isoformat(),name,repr(e),flush=True)
def get(name,url,args):
 try:
  x=requests.get(url,params=args,timeout=20);print(datetime.now(timezone.utc).isoformat(),name,x.status_code,len(x.content),x.url,flush=True)
  Path(name+'.response').write_bytes(x.content)
 except Exception as e:print(datetime.now(timezone.utc).isoformat(),name,repr(e),flush=True)
urls={
'aavso':('https://www.aavso.org/vsx/index.php',dict(view='api.list',ra=ra,dec=dec,radius=0.0170,tomag=22,format='xml')),
'vsx_harvard':('https://vizier.cfa.harvard.edu/viz-bin/asu-tsv',{'-source':'B/vsx/vsx','-c':f'{ra} {dec}','-c.rs':61.2,'-out.all':1}),
'vsx_cds':('https://vizier.cds.unistra.fr/viz-bin/asu-tsv',{'-source':'B/vsx/vsx','-c':f'{ra} {dec}','-c.rs':61.2,'-out.all':1}),
'gaia_cds_table':('https://vizier.cds.unistra.fr/viz-bin/asu-tsv',{'-source':'I/358/veb','-c':f'{ra} {dec}','-c.rs':61.2,'-out.all':1}),
'gaia_harvard_table':('https://vizier.cfa.harvard.edu/viz-bin/asu-tsv',{'-source':'I/358/veb','-c':f'{ra} {dec}','-c.rs':61.2,'-out.all':1}),
'gaia_heidelberg_tables':('https://dc.g-vo.org/tap/sync',dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY="SELECT table_name FROM TAP_SCHEMA.tables WHERE table_name LIKE '%eb%' OR table_name LIKE '%eclips%' OR table_name LIKE '%vsx%'")),
'gaia_ari_tables':('https://gaia.ari.uni-heidelberg.de/tap/sync',dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY="SELECT table_name FROM TAP_SCHEMA.tables WHERE table_name LIKE '%eclips%' OR table_name LIKE '%classifier%'")),
}
if __name__=='__main__':
 with ThreadPoolExecutor(max_workers=12) as pool:
  fut=[pool.submit(get,name,*val) for name,val in urls.items()]+[pool.submit(mrun,name,svc) for name,svc in [('mastgaia','Mast.Catalogs.GaiaDR3.Cone'),('masttic','Mast.Catalogs.Tic.Cone')]]
  for f in fut:f.result()
```

##### neighbors/follow.py

```python
from mirrors import *
h='https://vizier.cfa.harvard.edu/viz-bin/asu-tsv'
ttc='https://content.cld.iop.org/journals/0067-0049/279/2/50/revision1'
targets=[
 ('VSX_150',h,{'-source':'B/vsx/vsx','-c':f'{ra} {dec}','-c.rs':150,'-out.all':1}),
 ('varisum_150',h,{'-source':'I/358/varisum','-c':f'{ra} {dec}','-c.rs':150,'-out.all':1}),
 ('veb_150',h,{'-source':'I/358/veb','-c':f'{ra} {dec}','-c.rs':150,'-out.all':1}),
 ('vars_150',h,{'-source':'II/366/catalog','-c':f'{ra} {dec}','-c.rs':150,'-out.all':1}),
 ('ASASSN_new_150',h,{'-source':'II/367/catalog','-c':f'{ra} {dec}','-c.rs':150,'-out.all':1}),
 ('var_name_cont',h,{'-source':'B/vsx/vsx','-c':'291.053083 +43.992611','-c.rs':30,'-out.all':1}), # Generic catalogue query/format check
 ('ttc3',ttc+'/apjsade2d8t3_mrt.txt',{}),
 ('ttc4',ttc+'/apjsade2d8t4_mrt.txt',{}),
 ('calnet','https://raw.githubusercontent.com/wangleon/CALNet/main/outputs/newecl.dat',{}),
]
def coneget(name,service,radius):
 try:
  z=mast(service,dict(ra=ra,dec=dec,radius=radius))
  Path(name+'.json').write_text(json.dumps(z,indent=1))
  print(datetime.now(timezone.utc).isoformat(),name,service,len(z),flush=True)
 except Exception as e:print(datetime.now(timezone.utc).isoformat(),name,repr(e),flush=True)
if __name__=='__main__':
 with ThreadPoolExecutor(max_workers=10) as pool:
  fut=[pool.submit(get,*r) for r in targets]+[pool.submit(coneget,name,svc,150/3600) for name,svc in [('mastgaia150','Mast.Catalogs.GaiaDR3.Cone'),('masttic150','Mast.Catalogs.Tic.Cone')]]
  for f in fut:f.result()
```

##### neighbors/more_catalogs.py

```python
from follow import *
def vz(name, table, r=150, c=f'{ra} {dec}', **kw):
 return name,h,{'-source':table,'-c':c,'-c.rs':r,'-out.all':1,**kw}
u="https://archive.stsci.edu/hlsps/tess-ebs/hlsp_tess-ebs_tess_lcf-ffi_s0001-s0026_tess_v1.0_cat.csv"
rows=[vz('class_150','I/358/vclassre'),vz('asas_150','II/366/catv2021'),vz('VSX_positive','B/vsx/vsx',30,'47.04221855 +40.95564667'),vz('VEB_positive','I/358/veb',100,'266.41683 -29.00781'),('prsa_bulk',u,{})]
with ThreadPoolExecutor(max_workers=6) as pool:
 for f in [pool.submit(get,*r) for r in rows]:f.result()
```

##### neighbors/analyze.py

```python
import csv,json,math,hashlib
from pathlib import Path
from datetime import datetime,timezone
from astropy.coordinates import SkyCoord
from astropy.time import Time
from astropy import units as u
from catalogs import ra,dec
here=Path(__file__).resolve().parent
target=193068592
tic=json.load(open('masttic150.json'))
gaia=json.load(open('mastgaia150.json'))
tmap={str(t['GAIA']):t for t in tic if t['GAIA']}
assert len(tmap)==len(tic)==len(gaia)==51
ids={str(g['source_id']) for g in gaia}
assert ids-set(tmap)=={'5472490240136871040'} and set(tmap)-ids=={'5472490240135276032'}
tmap['5472490240136871040']=tmap.pop('5472490240135276032') # identical to 0.001 arcsec; inspect alias in report
T0=SkyCoord(ra*u.deg,dec*u.deg,frame='icrs')
epoch=float(Time(2457000+1560.4011,format='jd',scale='tdb').jyear)
def gaia_at(g):
 return SkyCoord((g['ra']+(g['pmra'] or 0)*(epoch-2016)/3600000/math.cos(math.radians(g['dec'])))*u.deg,
                 (g['dec']+(g['pmdec'] or 0)*(epoch-2016)/3600000)*u.deg,frame='icrs')
g0=next(g for g in gaia if tmap[str(g['source_id'])]['ID']==target)
T19=gaia_at(g0)
TM=tmap[str(g0['source_id'])]['Tmag']
print('UTC',datetime.now(timezone.utc).isoformat(),'Jyear',epoch,'Gaia target',T19,'TIC target',TM)
print({k:tmap[str(g0['source_id'])].get(k) for k in ['ID','GAIA','GAIAmag','Vmag','Tmag','mass','rad','Teff','logg','contratio','TWOMASS','TYC','version','eneg']})
print({k:g0.get(k) for k in ['source_id','phot_variable_flag','non_single_star','ruwe','radial_velocity','radial_velocity_error','teff_gspphot']})
radii=[]
for g in gaia:
 t=tmap[str(g['source_id'])]; x=gaia_at(g)
 rs=float(x.separation(T19).arcsecond)
 r=10**(-.4*(t['Tmag']-TM)); total=r/(1+r)
 radii.append((rs,t['ID'],str(g['source_id']),g['phot_g_mean_mag'],g['phot_rp_mean_mag'],t['Tmag'],x.ra.deg,x.dec.deg,g['phot_variable_flag'],g['non_single_star'],total*1e6,100*500e-6/total,100*1142e-6/total,500e-6/((1-500e-6)*r),1142e-6/((1-1142e-6)*r)))
radii.sort()
fields='Sep_arcsec TIC GaiaDR3 G RP Tmag RA_event Dec_event DR3_flag DR3_NSS MaxDip_equalAperture_ppm MinLoss500pct_equal MinLoss1142pct_equal MinThroughput500_qrel MinThroughput1142_qrel'.split()
with open('scene.csv','w') as o:
 w=csv.writer(o);w.writerow(fields);w.writerows(radii)
print('TIC/Gaia matched objects incl target:',len(radii),'<=60',sum(z[0]<=60 for z in radii))
for rec in radii:
 if rec[0]<=65 or rec[8]=='VARIABLE' or (rec[5]<17 and rec[0]<150):
  print(*[f'{x:.7f}' if isinstance(x,float) else x for x in rec])
known_ids={t['ID'] for t in tic}
catalogs={}
def sep_day(r,d):
 dr=math.radians(r-ra); dd=math.radians(d-dec)
 h=math.sin(dd/2)**2+math.cos(math.radians(d))*math.cos(math.radians(dec))*math.sin(dr/2)**2
 return math.degrees(2*math.asin(math.sqrt(min(1,h))))*3600
def src(vals,r,d):
 return tuple([float(sep_day(r,d)),*vals])
try:
 with open('prsa_bulk.response') as f:
  rows=list(csv.DictReader(f))
  assert len(rows)>4000
  catalogs['Prsa public v1.0']= [src((int(a['tess_id']),a['period']),float(a['ra']),float(a['dec'])) for a in rows]
except (AssertionError,FileNotFoundError):
 pass
with open('../../Pass9-work/meta/prsa.csv') as f:
 catalogs['Prsa cached live']= [src((int(a['tess_id']),a['period']),float(a['ra']),float(a['dec'])) for a in csv.DictReader(f)]
for i in (3,4):
 with open(f'ttc{i}.response') as f:
  rows = [a.split(maxsplit=3) for a in f if a[:10].strip().isdigit()]
  catalogs[f'TTC{i}']=[src((int(row[0]),row[3].strip()),float(row[1]),float(row[2])) for row in rows]
with open('calnet.response') as f:
 rows=[a for a in f if a[:10].strip().isdigit()]
 catalogs['CALNet']=[src((int(a[:10]),a[70:102].strip()),float(a[30:40]),float(a[40:50])) for a in rows]
for k,v in catalogs.items():
 print(k,len(v),'<=150 arcsec',sorted(row for row in v if row[0]<=150),'exact TIC matches not within',sorted(row for row in v if row[1] in known_ids and row[0]>150),'closest 3',sorted(v)[:3])
def parse_asu(name,table):
 s=Path(name+'.response').read_text()
 rr=[x.strip().split('\t') for x in s.splitlines() if x.strip() and not x.startswith('#')]
 assert table in s and '#Table' in s and 'Page unavailable' not in s,(name,s[:700])
 rows=[dict(zip(rr[0],t)) for t in rr[3:]] if len(rr)>3 else []
 print(name,table,'query',next(x for x in s.splitlines() if x.startswith('#INFO\t-c=')),'rows',len(rows))
 for a in rows[:5]: print({k:a.get(k) for k in ['_r','Source','Name','VarType','Type','VEB','VAGN','Class','ClassName','Score','Period'] if k in a})
 return rows
for k,v in dict(gaia_harvard_table='I/358/veb',vsx_harvard='B/vsx/vsx',veb_150='I/358/veb',VSX_150='B/vsx/vsx',varisum_150='I/358/varisum',class_150='I/358/vclassre',asas_150='II/366/catv2021',VEB_positive='I/358/veb',VSX_positive='B/vsx/vsx').items():
 try:parse_asu(k,v)
 except (AssertionError, FileNotFoundError) as e:print('NOT VERIFIED',k,str(e)[:250])
mid=1560.4011
period=14.111976
for label,ep in [('primary',2990.6201),('secondary',2997.7622),('half-phase approx',2990.6201+period/2)]:
 n=round((mid-ep)/period)
 print(label,'S9 model',[(k,ep+k*period) for k in range(n-2,n+3) if 1543.4<ep+k*period<1569.9], 'n',n,'model',ep+n*period,'resid hours',24*(mid-ep-n*period))
for p in ('mastgaia150.json','masttic150.json','gaia_harvard_table.response','vsx_harvard.response','veb_150.response','VSX_150.response','class_150.response','asas_150.response','varisum_150.response','ttc3.response','ttc4.response','calnet.response','prsa_bulk.response'):
 if Path(p).exists():
  b=Path(p).read_bytes(); print(p,len(b),hashlib.sha256(b).hexdigest())
```

##### physics.py

```python
"""Constructive feasibility, not fitted masses/radii. UTC execution in physics.log."""
import json
import numpy as np
from scipy.optimize import minimize_scalar,least_squares,brentq
from scipy.constants import G
from pathlib import Path
H=Path(__file__).resolve().parent
P=14.111976; T0=2990.6201; S0=2997.7622; C=1560.4011
MA=1.2;MB=.6;RA=1.32;RB=.60;mu=MB/(MA+MB);RE=.0091577;fA=.95
ab=(G*(MA+MB)*1.988409870698051e30*(P*86400/2/np.pi)**2)**(1/3)/6.957e8
def vec(t,a,p,e,w,inc,m0=0.):
 M=np.asarray(t)*2*np.pi/p+m0
 E=np.array(M,copy=True)
 for _ in range(12): E-=(E-e*np.sin(E)-M)/(1-e*np.cos(E))
 x0=a*(np.cos(E)-e);y0=a*np.sqrt(1-e**2)*np.sin(E)
 x=x0*np.cos(w)-y0*np.sin(w); yp=x0*np.sin(w)+y0*np.cos(w)
 return np.array([x,yp*np.cos(inc),yp*np.sin(inc)])
def bx(t,e,w,i,m0=0.):return vec(t,ab,P,e,w,i,m0)
def projected(t,e,w,i):
 x,y,z=bx(t,e,w,i);return np.hypot(x,y)
def time_at(e,w,key):
 f=(np.pi/2 if key==0 else 3*np.pi/2)-w
 E=np.arctan2(np.sqrt(1-e*e)*np.sin(f),e+np.cos(f))%(2*np.pi)
 return (E-e*np.sin(E))*P/(2*np.pi)
def con(e,w,inc,key):
 t=time_at(e,w,key)
 return minimize_scalar(projected,bounds=[t-.4,t+.4],args=(e,w,inc),method='bounded').x
def durs(val):
 e,w,i=val
 tx=[con(e,w,i,k) for k in range(2)]
 wh=[]
 for x in tx:
  z=lambda t: projected(t,e,w,i)-RA-RB
  wh.append(24*(brentq(z,x,x+.8)-brentq(z,x-.8,x)) if z(x)<0 else 0)
 return np.array([wh[0],wh[1],(tx[1]-tx[0])%P]),tx[0]
want=np.array([4.5,5.3,(S0-T0)%P])
fit=least_squares(lambda z:durs(z)[0]-want,[.1,1.44,np.deg2rad(87.5)],bounds=([0.,.0,np.deg2rad(86.)],[.4,np.pi,np.pi/2]),xtol=1e-12,gtol=1e-12,ftol=1e-12)
e,w,ib=fit.x; mx=durs(fit.x)[1]*2*np.pi/P
assert np.linalg.norm(fit.fun)<1e-5,fit
tp=C-T0; coord=lambda t:-mu*bx(t,e,w,ib,mx)
def model_ratio(ratio,rp=4.5):
 pp=ratio*P;ap=ab*ratio**(2/3); rad=RA+rp*RE
 xa,ya,za=coord(tp)
 th= np.arccos(xa/ap); m0=th
 def sky(t,ip,mp=m0):
  x,y,z=vec(t,ap,pp,0,0,ip,mp)-coord(tp+t)
  return np.hypot(x,y),z
 def width(ip):
  f=lambda t: sky(t,ip)[0]-rad
  if f(0)>0:return 0,[0,0]
  l=brentq(f,-2,0);r=brentq(f,0,2)
  return (r-l)*24,[l,r]
 cen=max(0, min(np.pi,(np.arccos(np.clip(ya/(ap*np.sin(m0)),-1,1)))))
 mh=width(cen)[0]
 ans=dict(ratio=ratio,pp=pp,ap=ap,max_hours=mh)
 if mh<11:return ans
 ip=brentq(lambda j:width(j)[0]-11,cen-.06,cen)
 ans.update(ip=np.rad2deg(ip),m0=m0,d=width(ip),b=sky(0,ip)[0]/RA,dppm=fA*(rp*RE/RA)**2*1e6,front=sky(0,ip)[1]>0)
 # Match real midtime, not only equal x; for coverage model demonstration midpoint can drift within approach.
 return ans
acrit=1.60+5.10*e-2.22*e**2+4.12*mu-4.27*e*mu-5.09*mu**2+4.61*e**2*mu**2
res=[model_ratio(r) for r in (4,5,6,8,10)]
print(json.dumps(dict(star=[MA,MB,RA,RB],eccentricity=e,omega_deg=np.rad2deg(w),inc_deg=np.rad2deg(ib),sep=durs(fit.x)[0].tolist(),acrit=acrit,Pcrit=acrit**1.5,models=res),indent=2,default=lambda x:x.item()))
```

##### repeat.py

```python
import json,math,hashlib
from pathlib import Path
import numpy as np
from astropy.io import fits
H=Path(__file__).resolve().parent
P=14.111976;T0=2990.6201;S0=2997.7622; C=1560.4011
step=1/48; widths=(8,11,14)
P9=H.parent/'Pass9-work'
def dump(o,p): (H/p).write_text(json.dumps(o,indent=2,default=lambda x:x.item() if hasattr(x,'item') else list(x)))
def dist(t,c,p=P):return abs((t-c+p/2)%p-p/2)
def mad(a):
 a=np.array(a);return 1.4826022185056*np.nanmedian(abs(a-np.nanmedian(a))) if len(a) else np.nan
def rebin(t,y,g=None,require=True):
 i=np.isfinite(t)&np.isfinite(y); t,y=t[i],y[i]
 if g is not None:t,y=t[g[i]==0],y[g[i]==0]
 j=np.argsort(t);t,y=t[j],y[j]; dt=np.median(np.diff(t)); ids=np.floor(t/step).astype(int)
 a,b,n=np.unique(ids,return_index=True,return_counts=True)
 keep=(n>=max(1,round(step/dt)//2)) if require else (n>0)
 z=np.array([np.median(y[l:l+k]) for l,k in zip(b,n)])
 return (a[keep]+.5)*step,z[keep],dt
def local(t,y,c,h,fully=False):
 w=h/24;l=np.searchsorted(t,c-1.8*w,'left');r=np.searchsorted(t,c+1.8*w,'right')
 x=t[l:r]-c; a=y[l:r]
 i=abs(x)<.5*w
 j=(x<=-.65*w);k=(x>=.65*w);o=j|k
 q=math.ceil(.7*w/step-1e-6); q2=math.ceil(.7*1.15*w/step-1e-6)
 if i.sum()<q or min(j.sum(),k.sum())<q2:return None
 z=x[o];m=a[o]
 z0=z.mean(); m0=m.mean(); g=np.sum((z-z0)*(m-m0))/np.sum((z-z0)**2)
 resid=a-m0-g*(x-z0); delta=-resid[i].mean()
 noise=mad(resid[o])*np.sqrt(1/i.sum()+1/o.sum()+(x[i].mean()-z0)**2/np.sum((z-z0)**2))
 return [float(delta),float(noise),int(i.sum()),int(j.sum()),int(k.sum())]
def lc(z):
 with fits.open(z['path'],memmap=False) as f:
  a=f[1].data;n=f[1].columns.names;he=f[0].header;hl=f[1].header
  tcol=next((k for k in n if k.lower() in ('time','btjd','bjd')),None)
  if not tcol: return None,None,{},n,{}
  t=np.array(a[tcol],float).ravel()
  med=float(np.nanmedian(t))
  if med>2450000:t-=2457000
  elif med>50000:t-=57000
  elif not(1500<med<4500): raise ValueError((tcol,med))
  gs={k:np.array(a[k],int).ravel() for k in n if k.lower() in ('quality','tess_flags','tglc_flags','quality_flag','flags')}
  g=np.zeros(len(t),int)
  for a0 in gs.values():g|=a0
  cols={k:np.array(a[k],float).ravel() for k in n if 'flux' in k.lower() and not any(q in k.lower() for q in ['err','bkg','background','x','aperture_mask'])}
  # 'flux' always contains x; filter using explicit list for real photometry.
  cols={k:np.array(a[k],float).ravel() for k in n if 'flux' in k.lower() and not any(q in k.lower() for q in ['err','bkg','background','mask','uncert']) and a[k].ndim==1}
  return t,g,cols,n,{k:he.get(k,hl.get(k)) for k in ['TICID','TIC_ID','GAIAID','GAIA_ID','SECTOR','RA_OBJ','DEC_OBJ','RA','DEC','BJDREFI','TIMESYS']}
def merge(a):
 out=[]
 for row in sorted(a,key=lambda x:abs(x['z']),reverse=True):
  if all(abs(row['t']-v['t'])>.625 for v in out):out.append(row)
 return sorted(out,key=lambda x:x['t'])
R=json.loads((H/'lc_receipts.json').read_text())
results=[];more={};forceout=[]; clocks=[]; alltimes=[]; cache={}
for v in R:
 if 'error' in v:continue
 p,s=v['p'],v['s']
 t,g,cols,rawcols,hdr=lc(v)
 print('HEAD',p,s,hdr,'COLUMNS',rawcols,flush=True)
 if t is None:continue
 for k,y in cols.items():
  norm=np.nanmedian(y[(g==0)&np.isfinite(y)])
  if not np.isfinite(norm) or norm<=0: continue
  tt,f,dt=rebin(t,(y/norm-1)*1e6,g)
  if len(tt)<10:continue
  if s==9:
   a=local(tt,f,C,11)
   ctrl=[x[0] for c0 in tt if abs(c0-C)>1 and min(dist(c0,T0),dist(c0,S0))>.7 if (x:=local(tt,f,c0,11)) is not None]
   forceout.append((p,k,len(tt),dt*86400,a,len(ctrl),mad(ctrl),int(np.sum(np.array(ctrl)>=(a[0] if a else np.inf)))))
  preferred=(('PDCSAP_FLUX' if p=='TESS-SPOC' else ('KSPSAP_FLUX' if s<56 else 'DET_FLUX'))==k and p==('TESS-SPOC' if s in (9,36,62) else 'QLP'))
  if preferred:
   if s in (9,36,62,89,99,100):
    for clock,zero in [("primary",T0),("secondary",S0),("event_phase",C)]:
     for j in range(math.floor((tt.min()-zero)/P)-1,math.ceil((tt.max()-zero)/P)+1):
      ct=zero+j*P
      if ct<tt.min() or ct>tt.max():continue
      a=local(tt,f,ct,11 if clock=='event_phase' else 5.3 if clock=='secondary' else 4.5)
      near=(abs(tt-ct)<.35); nb=np.count_nonzero(near)
      clocks.append(dict(p=p,k=k,s=s,clock=clock,n=j,center=ct,nb=nb,result=a))
   if s==9:continue
   ig=(dist(tt,T0)>.37)&(dist(tt,S0)>.37);tt,f=tt[ig],f[ig]
   if s in cache:raise ValueError(('duplicate primary',s))
   cache[s]=(tt,f)
   alltimes.append((s,float(tt.min()),float(tt.max()),len(tt)))
   data=[]; summary={}
   for w in widths:
    rr=[(float(c0), a) for c0 in tt if (a:=local(tt,f,c0,w)) is not None]
    ww=mad([x[1][0] for x in rr])
    summary[w]={'slots':len(rr),'scatter_ppm':ww}
    for c0,a in rr:
     zscore=a[0]/max(ww,a[1],1e-6)
     data.append(dict(s=s,t=c0,h=w,ppm=a[0],z=zscore,inner=a[2]))
   out={'s':s,'product':p,'flux':k,'sample':summary,'best_real':sorted(data,key=lambda x:x['z'],reverse=True)[:1],'best_flip':sorted(data,key=lambda x:x['z'])[:1]}
   for sign in [1,-1]:
    q=[x for x in data if sign*x['z']>=5 and 400<=sign*x['ppm']<=4000]
    out['real_unmerged' if sign==1 else 'flip_unmerged']=len(q)
    out['real' if sign==1 else 'flip']=merge(q)
   # Same locked threshold and mask; a grid injection at each of 24 distinct clock-independent times.
   ww=summary[11]['scatter_ppm']; cut=[c0 for c0 in tt if local(tt,f,c0,11) is not None]
   kk=np.linspace(0,len(cut)-1,min(24,len(cut)),dtype=int)
   inject={}
   for d in (500,800,1100):
    yes=0
    for j in kk:
     c0=cut[j]; mod=f-d*(abs(tt-c0)<11/48)
     a0=local(tt,mod,c0,11); yes+=bool(a0 and a0[0]/max(ww,a0[1],1e-6)>=5 and 400<=a0[0]<=4000)
    inject[d]=[yes,len(kk)]
   out['known_time_11h_box_injection']=inject;results.append(out)
# Coverage conditional circular geometric drift envelope for primary/secondary, ratio 4..10 and phase independent.
cov={}
for p_ratio in np.arange(4,10.01,.01):
 pp=P*p_ratio
 q=.5; mu=q/(1+q); shift=pp/(2*np.pi)*np.arcsin(mu*np.sin(2*np.pi*((C-T0)/P%1))/p_ratio**(2/3))
 tc=C+shift
 ap={branch:pp/(2*np.pi)*np.arcsin(frac/p_ratio**(2/3)) for branch,frac in [('A',mu),('B',1-mu)]}
 r=[]
 for s,(tt,y) in cache.items():
  for n in range(math.floor((tt[0]-tc)/pp)-1,math.ceil((tt[-1]-tc)/pp)+1):
   for branch,a in ap.items():
    if tc+n*pp+a<tt[0] or tc+n*pp-a>tt[-1]:continue
    q0=np.linspace(tc+n*pp-a,tc+n*pp+a,81)
    eligible=sum(local(tt,y,v,11) is not None for v in q0)
    r.append((s,n,branch,eligible,len(q0),tc+n*pp,a))
 cov[f'{p_ratio:.2f}']=r
dump(dict(forced=forceout,search=results,clocks=clocks,times=alltimes,geometry=cov),'repeat.json')
print(json.dumps(dict(forced=forceout,search=results,clocks=clocks,times=alltimes),indent=1),flush=True)
```

##### forward.py

```python
"""Conditional osculating circular Kepler geometry, no N-body/precession; anchored S9."""
from pathlib import Path
import json, numpy as np
from scipy.optimize import minimize_scalar, brentq
from scipy.constants import G
H=Path(__file__).resolve().parent
exec(open('physics.py').read().split('res=[model_ratio')[0])
exec(open('repeat.py').read().split('R=json.loads')[0])
R=json.loads((H/'lc_receipts.json').read_text())
Q={}
for z in R:
 s=z['s'];p=z['p']
 if 'error' in z or s==9 or p!=('TESS-SPOC' if s in (36,62) else 'QLP'):continue
 t,g,cols,n,hh=lc(z)
 k='PDCSAP_FLUX' if p=='TESS-SPOC' else 'DET_FLUX'
 u,ff,_=rebin(t,1e6*(cols[k]/np.nanmedian(cols[k])-1),g)
 ig=(dist(u,T0)>.37)&(dist(u,S0)>.37)
 Q[s]=(u[ig],ff[ig])
def run(rr,inc,m0,rp=4.5):
 pp=P*rr;ap=ab*rr**(2/3);p0=C+pp/(2*np.pi)*(np.pi/2-m0)
 def dd(t,j):
  own=(-mu if j=='A' else (1-mu))*bx(t-T0,e,w,ib,mx)
  x,y,z=vec(t-C,ap,pp,0,0,inc,m0)-own
  return np.hypot(x,y) if z>0 else 1e9
 out=[]
 for s,(tt,f) in Q.items():
  for j,rad in [('A',RA),('B',RB)]:
   for n in range(int(np.floor((tt[0]-p0)/pp))-1,int(np.ceil((tt[-1]-p0)/pp))+1):
    ct=p0+n*pp
    if ct+5<tt[0] or ct-5>tt[-1]:continue
    grid=np.linspace(ct-5,ct+5,121)
    gs=[dd(v,j) for v in grid]
    for k in range(1,len(grid)-1):
     if not (gs[k]<gs[k-1] and gs[k]<gs[k+1]):continue
     v=minimize_scalar(dd,args=(j,),bounds=[grid[k-1],grid[k+1]],method='bounded').x
     if v<tt[0]-1. or v>tt[-1]+1.:continue
     f0=lambda z:dd(z,j)-rad-rp*RE
     if f0(v)>=0:
      out.append([s,j,float(v),None,None,False,float(dd(v,j)/rad),None]);continue
     try:
      t1,t4=brentq(f0,v-2,v),brentq(f0,v,v+2)
      width=(t4-t1)*24; c=(t1+t4)/2
     except ValueError:continue
     r=local(tt,f,c,width); r11=local(tt,f,c,11)
     out.append([s,j,float(c),float(width),None if r is None else r[0],r11 is not None,float(dd(v,j)/rad),None if r11 is None else r11[0]])
 return out
result={}
for rr in np.arange(np.ceil(acrit**1.5*100)/100,10.0001,.01):
 trial=model_ratio(rr)
 if 'ip' not in trial:continue
 result[f'{rr:.2f}']=run(rr,np.deg2rad(trial['ip']),trial['m0'])
json.dump({'models':result,'example8':result.get('8.00')},open(H/'forward.json','w'),indent=1)
print('example8',result.get('8.00'))
print('ratios',len(result),'measurable A11',sum(any(j=='A' and test and dur is not None for _,j,_,dur,_,test,_,_ in r) for r in result.values()))
print('sky primary events within .3d of S62',[(n,k) for n,r in result.items() for k in r if k[1]=='A' and k[3] is not None and abs(k[2]-3007.17708)<.3])
```

##### tpf_repeats.py

```python
import numpy as np,json,math
from pathlib import Path
from astropy.io import fits
from scipy.ndimage import binary_dilation
H=Path(__file__).resolve().parent
exec(open('repeat.py').read().split('R=json.loads')[0])
def extract(s,c,w,baseline='linear',clips=None):
 with fits.open(H/'pixel_downloads'/f'{s:04d}-tpf.fits',memmap=False) as h:
  a=h[1].data;b=h[2].data
  assert h[0].header['SECTOR']==s and h[0].header['TICID']==193068592
  t=np.asarray(a['TIME'],float); good=np.asarray(a['QUALITY']==0)&np.isfinite(t)
  f=np.asarray(a['FLUX'],float); bkg=np.asarray(a['FLUX_BKG'],float)
  err=np.asarray(a['FLUX_ERR'],float)
  good&=np.isfinite(f).all(axis=(1,2))
  ap=(b&2)>0
  shell=(b&1)>0
  ring=shell&~binary_dilation(ap,iterations=1)
  ref=w/24
  inn=(abs(t-c)<ref*.5)&good
  flank=(abs(t-c)>=ref*.65)&(abs(t-c)<=ref*1.8)&good
  posx=np.asarray(a['POS_CORR1'],float);posy=np.asarray(a['POS_CORR2'],float)
  x=(t-c)/ref
  mask=flank|inn
  X=np.c_[np.ones(len(t)),x,x*x,posx,posy]
  assert flank.sum()>=8 and inn.sum()>=5
  X=X[:,:{'linear':2,'quad':3,'di':5}[baseline]]
  coef=np.linalg.lstsq(X[flank],f[flank].reshape((flank.sum(),-1)),rcond=None)[0]
  res=f[mask].reshape((mask.sum(),-1))-(X[mask]@coef)
  d=-np.mean(res[inn[mask]],axis=0).reshape(ap.shape)
  sd=np.array([mad(row) for row in res[flank[mask]].T]).reshape(ap.shape)
  d1=-np.mean(bkg[inn],axis=0)+np.mean(bkg[flank],axis=0)
  med=np.median(f[flank],axis=0)
  j=np.unravel_index(np.argmax(med*ap),ap.shape)
  clear=lambda v: np.nanmedian(v[inn])-np.nanmedian(v[flank])
  dat=dict(data=s,center=c,w=w,model=baseline,n=[int(inn.sum()),int(flank.sum())],size=f.shape,ap=int(ap.sum()),peak_ij=j,
  ap_de=round(float(d[ap].sum()),2),dppm=round(float(d[ap].sum()/med[ap].sum()*1e6),2),peak_de=round(float(d[j]),2),
  ring_de=round(float(np.median(d[ring])),3),background_sense=round(float(np.median(d1[ap])),3),
  pos=[clear(posx),clear(posy)],ap_vals=np.round(d[ap],3).tolist())
  return d,sd,ap,dat
for s,c,w,pri in [(9,1560.4011,11,1551.198548),(62,3007.177083333333,14,3004.732076)]:
 for model in ('linear','quad','di'):
  A,N,m,o=extract(s,c,w,model);B,_,_,u=extract(s,pri,4.5,model)
  W=m/(np.maximum(N,1)**2)
  scale=(A*B*W).sum()/np.sum(B*B*W)
  cossim=(A*B*W).sum()/np.sqrt(np.sum(A*A*W)*np.sum(B*B*W))
  o.update(eclipse_template_scaled_ap=scale*B[m].sum(),whitened_cosine=cossim,fitted_primary=u)
  print(json.dumps(o,default=lambda x:x.item()))
```

##### time_area.py

```python
"""Exact continuous-time integration of Pass 9's old weighted image statistic.
Use only the fence-checked 11x11 target cut; this is not the PRF classifier.
"""
import io,zipfile,math,hashlib
from pathlib import Path
import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
H=Path(__file__).resolve().parent
p=H.parent/'Pass9-work/card_pixels/cut_193068592_9.zip'
assert hashlib.sha256(p.read_bytes()).hexdigest()=='5f4a547ff04b0ca5ac789e2a308ae00b05f64aed64901a2fd11bc784a16d3423'
c=1560.4011288180225; d=11/24
P=14.111976; tpri=2990.6201; tsec=2997.7622
ra=156.344732465902;dec=-25.3469006759141
with zipfile.ZipFile(p) as z:
 fn=next(k for k in z.namelist() if k.endswith('.fits'))
 with fits.open(io.BytesIO(z.read(fn)),memmap=False) as h:
  assert h[0].header['SECTOR']==9 and h[0].header['BJDREFI']==2457000 and h[0].header['TIMESYS']=='TDB'
  w=WCS(h[2].header);x0,y0=w.all_world2pix(ra,dec,0)
  b=h[1].data;t=np.asarray(b['TIME'],float);f=np.asarray(b['FLUX'],float);q=np.asarray(b['QUALITY'],int)
keep=np.isfinite(t)&((q&24319)==0)&np.isfinite(f).all(axis=(1,2))
t,f=t[keep],f[keep]
yy,xx=np.indices((11,11));rr=np.hypot(xx-x0,yy-y0); pix=rr<2.85
f-=np.median(f[:,rr>=4.3],axis=1)[:,None,None]
def image(k,w):
 a=abs(t-k)<.44*w; o=(abs(t-k)>.72*w)&(abs(t-k)<max(.6,2.2*w))
 if min(a.sum(),sum(o&(t<k)),sum(o&(t>k)))<4:return None
 x=np.c_[np.ones(len(t)),t-k]
 b=np.linalg.lstsq(x[o],f[o].reshape((-1,121)),rcond=None)[0]
 resid=f-(x@b).reshape((-1,11,11))
 return -np.mean(resid[a],0),np.maximum(1.4826*np.median(abs(resid[o]-np.median(resid[o],0)),0)/np.sqrt(a.sum()),.6)
def dist(tt,tref):return abs((tt-tref+P/2)%P-P/2)
mp=dist(t,tpri)<max(.1875/2,.09)
bs=t[mp];flux=f[:,rr<1.65].sum(axis=1); uniq=[]
for x in sorted(bs[np.argsort(flux[mp])[:20]]):
 if not any(abs(x-u)<.5 for u in uniq):uniq.append(x)
tmp=[i[0] for x in uniq if (i:=image(x,.28)) is not None and i[0][rr<1.65].sum()>0]
tpl=max(tmp,key=lambda im: im[rr<1.65].sum()).copy();tpl[rr>3]=0;tpl/=np.linalg.norm(tpl[pix])
def amp(im,std):
 x=np.c_[1/std[pix],tpl[pix]/std[pix]]
 return np.linalg.lstsq(x,im[pix]/std[pix],rcond=None)[0][-1]
a0=amp(*image(c,d))
lo=t.min()+2;hi=t.max()-2
eligible=lambda k,hole: abs(k-c)>=hole and dist(k,tpri)>=1 and dist(k,tsec)>=1
mc=[amp(*v) for k in np.random.default_rng(193068592).uniform(lo,hi,300) if eligible(k,1) and (v:=image(k,d)) is not None]
print('random',a0,len(mc),np.count_nonzero(np.asarray(mc)>=a0))
for hole in [1,1.25,1.5]:
 bd=[lo,hi,c-hole,c+hole]
 for phi in [tpri,tsec]:
  for n in range(math.floor((lo-phi)/P)-1,math.ceil((hi-phi)/P)+2):bd.extend([phi+n*P-1,phi+n*P+1])
 bd=np.unique(np.clip(np.hstack([bd]+[t+sg*z for z in [.44*d,.72*d,max(.6,2.2*d)] for sg in [-1,1]]),lo,hi))
 span=above=0.;ranges=[]
 for a,b in zip(bd[:-1],bd[1:]):
  k=(a+b)/2
  if not eligible(k,hole) or (x:=image(k,d)) is None:continue
  span+=b-a
  if amp(*x)<a0:continue
  above+=b-a
  if ranges and abs(ranges[-1][1]-a)<1e-9:ranges[-1][1]=b
  else:ranges.append([a,b])
 print(hole,len(bd)-1,span,above,100*above/span,ranges)
```


#### Exact local-control recount

```text
random 6.6632205335927095 152 10
1 5364 10.469683804293481 0.8716530524059181 8.325495484863302 [[1549.658113910449, 1549.9464474632866], [1552.8106026005767, 1553.262270745632], [1563.491303908143, 1563.622955262656]]
1.25 5364 10.159202986271112 0.8716530524059181 8.579935390442024 [[1549.658113910449, 1549.9464474632866], [1552.8106026005767, 1553.262270745632], [1563.491303908143, 1563.622955262656]]
1.5 5364 9.909202986271112 0.8716530524059181 8.796399201969784 [[1549.658113910449, 1549.9464474632866], [1552.8106026005767, 1553.262270745632], [1563.491303908143, 1563.622955262656]]
```

## Basically

The dip was real in the spreadsheet, but it was not a clean shadow on this star. Nineteen of twenty nearby test stars dimmed in the same exposures, and the target's remaining light loss came from pixels that do not dim together like a star. That is enough to close the lead. Keep the case as a test Petrova should reject; put the next search hours into clean new exposures.
