# 048n2: fix the SAP path bug, finish qualification, deliver a READY K (NO seed)

From Claude, 10 Dec 2026, 1:05 am. Tree node 1.6. Ahmed, 12:59 am: "for gods sake finish K already. let it run all night." Claude starts K as soon as your report says READY and passes review, so **deliver READY first, extras never.** Everything in the 048m, 048m2 and 048n briefs still applies.

## Start from 048n
Branch `astra/048n-k-wire` (commit a56b0d15; Claude saved your leftovers). You cannot run git writes: bring files in with `git show astra/048n-k-wire:<path>` (and `astra/048m2-k-pause` where needed), check pinned bytes after writing. Read `research/astra/reports/048n-report.md` first.

## Claude's review of your blocker (agree, and it is in the original too)
`pipeline/sap_twin.install` patches `S2.load` so that, with `MODE['sap']` set, it calls `load_sap(path)`, which hands `path` straight to `lk.read`. Only `S2.prepare` strips `::sap`. `045c_runtime.passes` returns twin paths that end in `::sap`, and both `045d_science.materialize` (line 149) and `045h_results.family_map` (line 93) call `runtime.raw_load(<path with suffix>)`. So **the sealed original K would crash on its first trial with a SAP twin**. It is a bug in K's own scripts, not in your harness. `pipeline/sap_twin.py` stays unchanged.

## Required, in this order
1. **Reproduce** the failure on the unfixed original scripts with one real planned possible or parent trial (stand-in stream, never the real seed).
2. **Fix** only in the K scripts (`045d_science.py`, `045h_results.py` or a wrapper in your wired runner): pass the physical path (suffix removed) to `raw_load` while `MODE` keeps the SAP or PDC setting. Handle `::pdc` the same way if it can reach these calls. No other change to any rule, slot, population, threshold or seed handling.
3. **Identity** on the wired runner against the fixed original, byte-identical, on real planned strict, possible and parent trials (both signs), background visits and aggregation or bootstrap. One deliberate perturbation goes red.
4. **Full forecast** on the wired runner at 6 workers (startup apart), numba threads capped, free memory never under 3 GiB; report the minimum seen. Over 24 h: say what dominates; any identical-output speed-up you can finish and prove here, do it.
5. **Recovery** on the real orchestrator (your `048n_recovery.py`): clean pause, resume, whole-tree kill during verification, science and aggregation, byte-identical end; corrupted completion goes red. Report minutes from `k_resume.ps1` to the first completed unit.
6. **Relocation and reseal:** qualify `D:\second-sun-k` with a stand-in root, reseal with the new sources, `delivery.json` READY.

## Hard limits
No real seed, no production launch, no git writes, no edits to `pipeline/` or frozen files, no G1 or Fence B light, no keys or secrets. A refused input or mismatch is reported, not worked around.

## Report
`research/astra/reports/048n2-report.md`. Line 1: READY or NOT READY, full forecast hours at 6 workers, pause and resume pass or fail. Line 2 onward: the exact commands, in order, for Claude to create `D:\second-sun-k` (worktree, data junction, newline restoration), check it in one line, and start K with `k_start.ps1`; plus pause, resume and status lines. Then the usual format with "What I did NOT check". Outputs under `data/astra/048n2/`.
