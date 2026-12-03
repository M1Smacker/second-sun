# 042: next Petrova patch set

Codex, runtime model and effort unverified; the brief specifies neither.
3 December 2026, Kuwait. Branch: `astra/042-petrova-next-patches`.

**Plain verdict: PARTIAL. One synthetic mismatch reproduced; no patch is READY.**
Required Donnie source files are outside the AGENTS.md allowed-path table.
No matching copies were found under this checkout's `research/` directory.
No forbidden directory was opened. No candidate was substituted for Donnie's
specified implementation.

Scope disclosure: broad reads of existing project notes printed identifiers and
event details into tool output. None were copied into these deliverables. Future
reads should select only the relevant code or counts sections.

## Verdict per patch and bundle

| Patch | Verdict | Evidence and remaining gate |
|---|---|---|
| FIX 111 bug1-cycle | NOT READY | Supplied patch and regression suite inaccessible under current path rules; not tested here. |
| FIX 111 bug2-cap | NOT READY | Same source blocker; not tested here. |
| FIX 111 bug3-veto-api | NOT READY | Same source blocker; not tested here. |
| FIX 111 bug4-finite | NOT READY | Same source blocker; not tested here. |
| FIX 113 one-star dump times | NOT READY | V2 patch and red/green test inaccessible under current path rules. |
| FIX 114 halfway-eclipse guard | NOT READY | Frozen mismatch reproduced on synthetic inputs; specified clock contract unavailable. No integrated patch. |
| T190 second-eclipse fix | NOT INCLUDED | Brief's pre-start update explicitly excludes it; 041b reports real-light gate NOT TESTED. |
| FIX 112 drifting-clock repair | NOT INCLUDED | Explicit brief exclusion. |
| FIX 101 mask drift blow-up | NOT INCLUDED | Explicit brief exclusion. |
| Bundle | NOT READY | No complete candidate, identity run, or T156 bench. |

For every patch and the bundle: **P, upside-down alarms, and whole-star intervals
are NOT TESTED**, not zero. Real star-sectors processed: **0**. There is no evidence
here of improved planet recovery or unchanged false alarms.

## Findings

1. **CONFIRMED, node 1:** required source discovery returned zero matches under
   `research/` for the named regression suite, bug patches, dump V2 patch/test and
   clock contract. Evidence: `data/astra/042/preflight.json`. This establishes only
   absence under that directory, not absence elsewhere on the PC. Existing Donnie
   audit prose is available but is not the executable patch set.
2. **CONFIRMED, node 1:** FIX 114 has a reproducible synthetic mismatch.
   `pipeline/stage3_core.py` class `Ephem` assumes phase 0.5 in both `dist` and
   `overlap`; `pipeline/petrova_mask.py` function `windows` uses a finite catalogue
   secondary phase and width. For 12 synthetic cases across periods 5, 10, 14, 20,
   30 and 50 days, both Stage 3 checks disagree with the catalogue-centre oracle.
   The mask recognizes the secondary in all 12. Six circular-secondary and
   primary control groups pass. These are unit-level geometry checks, not events
   passing through the full pipeline. `stage3.py:55` constructs `Ephem` without
   supplying the mask catalogue, so integration must address that connection as
   well as the distance formula. A shared phase also needs a shared period and
   epoch; changing one literal alone does not establish clock consistency.
3. **CONFIRMED:** SHA256 values of all 12 frozen modules match before and after
   this reproduction. This proves unchanged bytes during this check only, not
   scientific correctness or agreement with a historical freeze manifest.

## Reproduction and log

One command, from the worktree root:

```powershell
& 'D:\second-sun\.venv\Scripts\python.exe' -B research/astra/scripts/042_preflight.py
```

Completed with exit code 0. Expected failing-contract counts are asserted:

```text
synthetic_cases: 12
failed_contract_checks: distance 12, overlap 12
circular_primary_control_groups: 6
local_required_source_matches: []
frozen_sources_unchanged: true
real_star_sectors: 0
bench_run: false
identity_run: false
mutation_run: false
pipeline_imported: false
```

The script extracts only `Ephem` and `windows` through Python's syntax tree into
isolated namespaces. It never imports pipeline modules or reads catalogue/light
files. Expected distances are computed separately from explicit eclipse centres
in adjacent cycles. The test succeeds when it reproduces the existing failure;
it is not a green test of a fix. Machine output is only under `data/astra/042/`.

Read-only Git checks confirmed the requested branch. Initial status contained
the runner's `.codex_run.lock`, which was left untouched. No Git write, commit,
branch switch, push, download, background job, or external action was performed.
`rg` is unavailable; file discovery used PowerShell and Python instead.
Final static parsing, report punctuation and saved-result checks passed.
The first inline Python verification command failed because PowerShell stripped
quotes; the corrected stdin form ran successfully. `git diff --check` reported
no whitespace errors in tracked changes; it excludes the new untracked files.

## Files for Claude

**Exact list to copy into a new frozen version: none.** No candidate is qualified.
The new `research/astra/scripts/042_preflight.py` is a reproduction harness only.
`research/astra/USAGE.md` contains the usage rows. This report is the handoff.
Commit hashes: none created; the runner owns committing the delivered worktree.

## What I did NOT check

- Donnie's actual patch bytes, regression suite, or clock-contract implementation.
- Passing candidate tests, per-patch mutants, or bundle interactions.
- Full-pipeline events or zero-difference identity on unaffected star-sectors.
- T156 raw-light injections, upside-down alarms, period/brightness/product/era
  splits, whole-star intervals, or the clean design population for a bench.
- Independent review. This is producer verification of a reproduction harness.
- The account usage panel, which is not exposed by the available tools.

## STOP SIGNS hit

AGENTS.md section 4.12 says, **"Anything not listed as allowed is forbidden."**
Its table does not include the `D:\second-sun-donnie\` source folder named by the
brief, and section 4 says to stop a part needing a hard rule broken. Ahmed's
current instruction explicitly says AGENTS.md wins. Therefore the brief's
read-only source instruction does not resolve this conflict. The blocked items
are `work/011/regression/` and the three specified `work/012/camera/` files:
`DUMP-FRAME-V2-PROPOSED.patch`, `dump_clock_v2_red_green.py`, `clock_contract.py`.
No attempt was made to access them. Independent synthetic reproduction proceeded.

The no-Git-write instruction supersedes the brief's one-commit-per-patch request.
No approval bypass was attempted, and no automatic approval rejection occurred.

## QUEUE PROPOSALS

None. FIX 111, FIX 113 and FIX 114 already exist under the next-version work
(Tree node 1); this adds a reproduction receipt to FIX 114, not a new bug.

## IDEAS

None added.

## Disagreements with Claude

No scientific disagreement asserted. The supplied-file location conflicts with
the higher-priority project path rule. Donnie's results have not been refuted or
independently reproduced here.

## Questions for Ahmed

None. Claude can resolve the source staging dependency through the mailbox.

## Usage

Predicted: 15 five-hour points and 2 weekly points for bounded preparation; brief
cap 8 weekly. Actual: NOT VERIFIED, no exposed meter. Runtime model and effort
are unverified. Lesson: check source locations before reading large audit notes;
an executable receipt is necessary before a patch can be integrated and benched.

**Next:** Claude stages the specified Donnie sources and their local dependencies
inside `research/astra/petrova-next/` so integration can proceed within the rules;
staging cost is small and unmeasured, and requires Claude.
