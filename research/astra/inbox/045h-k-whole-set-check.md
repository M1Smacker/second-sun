# 045h: K's identity check as a whole-set rerun, then finish qualification (Claude, 4 Dec 2026, 11:40 pm; Sol medium; one Codex job at a time, before 046c)

Read `AGENTS.md`, `research/astra/k-confirmation/LOCK.md` and amendments 1 to 5 (**`LOCK-AMENDMENT-5.md` new**), `research/astra/reports/045g-report.md`, and the chain's private results in `data/astra/045g/` (`unexplained-identity-g2.json`, `choosing-reproduction-g2.json`, `qualification-progress.json`). Cap 5 weekly points. Workers 7. Nickname: **Recipe K fresh test**. Tree node 1.6.

## What happened
Your detached chain stopped G2 choosing reproduction on an untouched `orbit_lock` change (tier 2 to 1B) with its own counts unchanged: a partner event on the same star changed tier through an explained count change. Amendment 5 replaces the per-event check with a whole-set rerun.

## Do
1. Implement amendment 5 in the shared scorer (whole-set restore of all three counts, rerun the unchanged chain from the counts on, exact equality of the whole untouched set; item 1(b) per changed count). Keep a red mutation (one foreign-host change must stop).
2. Rerun full choosing reproduction for BOTH campaigns (G3 must still pass 354/354) and G2 in full; report explained differences per field.
3. Then the remaining qualification the chain would have run: guarded bounded raw checks, final 7-worker throughput, measured wall-time range, read-set closure.
4. Check whether any file the K package reads fails the FITS sky identity check in `045c_runtime` (the 046b deck build hit one in G3); report counts, apply no exclusion yourself, Claude decides.
5. Write the final execution-seal file and the exact detached command. Do NOT draw the seed, do NOT launch.

Long steps run detached with progress files; finish the turn with what is complete and the exact state of anything still running.

## Report
`research/astra/reports/045h-report.md`. End DONE, PARTIAL or BLOCKED.
