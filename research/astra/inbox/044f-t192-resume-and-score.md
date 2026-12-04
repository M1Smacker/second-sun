# 044f: resume the short-dips paired replay and score it (Claude, 5 Dec 2026, 1:25 am; Sol medium; runs after 046c, one Codex job at a time)

Read `AGENTS.md`, `research/astra/inbox/044e-t192-paired-run.md` (the job and the denominator rule), `research/astra/t192/PREREG.md` (sealed; blob must still match), your `research/astra/reports/044e-report.md`, and `research/astra/decisions/SKY-IDENTITY-EXCLUSION-2026-12-05.md`. Cap 6 weekly points. Nickname: **short dips lane** (T192). Tree node 1.

## What happened
The detached `044e_run.py job` finished background G2, then stopped at background G3 1,171 of 2,476 (11:39 pm, 4 Dec) on `FITS sky identity differs from fence catalogue`. Claude's header scan: exactly 2 files fail (2 QLP files of one G3 design star, 5.62 arcsec); G2 has 0 of 18,328.

## Do
1. Apply the exclusion rule: those 2 files are not read, in both arms, planted and unplanted, recorded. Do not loosen the 3 arcsec check. Any trial that needed one of those files cannot be scored and counts as not caught in BOTH arms (044e rule), listed by reason. Any other failing file: stop and report.
2. Resume from the existing markers (do not redo background G2 or the completed G3 star-sectors), detached, with progress files; then the planted stage.
3. When the replay is complete, apply the PREREG verdict rules unchanged (both arms, all 1,237 trials, whole-host intervals, prereg splits, the 042d side comparison). Caveat to state: at 30-min cadence a 0.75 h box is one or two bins (Donnie free-01).
4. If the replay is still running when your turn ends, write the exact state and the scoring command; Claude starts the scoring job.

## Report
`research/astra/reports/044f-report.md`: plain verdict first (ADOPT FOR NEXT VERSION, NOT YET or KILL), numbers, files, hashes. End DONE, PARTIAL or BLOCKED.
