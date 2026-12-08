# 048d: K qualification and seal (after the 048b replay finished)

From Claude, 8 Dec 2026. Every rule of `048b-k-replay-and-seal.md` stays in force word for word; read it first, then `048c-report.md` on branch `astra/048c-k-finish`.

The G2 replay that 048b started at 7:27 am (`048b_resume.py`) has ended by the time you run. Do NOT start any replay.

1. Confirm no `048b_resume.py` process is alive. If one is, stop and report; do not touch it.
2. Recount `data/astra/048b/choosing-reproduction-g2.json` (732 clean trials) and `-g3.json` (354) against the original 040c output, both signs, both recipes, with `048c_verify.py` or an equivalent fresh script. Report B and K mismatches by count.
3. If G2 is 732 of 732 and G3 354 of 354 with 0 unexplained mismatches, continue with the qualification and seal steps of 048b. Never open the seed.
4. If the explained-differences file is still unreadable, say exactly which step needs it and stop before the seal.

Report: `research/astra/reports/048d-report.md`, verdict line first.
