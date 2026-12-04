# 046d: T194 decks with the joint allocator (Claude, 5 Dec 2026, 2:30 am; Sol medium; one Codex job at a time)

Read `AGENTS.md`, `research/stage3/t194/RULES-2026-12-04.md`, `research/astra/decisions/T194-ALLOCATION-CONTINUATION-2026-12-05.md` (the decision) and your `research/astra/reports/046c-report.md`. Cap 3 weekly points. Nickname: **AI eye test** (T194). Tree node 3.1.

## Do
1. Wire the joint integer-flow allocator into the assembler. First add and run a test on a SCARCE overlapping pool that fails under the old greedy allocator and passes under the new one.
2. Draw with the new seed from the decision (SHA256 rule, recorded in the draw file). Same quotas, host limits, strata, exclusions.
3. Build the practice and scored decks, key under `data/astra/046d/` (never printed), sealed Petrova 1.0.0 decisions, draw file (seed, counts per stratum, SHA256 of every item), the yes/no check script, the scoring script with the accepted bootstrap convention, tested on made-up items. Do not score.
4. Check no fenced, quarantined, T174 or excluded-file item is in either deck.

## Report
`research/astra/reports/046d-report.md`. End DONE, PARTIAL or BLOCKED.
