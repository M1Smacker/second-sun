# Fresh sealed bench for later Petrova challengers: preregistration DRAFT (Claude, 21 Dec 2026, 5:31 am; night-mode default, Ahmed asked 5:07 am what it would need)
Status: DRAFT, not committed as binding. Becomes binding only when Ahmed says yes; then no line changes after any trial is generated.

## Why
The current planted-planet bench (T156, 1,986 trials) is now the comparison set for Donnie's frozen +10 package (Codex 068e). Scoring later challengers on the same trials, even counts only, slowly tunes to them. Donnie's newer branch (49 -> 69 on 200 design cases, but +2 with 1 new normal alert on a 69-case transfer) shows how much a design set can flatter. A later challenger (Ahmed's +50 research target) needs a new, never-seen set.

## Design (to fill from the T156 engine before generation; nothing chosen after seeing results)
1. **Stars and sectors:** drawn only from stars that are in NONE of: T156 trials, Donnie's design and reserve rosters (his 688 qualified design stars, 274 reserve), G1, Fence B, data/rs2, data/g1run, t109, t194, t174, astra/046* and 047*, the 12 known circumbinary systems, and the positive controls. Source pool: Census 1 and 2 stars already searched (light on disk, no open leads). Exact exclusion lists hashed into the lock.
2. **Plants:** depth, duration and timing distributions copied from the T156 generator (same code, same parameters), new random seed generated and held by the keeper only (never shown to Donnie or written in the repo).
3. **Size:** about 2,000 trials, so a +50 net gain is well outside chance (the T156 top tier is about 517 of 1,986; binomial scatter on paired gains is small, but the exact power calculation goes in the lock before generation).
4. **Alarm control:** run the bench's non-strict background path on every trial star-sector WITHOUT a plant, both signs, so gross new normal-light and inverted alarms are measured directly (the strict T156 path writes no background).
5. **Rules fixed in the lock:** match rule = the unchanged 033_planet_score rule (primary, same host and sign, SNR >= 7, centre within half the planted duration); top tier = the scorer's own field (column B); eligibility and denominator as T156; gate = net top-tier gain >= +50 AND gross added normal alarms <= 3 (inverted reported separately, no credit for removals).
6. **One shot:** challenger frozen by sha256 before generation; stock = the frozen Petrova version of the day; both arms run once by the keeper; counts only to Donnie. A failed challenger is never rerun on this set; the next one needs another fresh set.
7. **Firewall:** no number from this bench, or from the current 068 keeper run beyond its one pass/fail line, may feed challenger design.

## Open before it can be binding
- Ahmed's yes. Exact star pool size after exclusions (count by script). Disk and CPU budget (generation took several hours for 1,986 trials). Who runs it (keeper: Claude, with Codex as builder, never Donnie).
