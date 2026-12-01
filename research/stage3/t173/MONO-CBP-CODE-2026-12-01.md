# T173 step 1: is mono-cbp safe and fair to run? (Claude, 1 Dec 2026, 3:39 pm)

**Status: the code was read as text. Nothing is installed, and nothing has been run. No light has been opened for T173.** Version 0.1.9, commit `8d373b48` (31 Aug 2026), saved by `fetch_source.py` in `data/mono-cbp-src-2026-12-01` (336,969 bytes). This is the tool from Davies et al. 2026 (arXiv 2604.09435), the closest published search (RS-050).

**Read in full:** `finder.py`, `monofind.py`, `detrending.py`, `common.py`, `eclipses.py`, `defaults.py` and `pyproject.toml`. In `transit_models.py`, I read only part of the model loader. At 3:50 pm, I also read `io.py`, the binning code and the first 320 lines of `data.py`, and `masker.py` apart from the end of its plotting part. The other code (model comparison, injection, the rest of `data.py`, plots, command line) and the docs were **only searched** for risky calls. The shell scripts, notebooks and data files were not downloaded. The packages it needs have not been checked.

## Licence and safety
- **GPL-3.0.** We may run it. If we shared a program that includes its code, the GPL would apply to that program. **So we run it on its own, and none of its code goes into Petrova.**
- The search found no system commands, `eval` or `exec` in its Python code. It downloads light only through lightkurve, in `utils/data.py`; we will not call that. **One risk:** `load_transit_models` opens an `.npz` with `allow_pickle=True`, which can run hidden code. Never load the model file from the repository. If we need models, make them ourselves.
- It needs scipy below 1.13, and Petrova uses 1.13.1 (28 Oct note), so it needs **its own environment on D:**. Record the exact versions. Its newest listed Python is 3.11, but our PC has 3.12, so test that or use 3.11. It writes to a folder we choose, which must be a new folder under `data\`.

## How it differs from Petrova (CONFIRMED by reading the code)
| | Petrova | mono-cbp, default settings |
|---|---|---|
| Slow changes | one 2-day biweight window | a cosine fit that gets shorter in steps, from 12 days down to 1, while a 2 to 27 day wave is still significant (used only if there is one); then **21 biweight windows, 1 to 3 days** |
| What is a dip? | 4 to 20 h boxes, and a signal of 7 or more | 3 points in a row under 1 - 3 x the **local** MAD (a raw MAD, over about 200 points) |
| Noise | one value per box length for the whole sector | scatter within half a day of the middle of the event, or within one dip length on each side if that span is 1 day or more; plus the flux errors |
| Time step | 10 minutes, or the light's own step if it is slower | a 30-minute setting; faster light is binned by its own function, lightkurve bins of 30 minutes |
| Later cuts | tier checks | suggested settings (SNR 5 or more, under 1 day, found in more than 18 of its groups' peaks, and not a moment when many stars have events). **The search itself saves every event; `filter_events` applies the cuts only when asked.** |

**Why this matters after RS-056 to RS-059:** it handles changing star wiggles differently from Petrova. That makes it a good diagnosis, **not evidence that it will do better.** A 1-day window can remove part of a long planet dip, and RS-050 found that its short windows lose long dips.

## What a fair comparison needs, written before any score
1. The **same planted planets, light, safe windows and eclipse cuts** for both. Its published setup uses 30-minute TESS-SPOC SAP flux, so a test on our mix is **not** its published test. Say this plainly. The main run uses its defaults, and nothing is tuned.
2. **The same alarm budget.** Compare found planets at equal real and equal upside-down alarms, over the same light, and show both arms. The limits are 174 real and 79 upside-down.
3. **Two scores, kept apart:** dips found before checks (the fair match), and dips after each tool's own checks. Petrova's tier 1 is not the same as mono-cbp's later cuts.
4. Plant before **each tool's own** smoothing. Run untouched, planted, upside-down and planted upside-down light through the same steps. The same rule must link a dip to a planet for both tools, and a planet-size dip that was already there must not count as found.
5. Its many-star check needs many stars together. Either run every design star of a sector together with fixed rules, or leave this check out and say so. Never use G1 or the hold-out.
6. Report QLP from Sector 94 on separately (FIX 110), along with each product and brightness group.
7. Before real light, check on made-up light that the unmodified code runs, finds a clear dip, finds nothing (or a small known number) in pure noise, and gives mirrored results for dips and bumps. If it cannot run fairly, the result is **NOT TESTED**.
8. Fix the sample size, the gain that would count as useful, the uncertainty method and the stopping rule. Only then commit the script. **A win is a diagnosis, not a P gain,** so it cannot pass the +10 mark.

9. **Eclipse cuts (read at 3:50 pm):** for light faster than 30 minutes, `process_file` drops the mask that came with the file and makes a new one from its catalogue (or none, if the star is not in it). So cut eclipses **before** it bins the light, with the same cut times Petrova uses, and check that no eclipse point is left. Use no catalogue mask in the main run. Its usual catalogue mask can be a labelled side run.
10. Its own file writer (`lc_to_txt`) corrects for other stars' light using CROWDSAP and FLFRCSAP, which QLP files do not have. So give it the same normalised light Petrova gets. Its binning also turns an exact 0 into a missing value, which does not affect light normalised to 1. Missing bins must be checked on made-up light.

## Next
Make the separate environment, log its size, then run the made-up checks offline. Then commit the rules, and only after that use real light.
