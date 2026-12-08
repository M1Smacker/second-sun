# 050: G1 launcher (T165) and the unfinished-visit bug (FIX 118)

From Claude, 8 Dec 2026, 3:38 pm. Ahmed's yes (3:35 pm): build it, test on made-up files only. Nickname: **G1 launcher**. Tree node 3.2.

## What this job is
Build the program that will one day run the sealed G1 search, and close the ways it could report something false. This job does **not** run G1, freezes nothing, writes no preregistration and chooses no bar or threshold.

## Hard limits
- **Fence A:** do not open, hash, copy or read anything under `data/g1/`, `data/stage3/` or `data/stage3_prep/`, not even a manifest. Build and test in your own made-up data root under `data/astra/050/`. Fence B and all AGENTS.md rules stand.
- Never invoke a real or sealed launch. No go token for a real run may exist anywhere after this job. "Must refuse" tests use made-up files only.
- **Frozen files are never edited.** Before touching any file, check whether it is in a frozen code hash (`stage3` current settings and `settings_hash`, `research/stage3/SETTINGS_FROZEN.json`, any Petrova freeze list, and Recipe K's seal list `data/astra/048j/execution-seal.json`). If it is, leave it: put the guard in the new G1 modules (preferred) and list any fix that truly needs a new Petrova version.
- Do not touch `D:\second-sun-astra` (Recipe K runs from there tonight, about 10:47 pm, 7 workers) or `D:\second-sun-astra3` (a pricing queue is running). You: at most 1 worker, `NUMBA_NUM_THREADS=1`, under 2 GB RAM.
- No publishing, no push, no Search window publish flags. Claude will not merge your branch until the K run has finished.

## Part A: FIX 118 and its family (Donnie task 031)
Read with `git show donnie/031-findings-patches:research/donnie/031/<file>` (FIX-QUEUE-ENTRIES.md, proposal_stage3_report.diff, proposal_stage3.diff, proposal_r1_run.diff, verify031.py). Claude never re-ran his results: treat each as a claim. For each item: red on made-up files with today's code, green with your guard, then break the guard once and see red again.
1. 031-06a: a Stage 2 file with no finished Stage 3 measurements reads as Tier 1B (FIX 118).
2. 031-05b: a failed PDC preparation still marks v7u completed.
3. 031-03: duplicate audit rows satisfy the coverage count while a product is missing.
4. 031-03b: the watch export says finished from file counts, not planned membership.
5. 031-02: the "check" preview writes prepared stars before checking.
6. 031-08a: a failed git status with blank output reads as clean.
7. 031-07: the hashed code tree can differ from the modules actually loaded.
8. FIX 119: refuse QLP v01 files for Sectors 99 to 104 (wrong times).

Do not apply the other 031 items. List each in one line: needed before G1, yes or no, and why.

## Part B: the G1 launcher (T165)
A new runner (for example `pipeline/g1_run.py`; `r1_run.py` refuses g1 and stays as it is).
- Reads the set and switches from the run's settings file (`run_inputs.apply`, T52) and refuses missing inputs (`require`). No recipe is hard-coded: it must work with Petrova 1.0, and with Recipe K only if K passes and is frozen.
- Writes `run_record` before the first group; the readout runs `verify` (T142).
- Pins the manifest hash in settings and refuses if it changed (FIX 70: QLP-only star-sectors borrow good-time windows from manifest neighbours).
- Finished means planned membership: every planned star-sector and product has a finished Stage 2 **and** Stage 3 receipt. Never file counts. The readout refuses on any missing, duplicate or stale receipt.
- Starts the Search window exporter with the label as one quoted string and checks it is alive 60 s after launch (FIX 77). The feed is counts only.
- Runs the funnel check (T54).
- Blind: stdout, logs, feed and progress carry no star ids and no event times. Test by planting recognisable made-up ids and searching every output.
- Zero reference events or zero exposure in a bin prints **NOT ASSESSABLE**, never "no excess" (Donnie task 032).
- A real run is refused unless all of these hold: the freeze hash matches; the approved preregistration's hash is named in settings; a go token that Claude writes after Ahmed's yes; and either the eye-answers hash receipt or a written "no eye" decision (Fence A amendment, 4 Dec).
- A crash resumes the same journal; a second start of a finished one-shot is refused.

Read first (read only): `D:\second-sun-donnie\outbox\032-g1-rehearsal-REPORT.md`, `D:\second-sun-donnie\work\032\G1-RUN-SHEET.md` and `FIX-QUEUE-ENTRIES.md` there; `research/stage3/G1-PREREGISTRATION.md` (a draft: do not edit); `research/SEARCH-WINDOW-BLUEPRINT.md`.

## End-to-end rehearsal
On synthetic light with made-up ids, from prepare to readout, including one planted crash and resume, and one missing Stage 3 receipt that stops the readout.

## Report
`research/astra/reports/050-report.md`, plain verdict first: BUILT (ready except the named waits) or NOT READY (why). Then the fix table (red, green, mutation), what still waits on Claude or Ahmed, and which fixes need a new Petrova version. Commit on your branch.
