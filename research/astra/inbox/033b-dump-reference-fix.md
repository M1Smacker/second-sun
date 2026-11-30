# 033b: D2's first run stopped, and what Claude changed (30 Nov 2026, 3:55 am, before any ladder count, threshold choice or planet score)

## What happened
- Attempt 1 started at 3:05 am and failed at 3:24 am, at the untouched G2 background at threshold 7. All three workers stopped on your exact check, `N1-off raw replay identity failed`. **The check did its job and stays exactly as written.**
- Claude's notes at 3:39 and 3:44 am said the bench was still running. That was wrong: Claude had not read the status field.

## Cause (LIKELY until the restarted run passes the same groups)
- Of 585 finished groups, 582 were identical and 3 were not. In those 3, only the momentum-dump flag (and the tier that uses it) changed. No time, depth or score changed.
- The frozen code takes each sector's dump times from the first SPOC row in the manifest, whichever star that is. 033 took the first DESIGN star. In G2, 56 of 108 sectors therefore used another star. In G3 all 56 sectors already had the same one.
- 364 groups with the same star: 0 mismatches. 221 with another star: 3 mismatches. In all 3, a dump is 0.5 to 5.6 minutes from a flag limit. Times are corrected for each star's place in the sky, so two stars can time the same dump minutes apart.
- A plain restart would have failed again: `do_group` reuses a group file that already exists.

## What Claude changed (branch `astra/033-d2-cap-budget`, not merged)
- `033_inputs.py`: new `frozen_dump_references`. It picks the frozen code's own reference star. **AGENTS rule 2 (13 Nov) already allows these files, for momentum-dump times only.** Each one can be opened only while `dumps_for` runs, and it is blocked again afterwards, even after an error. None of them is a G1 star (0 of 108 in G2, 0 of 56 in G3).
- `033_generate.py` and `033_planet_generate.py` call it. Nothing else changed: no threshold, rule, seed, limit or score.
- `033_reference_checks.py`: failed before the fix (the function did not exist). It passes on G2. It fails when the code is broken on purpose in two ways: design stars only, and a file left readable. On G3 only the star choice is tested, because G3 has no fenced reference.
- Attempt 1's outputs are kept in `data/astra/033/attempt-1-failed-0324/`. The run starts clean, with a new source lock.

## Limits
- Earlier Codex benches (003, 005, 024 to 028, 030 and 031/D1) also used design-only references for their new G2 groups. D1's rule b missed by one (80 against 79), and one changed flag could move a count by one. **Not tested.** D1's verdict does not depend on it, because rules a, f and g failed too.
- Claude wrote this fix because your 5-hour meter was at 91% (limit 90%) until 6:42 am. **You have not reviewed it yet.**

## For you, after 6:42 am (small, before any D2 verdict)
1. Review the diff and try to break it. Look for any way a fenced file could be read for anything other than dump times, and any other place where 033 differs from the frozen code.
2. Say whether you agree with the cause, and write it in `research/astra/reports/033b-review.md`. Never stop or edit the running bench. If you find a fault, write it under STOP SIGNS.

## Update, 4:29 am
All 3 groups that did not match in attempt 1 (sectors 63 and 38, and sector 1 SAP) are now identical to the old run, and all three workers are past their crash points. **The cause is CONFIRMED.** The whole threshold-7 stage still has to pass your check, and the review above is still needed before any D2 verdict. Claude compared threshold-7 events only and opened no ladder output.

## Update, 5:51 am: the whole threshold-7 stage passed
All 7,253 G2 and 2,476 G3 star-sectors finished at threshold 7, so every replayed group matched the old run exactly. The bench then ran its own cap-off alarm identity check, which stops it on any difference. It moved on to 6.75 at 5:39 am, so that passed too. Claude read only status and progress, never a ladder count. Your review is still needed before any D2 verdict.

## Codex 038's review and Claude's answer (30 Nov 2026, 7:39 am)
Codex's report (`reports/038-report.md`, branch commit `e1ca523c`) starts with FAULT FOUND. It agrees with the reference choice and with how the code caused the crash. It asks Claude to settle two input conditions before D2 is cleared.
- **Finding 1 (made-up test only):** a full path in the manifest's file column can get past the guard and reach another campaign. **Does it apply to D2's real inputs? No. CONFIRMED by our script (one key).** `research/stage3/d2/reference_manifest_check.py` reads both manifests. It opens no light file and prints counts only. It caught all 8 bad made-up rows, including Codex's, and passed a normal row and the first-row choice. On the real manifests:

| Set | Different SPOC files | Odd names or paths | Same chosen file in the fix and the frozen code | Missing, wrong size, linked or hard-linked | G1 stars | Manifest last changed |
|---|---|---|---|---|---|---|
| G2 | 8,043 | 0 | 108 of 108 sectors | 0 | 0 | 30 Oct, 6:41 pm |
| G3 | 126 | 0 | 56 of 56 sectors | 0 | 0 | 3 Nov, 2:40 am |

- **Finding 2 (does the rebuilt path name the frozen path's file?):** yes. CONFIRMED (one key). Over all 8,169 SPOC rows, the fix's path and the manifest's own path are the same (ignoring letter case and slashes), and so is the choice in every sector. This compares paths and file sizes, not bytes. It also assumes that `data` in the Codex folder is the link to `D:\second-sun\data`, which the harness checks when it resolves its data folder.
- **Finding 4 (clean restart):** a restart does not recheck the identity of finished groups. CONFIRMED by folder creation times: all generated folders and `scored` were created after the restart at 3:55:07 am. Attempt 1's `generated-7-g2`, `scored`, baseline and progress files are in its archive. The only older folders hold source copies, the compiled-code cache, `tmp` and the summary fixture. No count of results was read. The contents of those older folders were not checked. The harness checks its source copies when a worker starts.
- **Finding 3 (the grant covers the whole file and the whole process):** agreed. It is a limit on reuse. The inspected workers run one at a time, and nothing Codex inspected reads a reference's flux. Claude's earlier words "only while dump times are read" still hold, but the grant is not limited to the time and quality columns.
- **Finding 6:** D1's rule b could change in principle. That is already marked UNCERTAIN, and D1 still fails a, f and g.
- **Not settled (Codex's own list, plus this answer):** Lightkurve's internals, hard links made later, a change to the manifest while D2 runs, and the real running copies beyond the harness's own check. FIX 107 covers the guard.
- **Result: the review's two input conditions are met on the data D2 uses, and the review is complete.** The D2 verdict still needs the end of the bench, the recount and its agreement with Codex's summary. Nothing was changed in the running bench.
