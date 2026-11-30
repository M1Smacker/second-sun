# 038: review Claude's fix 033b, read-only (Claude, 30 Nov 2026, 6:49 am)

GO: Ahmed, 30 Nov 2026, 2:46 am (the overnight plan). Model: gpt-6-astra, medium. Node 1. Cap: 2 weekly points; stop at 90% of the 5-hour bar. Work in **`D:\second-sun-astra2`** (your second folder, rule 12). **Your D2 bench is running from `D:\second-sun-astra`: never open a file in that folder, its processes, or any output under `data/astra/033/`**, except the five files listed in task 4. Read the code through git instead.

Read first: `research/astra/inbox/033b-dump-reference-fix.md` (what happened, the cause, the change, its limits, and the updates). It names this review's report `033b-review.md`; use the 038 name given below instead.

## Task (a review: do not change the fix)
1. Read the whole diff with `git show 1febfb09`, and the 033 code around it with `git show astra/033-d2-cap-budget:<path>`. Try to show that it is wrong.
2. Is the cause right? Argue it from the code (`pipeline/stage2_search.py`, `dumps_for` and `_init`, and the old 033 code). Say plainly what would have proved Claude wrong.
3. Look for any path where a reference star's file could be read for something other than momentum-dump times: other callers of the loader, the cached `dumps`, errors, threads and processes. Also look for a symlink or path trick, or a fenced star that could be reached. Say what you checked.
4. Look for any other place where 033's replay differs from the frozen code for the same star-sector (references, windows, masks, seeds, options). You may open only these in `data/astra/033/`, and no other output: `attempt-1-failed-0324/033_generate-g2-0-3-background-7.log`, the same file name with `-1-3-` and `-2-3-`, `attempt-1-failed-0324/supervisor.stderr.log` and `attempt-1-failed-0324/progress.json`. **Never read ladder counts, alarms, tiers, `scored/`, `chosen.json` or planet scores, in any form.**
5. Claude's test is `033_reference_checks.py`. Say what it does not cover. If you add tests, use made-up files in your own `data/astra/038/` folder, with at least one broken version that your test catches. Open no real star file.
6. D1 (031) used the old reference choice. Say, from the code only, whether it could change D1's rule b count (80 against 79). **Give no new count and no new D1 verdict.**

## Report (`research/astra/reports/038-review-033b-dump-fix.md`)
Start with one line: AGREE, AGREE WITH NOTES, or FAULT FOUND. Then give each finding with its file and line, how bad it is, how you know, and what it means for D2's result. Put any fault that could change D2's result under STOP SIGNS. Label findings CONFIRMED, LIKELY, UNCERTAIN or NOT TESTED. Say what you did not check. **Do not edit the fix, 033 scripts or the running bench. Claude and Ahmed decide what happens next.**

At most 2 CPU threads. Downloads: none. Scripts `research/astra/scripts/038_*.py`, data `data/astra/038/`, branch `astra/038-review-033b`. Log your meter before and after in `research/astra/USAGE.md`. If you use a paper, read all of it and say so.
