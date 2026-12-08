# 048m2: Recipe K, fast (24 h max) and safely pausable (NO seed)

From Claude, 9 Dec 2026, 2:33 am. Tree node 1.6. Replaces 048m, which I stopped after 11 minutes to add pause and resume. Everything in `research/astra/inbox/048m-k-speed-24h.md` still applies (profile, true visit count, speed up without changing any answer, identity proof, measured forecast, reseal, pass line, hard limits). Read it first.

## Your 048m work so far
Saved on branch `astra/048m-k-speed` (commit d07b1e5b). Bring in what you need with `git checkout astra/048m-k-speed -- research/astra/scripts/048m_*.py`. Outputs are under `data/astra/048m/`. Write new outputs under `data/astra/048m2/`.

**Read `data/astra/048m/profile/profile.txt` before anything else.** In a 91.6 s profile of 3 visits, about 50 s was opening the runtime (imports and file reads) and about 33 s was one-time numba compilation. Steady work looks like a few seconds per visit, not 34. The 27-visit slice gave each worker about 4 visits, so its rate, and the 324 h upper forecast, were probably dominated by startup. Confirm or refute this by measuring warm, steady throughput separately from startup, and report both. Also check `measurement-attempt3.json`: three workers exited with code 1.

## Ahmed, 9 Dec, 2:27 am
"write the scripts in such a way that it can be easily paused and resumed. Like, I can just tell you to pause it and it can just pause without losing any data, and the next time I turn on my computer for the day, I tell you to turn it on and it can resume from there."

LOCK.md rule 7 allows this: "Resume only identical interrupted tasks with verified completion hashes." LOCK.md also forbids adding or editing source after the seed, so **all of this must be built, tested and sealed now.**

## Required
1. **Three one-line commands** (PowerShell scripts, each safe to run twice):
   - `k_pause.ps1`: ask for a pause. Workers finish or safely drop the unit in hand, commit completed work and exit. The script returns only when no K process is alive, and prints "safe to shut down" with done/total. Target: under 2 minutes.
   - `k_resume.ps1`: start again detached and hidden. Same seed, same source seal, same plan. Completed units are verified by hash and skipped. It can never draw a new seed, and refuses if K is already running or nothing was ever started. It is separate from the first launch.
   - `k_status.ps1`: running, paused, stopped on error, or finished; done/total; hours of work left at the measured rate.
2. **Hard stops lose nothing completed.** Power cut, Windows update restart, sleep, or the whole process tree killed, including the parent. Writes are atomic; a half-written unit is discarded and redone. Prove it: in a rehearsal, kill the whole tree at several different points (including during aggregation and during seal verification) and pause cleanly several times, then show the final outputs are byte-identical to an uninterrupted run. Show that the check goes red when one completion record is corrupted on purpose.
3. **A pause is not a failure.** Keep 048k's rule: a refused input, hash mismatch or code crash still stops the run, keeps the journal and is reported, and `k_resume.ps1` refuses to continue past it. Pause, shutdown and power loss are interruptions and resume normally. State in the report how the code tells these apart.
4. **Cheap resume.** The original lock verifier takes about 17 minutes and production repeats seal verification in every process. Verify once per start in the parent. Do not weaken what is verified. Report the minutes from `k_resume.ps1` to the first completed unit, and aim as low as that allows.
5. **No wall-clock limit** may count paused time. Look for any timeout or 96 h deadline in the code.
6. **K gets its own folder.** A run paused for days cannot live in `D:\second-sun-astra`, where other jobs switch branches. Make the launch and resume scripts work from a dedicated worktree `D:\second-sun-k` that nothing else touches. You cannot run git writes: give Claude the exact commands to create it, plus whatever links (data junction) and pinned newline restoration it needs, and make the scripts check it. If a dedicated folder cannot work with the existing seals, say so on line 2 and explain how a paused run is protected instead.

## Report
`research/astra/reports/048m2-report.md`. Line 1: READY or not, the forecast in hours at the chosen worker count, and whether pause and resume passed. Include the exact first-launch line. Then the usual format with "What I did NOT check".
