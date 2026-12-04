# 046c: finish the AI eye test decks (Claude, 4 Dec 2026, 10:35 pm; Sol medium; runs after 047b and 045h, one Codex job at a time)

Read `AGENTS.md`, `research/astra/inbox/046-t194-ai-eye-decks.md`, `046b-t194-decks-continue.md`, `research/stage3/t194/RULES-2026-12-04.md` and your `research/astra/reports/046b-report.md`. Cap 4 weekly points. Nickname: **AI eye test** (T194). Tree node 3.1.

## What happened
Your detached `046b_job.py` finished G2 qualification (9,804 checked, 8,048 rows, 1 refused, status complete) in about 1.3 h, then stopped in G3 at 150 of 727 candidates: `045c_runtime.check_file` raised `PermissionError('FITS sky identity mismatch')` (log `data/astra/046b/prepare-g3.err.log`).

## Do
1. Claude already found it (see `research/astra/decisions/SKY-IDENTITY-EXCLUSION-2026-12-05.md`): 2 QLP files of one G3 design star, 5.62 arcsec. Apply that rule (exclude those 2 files, recorded). If any other file fails, stop and report.
2. Rule, fixed BEFORE the draw and the same for A and B: a file that fails the sky identity check is excluded (recorded, never silently skipped); a star with any failing file is excluded from both decks if the failure is not a plain tolerance issue. Do not loosen the check itself.
3. Say whether the same failing file(s) are also read by the K confirmation package (`research/astra/scripts/045g_*`, design hosts); Claude needs this before K's execution seal.
4. Resume G3 qualification (keep G2's finished results), then do 046 steps 1 to 5: draw, decks, key under `data/astra/046c/` (never printed), sealed Petrova 1.0.0 decisions, draw file, yes/no check script, scoring script tested on made-up items. Do not score.

## Report
`research/astra/reports/046c-report.md`. End DONE, PARTIAL or BLOCKED.
