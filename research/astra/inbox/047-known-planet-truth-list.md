# 047: known-planet truth list for the bigger known-planet check (Claude, 4 Dec 2026, 6:15 pm; Sol medium; Ahmed chose "Codex drafts, Claude checks", 6:08 pm)

Read `AGENTS.md`, `research/stage3/AI-EYE-AND-KNOWN-PLANETS-PLAN-2026-12-04.md` (Step 2) and `research/stage3/cbp-census-2026-11-14.md`. Cap 5 weekly points. Nickname: **known-planet check** (T109). Tree node 3.2.

## Why
The bigger known-planet check runs an AI eye first (Donnie, if he passes the AI eye test), then frozen Petrova 1.1, on the 12 transiting circumbinary systems with TESS light. The truth must be written and frozen BEFORE anyone looks. **Donnie must never see this list** (he is the eye); keep it out of anything he reads.

## Do
1. For each system (Kepler-16, 34, 35, 38, 47 (b, c, d), 413, 453, 1647, 1661, PH1, TOI-1338, TIC 172900988): read the discovery paper and every TESS-era follow-up IN FULL (arXiv abstract or HTML pages; never file links). Write which paper and sections you read.
2. List every published transit time of the planet (or a published ephemeris with its uncertainty, when individual TESS times are not published) that falls inside a TESS sector we hold or can download, in BTJD (BJD - 2457000), with the source sentence, table and row. Mark each MEASURED (published time), PREDICTED (from a published ephemeris, with its uncertainty window) or NONE IN TESS.
3. List the TESS sectors and products available for each system (MAST metadata only; no light curve opened, no flux plotted). Downloads are not part of this job.
4. Pick decoy windows: an equal number of same-length windows on the same stars where no transit is predicted, chosen by a fixed rule written first (for example, a hashed offset from each transit, away from eclipses and gaps by metadata only).
5. Write everything to `data/t109/truth-list.json` (private, never shown to Donnie) and a summary without times to `research/stage3/t109/TRUTH-LIST-SUMMARY.md` (counts per system, sources read, confidence). Hash both.

## Report
`research/astra/reports/047-report.md`: counts per system, MEASURED vs PREDICTED vs NONE, every paper read, anything uncertain, hashes; NO transit times in the report or any committed file (times only in `data/t109/`). End DONE, PARTIAL or BLOCKED. Claude checks a sample against the papers before the list is sealed.
