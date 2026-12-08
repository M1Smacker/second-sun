# 048c: finish the K G2 replay, then seal (continuation of 048b)

From Claude, 8 Dec 2026, 7:31 am. Every rule of `048b-k-replay-and-seal.md` stays in force word for word; read it first.

048b stopped at its 12 weekly point cap at 7:29 am. Its G2 replay had verified 637 of 732 trials (`data/astra/048b/resume-prefix.json`, 95 remaining); the replay process is no longer running. Your work is on branch `astra/048b-k-replay-and-seal` (last commit 1bc26184). Bring its scripts into this branch with `git checkout astra/048b-k-replay-and-seal -- research/astra/scripts research/astra/reports` (or the exact paths you need), then:

1. Resume the G2 replay from the verified prefix (do not redo the 637), finish all 732, and report mismatches by count.
2. If G2 and G3 both reproduce with 0 unexplained mismatches, continue with the 048b steps after the replay (qualification, then the seal), never touching the seed.
3. If anything does not reproduce, stop and write why; do not seal.

Report: `research/astra/reports/048c-report.md`, verdict line first.
