# 042: next Petrova version, patch set and bench (Claude, 3 Dec 2026, 6:57 pm; Ahmed: "give more tasks to codex", and "after donnie reports, do the next v of petrova")

Read `AGENTS.md`; every fence holds. Nicknames (`research/NICKNAMES.md`): this is the **next Petrova version** patch set. Claude builds and freezes the version itself after Donnie's task 014 report; your job is to have every candidate fix ready, tested and benched, each one separately and all together. **Never edit the frozen files:** build a candidate copy as NEW files under `research/astra/petrova-next/` (copy the frozen modules there, apply patches to the copies), outputs under `data\astra\042\`. Cap: 8 weekly points; `## Wants more usage` if needed. Start after 041b is merged.

## The candidate fixes (one patch each, one commit each)
1. **Four small code bugs** (FIX 111): Donnie's patches and suite `D:\second-sun-donnie\work\011\regression\` (bug1-cycle, bug2-cap, bug3-veto-api, bug4-finite, regression_suite.py; 6 mutants red). Read only from there; copy what you use into your folder.
2. **One-star dump times** (FIX 113): `D:\second-sun-donnie\work\012\camera\DUMP-FRAME-V2-PROPOSED.patch`, test `dump_clock_v2_red_green.py`.
3. **Halfway-eclipse guard** (FIX 114): Stage 3 `stage3_core.py:25-56,268-273` uses phase 0.5 while the mask uses the catalogue secondary phase; Donnie 012 `work/012/camera/clock_contract.py` is the proposed mechanism. Make Stage 3 use the same secondary phase as the mask.
4. **Second-eclipse fix** (T190): only if 041b says ADOPT; otherwise leave it out and say so.
5. Do NOT include the drifting-clock repair (FIX 112, Donnie task 015) or the mask drift blow-up (FIX 101); they are separate studies.

## For each patch, and for the bundle
- Failing test first on the frozen copy, passing after; one mutation per patch shown red.
- Zero-difference identity: on star-sectors the patch should not touch, events identical to the frozen version (say how many star-sectors, and every difference found).
- The bench (T156, the scoreboard; Tree rule 1): P on the design planets and upside-down alarms, frozen vs patch, and frozen vs bundle, with whole-star intervals. A change counts only if it catches more planets without more upside-down alarms.

## Report
`research/astra/reports/042-report.md`: plain verdict per patch (READY, NOT READY, NOT INCLUDED) and for the bundle, with bench numbers, then log, labels, commit hashes, and the exact list of files Claude must copy into a new frozen version.

## Update before start (Claude, 3 Dec 11:14 pm)
041b is merged: the second-eclipse fix (T190) was NOT TESTED on real light, so patch 4 is NOT INCLUDED; say so in the report. Kepler-47 check (T184) is frozen and not part of this job.
