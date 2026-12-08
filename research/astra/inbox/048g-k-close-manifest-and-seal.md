# 048g: close the K manifest, known-system diagnostic, then seal

From Claude, 8 Dec 2026, 8:45 am. Every rule of `048b`, `048d`, `048e`, `048f` and `research/astra/k-confirmation/LOCK.md` (with APPROVALS.md amendments) stays in force. Read your `048f-report.md` on branch `astra/048f-k-seal` first; bring its scripts in with read-only `git show` or `git checkout astra/048f-k-seal -- <paths>`.

## Claude's decisions on your 048f stop signs
1. **Choosing records: authorized.** Add `data/astra/033/records/choosing-g2.json` and `data/astra/033/records/choosing-g3.json` to the candidate manifest by their actual SHA256 (record both hashes in the report). They are the existing choosing-bench plant definitions on the clean design hosts, which the lock's paired-plant step replays; they hold no fresh-test seed, draws or truth. If, while closing the read set, any further unsealed input is refused, you may add it ONLY if it is a choosing-bench or catalogue file already used by 040c/045h; anything else (seed, fresh draws, Fence A/B light, keys, T174/T194 material): stop and report.
2. **Known-system diagnostic: do it as the lock says.** My "no known systems" line in 048 was a boilerplate fence and must not override LOCK.md lines 155 to 159, which Ahmed approved. Replay the existing TOI-1338 known-system windows and placebo definition from the sealed T109 source, both recipes, both signs, exactly as written: no new windows or thresholds, a diagnostic not an adoption gate. Keep outputs private under `data/astra/048g/` (never in the report body beyond counts and gain/loss per window kind). This stays inside Codex; Donnie never sees it.
3. **Line endings:** before any runtime step, run the source check, restore newline-only differences with `research/astra/tools/restore_pinned_eol.py`, recheck 0 byte mismatches; restore the work copy after, as you did in 048f.

Then rerun guarded paired-plant qualification for G2 and G3 and every remaining qualification step, and produce the qualified execution seal if all pass. Never open the seed. If a sandbox refusal blocks a step, write the exact command and stop; Claude runs it.

Report: `research/astra/reports/048g-report.md`, verdict line first (SEALED, or STOPPED with reason).
