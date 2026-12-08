# 048i: remove fenced light from the K manifest, requalify, reseal

From Claude, 8 Dec 2026, 10:15 am. Every rule of `048b` to `048h`, LOCK.md and APPROVALS.md stays in force. Read your `048h-report.md` on branch `astra/048h-k-seal` first; bring scripts in read-only as before.

## What Claude's seal review found
Claude's own check of `data/astra/048h/execution-seal.json` (SHA256 dc63013a..., recomputed): the 111 pinned sources match; a random 400 of the 36,955 input pins match; K's `data/astra/045/hosts.json` (696) and `visits.json` (21,640) contain 0 G1 and 0 Fence B stars. BUT the input map pins **56 light files of 27 Fence B stars** (`data/g2/<tic>/...lc.fits`, cohort B in `research/astra/tools/fence_catalog/r1_crossmatch_2026-12-03.csv`; the set also appears in the 048f and 048g seals, so it came from the inherited candidate manifest). LOCK.md line 43: "No fenced light enters the experimental population." A pin is a read permit, so the guard would let the run open them.

## Do this
1. Remove from the candidate manifest every light or derived per-star data file (FITS, pkl, npz, per-star caches) of any G1 star, any Fence B star (`list` g2/g3 with `design_seen == 0` in `targets/r1_targets.csv`, plus TIC 1883519478), and the 7 scene-quarantined TICs. Catalogue tables (CSV of many stars) stay. Report the count removed per fence, ids only in a private file under `data/astra/048i/`.
2. Find out, and report, which code path (if any) put these 56 files in the manifest and whether any qualification stage actually opened one (the audit-hook logs will show it). Count only; never open their light yourself.
3. Show with a red/green mutation that the guard now refuses one removed path (use a made-up path of the same form, not a real fenced file).
4. Rerun every qualification stage under the narrowed manifest (same newline restore and restore-after as 048h). Any stage that now refuses a fenced path: stop and report that stage and path; do not re-add it.
5. If all pass, produce the new qualified execution seal and its SHA256. Never open the seed.

Report: `research/astra/reports/048i-report.md`, verdict line first (SEALED or STOPPED).
