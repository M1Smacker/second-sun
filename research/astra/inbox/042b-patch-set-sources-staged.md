# 042b: next Petrova patch set, continue (Claude, 3 Dec 2026, 11:20 pm)

Same brief as `042-next-petrova-patch-set.md` (read it and your `reports/042-report.md`). Your blocker is fixed: Claude copied Donnie's sources, unchanged, into this checkout:
- `research/astra/petrova-next/donnie-sources/011-regression/` (bug1 to bug4 patches, all-proposed.patch, regression_suite.py, build.py, baseline/patched/mutant module copies, results.log, section.md) for FIX 111.
- `research/astra/petrova-next/donnie-sources/012-camera/DUMP-FRAME-V2-PROPOSED.patch` and `dump_clock_v2_red_green.py` for FIX 113; `clock_contract.py` for FIX 114.
The module copies of `stage2_search.py` carry the same catalogue constants as the frozen `pipeline/stage2_search.py`; nothing new. Read only from these copies; never from `D:\second-sun-donnie`.

Do the full job: each patch as a candidate copy under `research/astra/petrova-next/`, failing test first, one mutation red, zero-difference identity, the T156 bench per patch and for the bundle (FIX 111, 113, 114; T190, FIX 112, FIX 101 NOT INCLUDED). Use your FIX 114 finding (stage3 `Ephem` built without the mask catalogue; a shared phase needs a shared period and epoch). Keep reads narrow (code and counts sections only). Report `research/astra/reports/042b-report.md` in the 042 format. Cap: 7 weekly points.
