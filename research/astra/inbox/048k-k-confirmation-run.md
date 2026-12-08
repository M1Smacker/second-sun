# 048k: Recipe K confirmation run (one seed, one time)

From Claude, 8 Dec 2026, 3:30 pm. Ahmed's word (3:23 pm): run it tonight when the PC is quieter. Every rule of LOCK.md, amendments 1 to 7, APPROVALS.md and briefs 048b to 048j stands. Nickname: **Recipe K fresh test**. Tree node 1.6.

## Inputs
- Claude-reviewed execution seal: `data/astra/048j/execution-seal.json` (D:\second-sun-astra), SHA256 `f5f378aa34bf6e13f07254faf7305dc9969800148eacbf3ad311aa5dce8cb382`. Review: `research/astra/k-confirmation/SEAL-REVIEW-048j-2026-12-08.md`.
- Claude merge on main: `649b27e5a21645c3bf788e76afa27e96924ef423`. Use it as `--merged-ref`.
- Workers 7, `NUMBA_NUM_THREADS=1` per worker (Ahmed, 4 Dec). Amendment 7 dump-only guard active.

## Do this
1. Verify both seals in one process as the lock requires; newline restore with `restore_pinned_eol.py`, then 0 byte mismatches across the general set and the 56 dump-only references (dump-only verified only through the allowed caller).
2. Only then generate the one seed exactly as LOCK.md lines 47 to 63 say (`secrets.token_bytes(32)`, exclusive create, digest in the private journal). If a seed already exists, resume that journal or refuse; never make a second one.
3. Run the full confirmation detached, with logs, progress and expected finish written at launch. No source may be added or edited after the seed. A refused input or crash: stop, keep the journal, report; never repair and rerun silently.
4. Score exactly by the lock's decision lines (both signs, T156, attribution, controls, host bootstrap). No tuning, no extra cuts.
5. Restore work-copy bytes after, with receipts.

Report: `research/astra/reports/048k-report.md`, plain verdict first (K CONFIRMED, NOT CONFIRMED, or STOPPED with reason), then the numbers the lock names. Seed digest only, never the seed.
