# 042d: next Petrova patch set, identity and frozen bench gate

Codex; runtime model and effort unverified. Brief requests Sol medium.
4 December 2026, Kuwait. Branch: `astra/042d-petrova-next-bench`.

**Plain verdict: PARTIAL. The eventful identity matrix is accounted for. Bug3 is NOT READY because production search coverage is missing. No patch is qualified for freezing.**

Scope disclosure: required instruction and project-state reads emitted existing
identifiers in tool output. No identifiers or event details were added to these
deliverables. A CRLF conversion in the usage ledger was detected and corrected
against its unchanged HEAD bytes before retaining the new row.

## Verdict per patch

| Candidate | Verdict | Completed evidence | Missing qualification |
|---|---|---|---|
| FIX 111 bug1-cycle | NOT READY | Inherited synthetic red/green/mutant; eventful comparison below | Full raw-light bench and unaffected-group identity |
| FIX 111 bug2-cap | NOT READY | Same synthetic evidence; two eventful groups identical | Full raw-light bench |
| FIX 111 bug3-veto-api | NOT READY | Same synthetic evidence; production caller audited | Persisted search coverage, production wiring, full bench |
| FIX 111 bug4-finite | NOT READY | Same synthetic evidence; two eventful groups identical | Full raw-light bench |
| FIX 113 one-star dump times | NOT READY | Same synthetic evidence; two eventful groups identical | Full raw-light bench and broader product/era checks |
| FIX 114 halfway-eclipse guard | NOT READY | Same synthetic evidence; changes measured below | Full raw-light bench and unaffected-group identity |
| Bundle | NOT READY | Eventful changes measured below | Bug3 integration and full raw-light bench |
| T190 second-eclipse fix | NOT INCLUDED | Explicit exclusion | Separate study |
| FIX 112 and FIX 101 | NOT INCLUDED | Explicit exclusions | Separate studies |

For every candidate and the bundle, **planet P, upside-down alarms, whole-star
intervals and period/brightness/product/era bench splits remain NOT TESTED**.
They are not zero. No scientific improvement is claimed.

## Eventful identity matrix, completed

**CONFIRMED, Tree node 1.** The 042c matrix finished before this task. Its receipt
contains 16 runs: frozen copy, six individual candidates and bundle, each on
one saved event-bearing clean-design star-sector per campaign. Frozen replay
reproduced the saved events: six in one campaign and one in the other, with
zero preparation errors and zero baseline differences. There were two product
groups in total, so SAP coverage is not established by this small selection.

`042d_bench.py prepare` independently paired the saved before/after event
dictionaries and checked its counts against the matrix receipt. It also verified
96 candidate-module SHA256 values and all 12 frozen-module SHA256 values against
the 042b manifest. Hashes establish byte identity, not scientific correctness.
No new raw-light replay was needed to finish this already completed matrix.

| Variant | Identical groups / 2 | Removed events | Added events | Retained events with changed fields |
|---|---:|---:|---:|---:|
| bug1 | 1 | 2 | 0 | 4 |
| bug2 | 2 | 0 | 0 | 0 |
| bug3 | 2 | 0 | 0 | 0 |
| bug4 | 2 | 0 | 0 | 0 |
| FIX 113 | 2 | 0 | 0 | 0 |
| FIX 114 | 0 | 0 | 0 | 7 |
| Bundle | 0 | 2 | 0 | 5 |

Every differing field, with number of retained events affected:

- bug1: `c8_n` 4; `c8_best` 2.
- FIX 114: `ph_d` 7; `tier` 5; `c5` 6; `ecl_overlap` 6.
- Bundle: `ph_d` 5; `tier` 3; `c5` 4; `c8_n` 4;
  `ecl_overlap` 4; `c8_best` 2.
- The other four individual variants had no differing fields.

Evidence: `data/astra/042d/event-difference-recount.json`, compared to
`data/astra/042c/eventful-identity-summary.json` and its private runtime groups.
All before/after event dictionaries remain in those private groups. Matching
uses kind, product, centre and duration and rejects ambiguous pairing.
These are affected-group observations, not an unaffected-group identity proof.
The synthetic red/green/mutation results are inherited from 042b and 042c;
they were not rerun here.

## Bug3 production coverage audit

**CONFIRMED, Tree node 1.** There is one production call, in candidate
`stage3_report.py`, function `apply_v7`. It calls `PM.veto_events(ev[P])` without
`replayable_sectors`. The helper's default therefore still uses detected events
to determine the number of other sectors.

The search does not persist the necessary phase coverage. In candidate
`stage2_search.py`, `prepare` saves `n_searched`, a count after masking, and
`meta['p1']`, whose `recovered` intervals describe light recovered from the old
mask. Neither records finite detector support for the searched box durations.
Eventless searchable sectors cannot be reconstructed from event rows.

The concrete capture point is `stage2_search.Prod.scores`: record the finite
box-score centres by duration, together with product, sector and the mask clock.
`do_group` would persist that support even for products yielding no events.
The arm-independent coverage definition must be specified for the paired arms;
it must not depend on whether a threshold-crossing event was detected.
`stage3_report.load` would then collect those records before `apply_v7`, which
would pass the validated coverage provider into `veto_events`.

