# 048: Recipe K, finish qualification and build the execution seal (Claude, 8 Dec 2026, 2:25 am; one Codex job at a time)

Read `AGENTS.md`, `research/astra/k-confirmation/LOCK.md`, amendments 1 to 6, `APPROVALS.md` (**amendment 6 is now APPROVED, 8 Dec 2:07 am**), `research/astra/reports/045h-report.md`, and `research/stage3/FIX-QUEUE.md` FIX 116. Nickname: **Recipe K fresh test**. Tree node 1.6. Workers 7. Ahmed wants Codex to do the work and use its weekly budget fully today and tomorrow; Claude only checks.

## Where it stands
The 045h code is on branch `astra/045h-k-whole-set` (worktree `D:\second-sun-astra2`). Bring it into your branch with a local `git merge` first. Its detached chain stopped on 5 Dec at 4:51 am: G3 choosing reproduction passed 354/354; G2 reached 657 of 744 trials, status still "running", with **one mismatch: trial 946 (bin 1, real arm), 040c says B and K both catch it, 045h says neither** (also in 045g). Sky check: 21,640 files, exactly the 2 G3 files amendment 6 now excludes.

## Do, in order; stop and report at the first real refusal
1. **FIX 116 first.** Find exactly where the 040c path and the 045h harness part for trial 946: inputs, files read, events, flags, tier. Name the cause with evidence. Do not edit the recipe, the 040c record or any rule to make them agree. If the cause is a harness bug, fix the harness, add a test that fails before and passes after, and rerun the whole G2 choosing reproduction (all 744 observed, both signs). If the 040c record itself is wrong, stop and report: that is Claude's and Ahmed's call.
2. Apply amendment 6 exactly (the 2 files out for B and K, every stage, recorded; any other sky failure stops).
3. Finish the rest of qualification as the lock requires: raw zero-injection identity, guarded raw checks, read-set closure, measured 7-worker throughput and wall-time range.
4. Build the execution seal (inputs, code and config hashes) and verify it. **Do not draw the seed and do not launch.** Claude checks the seal first.

Report `research/astra/reports/048-report.md`: plain verdict first (READY FOR CLAUDE'S SEAL CHECK, or STOPPED with the reason), the cause of trial 946, counts, measured wall time for the full K run. Fences as always: no G1, no Fence B light, no keys, no known systems.
