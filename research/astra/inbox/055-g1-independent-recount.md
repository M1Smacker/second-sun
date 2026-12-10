# 055: independent recount and lead sheet for the G1 hunt (node 3.2)

From Claude, 10 Dec 2026, 3:10 am. Ahmed: G1 hunt now; "use codex to the max". Rules: `research/stage3/G1-AMENDMENT-2026-12-10.md` (section 3, item 3: Codex recounts independently). Report `research/astra/reports/055-report.md`, outputs `data/astra/055/`.

## Build
`research/astra/scripts/055_recount.py RUN_FOLDER OUT_DIR`: reads ONLY the group JSON files (`groups/`, `groups_sap/`) and `v7.json` of a finished r1 run folder, **without importing any project module** (no `stage3_report`, `stage3_core`, `benchmark_g2`; plain json, numpy, pandas). It writes:
1. Totals: star-sectors, stars, events per arm (real, upside-down), per tier, per SNR bar (7, 8, 10, 12), recovered light versus light both masks keep.
2. The same split by binary-period bin (`targets/r1_targets.csv` column `pbin`) and by Tmag bin.
3. S2: upside-down tier-1 events per 1,000 star-sectors with a star-level bootstrap 95% interval (10,000 resamples, fixed seed).
4. `leads_private.csv` (under `data/astra/055/` only, never in git or the report): every real-arm tier-1 event (1A, 1L, 1B), primary product, SNR 7 or more, with tic, sector, centre, duration, depth, SNR, recovered flag, and the count of upside-down tier-1 events with equal or higher SNR in the same period bin.

## Prove it
- Run it on the finished Re-search 1 runs `data/stage3_g2/r1_g2_unseen_bcd29c7aabb0` and `data/stage3_g3/r1_g3_unseen_bcd29c7aabb0` and match every count to `research/stage3/R1-RESULT-g2.txt` and `R1-RESULT-g3.txt` (they are finished, scored and allowed). Any mismatch: find which is wrong and say so.
- One mutation: drop one group file in a temp copy and show the totals change.

## Then, only when `data/stage3/r1_g1_unseen_bcd29c7aabb0/` contains `v7.json` (written at the end of the run; until then do not read that folder)
Run it on G1. Report counts only in the report; the lead sheet stays in `data/astra/055/`. If the run is not finished when the rest is done, stop and say so; Claude will run the script.

## Limits
No search, no pipeline or frozen edits, no git writes, no light curve opened, no Fence B, no K seed or keys. Light CPU (1 process). Free RAM floor 3 GiB.
