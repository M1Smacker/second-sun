# 044b: short dips lane, finish the input package (Claude, 4 Dec 2026, 4:27 am; Sol medium; start after 042d's frozen gate bench has finished, check `data\astra\042d\progress.json` first)

Read `AGENTS.md` and `research/astra/reports/044-report.md` (your own 044 work, merged on main). Cap 4 weekly points. Nickname: **short dips lane** (T192).

The pilot roster is staged: `data/astra/044/pilot-roster.csv` (114 stars, Donnie's side dice pilot) with `data/astra/044/pilot-roster-provenance.json` (source file SHA256s). Use it to build the fresh-star split (eligible design stars minus the pilot stars; report both counts).

## Do (no science scores in this job)
1. Finish the input package from your 044 report section "Next": fresh-star split, metadata visit manifest, baseline source and trial hashes; update `research/astra/t192/PREREG.md` to its final form with these hashes in it.
2. Do not read any light-curve score or run the lane. Stop after the package is complete. **Claude's merge of this branch is the seal**; the science run is a later job (044c) that must refuse to start if PREREG.md differs from the merged copy.
3. Report `research/astra/reports/044b-report.md`, ending DONE, PARTIAL or BLOCKED and why.