**No guessed callback or candidate source change was made.** This follows the
brief's explicit missing-record branch. Evidence:
`data/astra/042d/coverage-audit.json`; AST caller check and source-contract checks
in `042d_bench.py prepare`. This is static evidence, not a production runtime fix.

## Frozen bench adapter and running gate

The new `research/astra/scripts/042d_bench.py` adapts the existing 023 scorer to
load the frozen candidate modules through the 033 guarded harness. It removes
the eight excluded design entries before selecting any light or event group,
asserting that 696 clean design stars remain. It filters archived draw metadata
to that population, keeps the existing scoring rules and performs the original
per-trial B and DS identity assertions. This first gate scores saved raw-injection
replays. It does not regenerate raw light.

After all four campaign/bench passes, the supervisor compares every B recovery
decision and every B alarm against the 033 archived baseline restricted to the
same clean population. Original 704-star headline numbers cannot be assumed to
apply after the exclusions. Removing stars can also alter shared event context;
any resulting mismatch fails this gate rather than being silently accepted.

**NOT TESTED at handoff:** the frozen scoring gate's terminal result. It was
launched at about 04:13 Kuwait, with two workers and process-local
`NUMBA_NUM_THREADS=2`. Four Python processes were present before launch.
`progress.json` records its start plus two hours as an unmeasured conservative
finish estimate, approximately 06:13 Kuwait. One bounded blocking wait ended
while the gate was still running. No healthy log was read and no further status
poll was made. The supervisor writes a terminal `complete` or `failed` receipt.

Evidence when terminal: `data/astra/042d/progress.json`,
`gate-supervisor.log`, `gate-supervisor-error.log`, campaign gate logs and,
only on success, `frozen-gate.json`.

The full candidate raw-light generator, injection replacement adapter and
qualification summary are **unfinished**. A successful scoring gate alone does
not satisfy the requested raw-light adapter proof or qualify any patch. No
candidate bench has been launched. This is a machine-wait checkpoint, not a
claim that the usage cap was reached or that authorization is missing.

## Commands

Completed preparation, exit 0:

```powershell
& 'D:\second-sun\.venv\Scripts\python.exe' -I -B research/astra/scripts/042d_bench.py prepare
```

Already launched in the background, do not launch a duplicate:

```powershell
& 'D:\second-sun\.venv\Scripts\python.exe' -I -B research/astra/scripts/042d_bench.py gate
```

After the supervisor is terminal, this command recounts the frozen scoring gate:

```powershell
& 'D:\second-sun\.venv\Scripts\python.exe' -I -B research/astra/scripts/042d_bench.py summary
```

That command continues the frozen-gate verification only. There is not yet a
validated command for the full candidate raw-light matrix. If the gate fails,
the brief requires stopping and reporting, not running candidates anyway.

## Files and commits for Claude

**Exact list to copy into a new frozen version now: none.**
No frozen or candidate module was edited. The review-only bundle patch remains
`research/astra/petrova-next/candidates/bundle.patch`, covering counterparts of
`stage2_search.py`, `detect_v2.py`, `stage3_core.py`, `stage3.py`,
`stage3_report.py`, `vopts.py` and `petrova_mask.py`.

Starting HEAD: `59ba250e33ce5586b5e0b9fd2b5bb7ba8d6af87c`.
Inherited candidate source: `782b8146`, merge `f56d4514`, as recorded in 042c.
No commit or Git write was performed. The runner owns the eventual commit.
The pre-existing `.codex_run.lock` was left alone.

## What I did NOT check

- Terminal frozen scoring-gate outcome, full raw-light adapter reproduction,
  or any candidate qualification bench.
- Whole-star intervals, requested stratified results or scientific improvement.
- Broader unaffected-event identity, SAP identity or every product/era clock path.
- Independent review or the account usage meter, which is unavailable here.

## STOP SIGNS hit

Bug3 lacks the required production coverage record. The brief permits recording
the capture location and marking it NOT READY; no callback was invented.
No frozen-code edit, fenced-light experiment, external write or Git write was
attempted. No permission request or automatic approval rejection occurred.

## QUEUE PROPOSALS

Node 1, existing FIX 111 bug3: retain the missing coverage-record and production
integration requirement before qualification. No duplicate item proposed.

## IDEAS

None added.

## Disagreements with Claude

None. A helper-level repair and an eventful smoke do not qualify a filter version.

## Questions for Ahmed

None.

## Usage

Predicted 30 five-hour points / 5 weekly points; cap 6 weekly points.
Actual NOT VERIFIED: the usage meter is unavailable. No cap exhaustion claimed.
Lesson: the frozen comparison must use the same clean population on both sides;
matching totals alone cannot establish per-trial reproduction.

**Next:** Codex reads the terminal frozen-gate result before proceeding, to enforce
the brief's reproduction stop rule; small unmeasured usage, no new human decision
needed.
