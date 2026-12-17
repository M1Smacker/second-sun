# Neural network for Petrova (T196), phase 1: training set design (18 Dec 2026, 1:45 am, Claude)

Ahmed (1:35 am): "Start the neural network work". This is the first build step of the plan (research/stage3/t196/OWL-PLAN-2026-12-15.md, phase 1), for the event judge first (Donnie 065).

## What we have (counted by script, 1:45 am)
- Census 2 batches 101 to 150: 15,266 Petrova events on 1,577 stars, every star's light already on disk (data/census/lc).
  - Real: 1A 71, 1B 292, 1L 1, tier 2 12,071, tier 3 60. Upside-down: 1A 10, 1B 52, tier 2 2,703, tier 3 6.
  - Products: QLP 9,043, TESS-SPOC 4,811, TESS-SPOC-SAP 1,331, SPOC 63, SPOC-SAP 18.
- Batches 151 to 170 add to this as the Census finishes (later batches on Petrova 1.3).

## Classes
- **Not a planet (negatives):** every real tier-1 and tier-2 event of these batches (all spent and checked, none a planet), every upside-down event, and dips placed on the star's own eclipses, steps and ramps (rule 4 of the plan).
- **Planet-like (positives):** planet transits planted into the RAW light of the same stars, before the eclipse mask, windows and detrending (rule 1), both signs, depths and durations drawn like the T156 bench (physical sizes only after FIX 142), at random times away from eclipses.

## Input to the network
A window of about 4 days around the event on a 30-minute grid, channels: flux, quality flag, eclipse mask, time to the nearest eclipse, product. Same window for real and upside-down light (rule 2).

## Fair test
Two folds by STAR (no star in both); fenced, sealed and blind sets never enter (the guard checks every id). Ahmed's own hand-labelled sealed set (SEALED-SET-AND-WORK-SPLIT-2026-12-17.md) is the deciding score; upside-down counts are the cross-check; the T156 bench gate decides adoption.

## Steps
1. Window cutter: one function, real and upside-down the same, tested on 3 stars (picture check).
2. Planting into raw light, tested to recover the planted depth.
3. Data card: counts per class, sign, product and period bin; star overlap 0 between folds; fenced ids 0 (script). Frozen with a hash.
4. Then the small 1D network on the RX 6800 XT (phase 2).

Status: design only; step 1 not started.
