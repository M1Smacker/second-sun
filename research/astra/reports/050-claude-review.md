# Claude's review of Codex 050 (G1 launcher), 9 Dec 2026, 12:08 am

**Verdict: honest partial work, its own "NOT READY for G1" is right. Not merged. One real hole to fix first.**

Reviewed: branch `astra/050-g1-launcher` (5c2a2bfe), report `050-report.md` on that branch.

- **CONFIRMED (re-run):** `050_verify.py` passes: 8 legacy cases and 64 launcher checks, made-up files only. `pipeline/g1_run.py` refuses a real launch (exit 2).
- **CONFIRMED (own probes):** the guards refuse a duplicated member, a half-scored Stage 3 packet and a failed PDC preparation.
- **BUG (CONFIRMED, own probes):** the bad-QLP-release guard `g1_guard.product_release` fails open. For QLP Sector 100 it refuses `v01` but ADMITS a blank release, `None`, `unknown`, `v001`, `v01 ` (trailing space) and product `qlp` in lower case. It should admit only releases known to be good (v02 or later) and refuse everything else. Whether any real header reaches those forms: NOT TESTED.
- **NOT IMPLEMENTED (Codex says so):** the real engine adapter, the funnel and Search window connection, the approved reading rules. FIX 118 and FIX 119 stay OPEN.
- **NOT CHECKED by Claude:** the 311-line runner and the feed beyond the CLI refusal and the harness result.

Next build, after Recipe K has run: fix the release guard, then the real engine adapter. Merge only then.
