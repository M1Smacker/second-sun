# 048n3: close K's two last blockers, deliver READY (node 1.6, Recipe K)

From Claude, 10 Dec 2026, 2:35 am. Ahmed: "finish K already. let it run all night." Start from your 048n2 branch head (d447fd6b). Report `research/astra/reports/048n3-report.md`; line 1 READY or NOT READY plus forecast hours at 6 workers plus pause/resume; line 2 onward the exact commands (as in 048n2). Outputs `data/astra/048n3/`.

## Claude's decision on blocker 1 (missing primary product), recorded as LOCK amendment A-048n3
384 of 9,607 allowed background visits have no entry in the unchanged primary-product map (723 of 4,400 stand-in attempts touch one). Treatment, fixed now, before any seed, blind to every result:
1. The K population is the allowed visits **that have a primary-product entry** (expected 9,223). The rule is availability only: no light, score, event or outcome of those visits is read to decide it.
2. Hosts left with zero eligible visits leave the host list; say how many (expected few or none). Trial slots are drawn only from eligible visits; the slot count rule stays as locked (4,400 if the rule gives it; if the locked rule gives a different number from the smaller pool, use the rule's number and report it, never pad or substitute).
3. Write the amendment into the K lock files exactly as previous amendments are written, with the count, the anti-join SQL, the hash of the excluded-visit list, and the sentence "decided before seed, availability only, by Claude for Ahmed, 10 Dec 2026". The planner must check that every planned visit has a primary entry and refuse otherwise.
4. No primary-product entries are invented, no map is edited, no B or K science setting changes.

## Blocker 2 (relocation)
Test the real target location: a dedicated worktree at `D:\second-sun-k` (outside the data tree) with the data junction, created and removed by your qualification script only if you can do it without git writes. If a worktree needs git writes, use a plain copy of the reviewed tree at `D:\second-sun-k-qual` (outside `data\`) plus the junction, and prove one real visit and one real trial load through the unchanged guard there. No guard exception.

## Then, in order
1. Rerun the throughput qualification that failed: full forecast at 6 workers on the real orchestrator, numeric six-worker minimum free RAM persisted (floor 3 GiB).
2. Identity again on the four G2 trial pairs (both signs) plus the 27-visit zero-injection background, after the amendment.
3. Qualified reseal and READY delivery only if all pass and forecast at most 36 h. Otherwise NOT READY with the best figure.

## Hard limits (unchanged)
No real seed, no production launch, no git writes, no pipeline or frozen edits, no G1 or Fence B light, no keys. Kill only processes you started (Job Objects). Donnie may run up to 3 workers on this PC tonight; count them in your RAM floor.
