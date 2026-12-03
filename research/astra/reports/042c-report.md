# 042c: next Petrova patch set, finish attempt

Codex; runtime model and effort unverified, brief specifies neither.
3 December 2026, Kuwait. Branch: `astra/042c-petrova-next-finish`.

**Plain verdict: PARTIAL. No patch is qualified for freezing. The repeat-veto API still lacks production coverage wiring; the full qualification bench remains unrun.**

Scope disclosure: the initial required project-state reads printed existing
identifiers in tool output. No such identifiers were added to these deliverables.
One nonblocking process-status check was made before the project's 30-minute
interval; that was a polling-rule slip. No healthy runtime log was read.

## Verdict per patch

| Candidate | Verdict | Regression evidence | Remaining requirement |
|---|---|---|---|
| FIX 111 bug1-cycle | NOT READY | Frozen red, candidate green, revert mutant red | Full raw-light bench and broader identity |
| FIX 111 bug2-cap | NOT READY | Two frozen red, two green, two mutant red | Same |
| FIX 111 bug3-veto-api | NOT READY | Helper red/green/mutant established | Production caller supplies no independent phase coverage; full bench also missing |
| FIX 111 bug4-finite | NOT READY | Three frozen red, three green, three mutant red | Full raw-light bench and broader identity |
| FIX 113 one-star dump times | NOT READY | Frozen red, green, mutant red | Full bench, product/era conversion coverage |
| FIX 114 halfway-eclipse guard | NOT READY | Frozen red, green, mutant red | Full bench and affected-clock event comparisons |
| Bundle | NOT READY | All nine synthetic checks green | Includes unresolved bug3; full bench missing |
| T190 second-eclipse fix | NOT INCLUDED | Explicit brief exclusion following 041b | Separate study |
| FIX 112 and FIX 101 | NOT INCLUDED | Explicit brief exclusions | Separate studies |

**For every candidate and the bundle, planet P, upside-down alarm totals and
whole-star confidence intervals are NOT TESTED here. They are not zero.**

## Findings and evidence

1. **CONFIRMED, node 1: the saved 042b regression work is present and its source
   bytes still match.** `042c_finish.py verify` checked 96 candidate hashes,
   72 revert-mutant hashes, 12 frozen-module hashes and parsed 168 candidate and
   mutant modules. The saved receipts record nine frozen failures, nine candidate
   passes, nine mutant failures and nine bundle passes. These are inherited
   runtime results, not a claim that 042c reran them. Mutants revert each patch
   to baseline. No candidate was rebuilt, and no frozen module was edited.
   Evidence: `data/astra/042c/verification.json`, original
   `data/astra/042b/{baseline-red,synthetic-results,source-manifest}.json`.

2. **CONFIRMED, node 1: helper correctness does not establish production
   integration.** The saved `integration-contracts.json` records one production
   `veto_events` caller without `replayable_sectors`, and a synthetic case where
   the default call disagrees with the coverage-aware call. The candidate's
   default deliberately retains legacy semantics. This does not implement the
   intended repair end to end. Inferring search coverage from detected events
   would recreate the underlying problem, so no guessed callback was supplied.
   The candidate remains a proposal, not a fixed production veto.

3. **CONFIRMED, node 1: the clock unit contracts are stronger than a phase-only
   substitution, but are not the bench.** The inherited receipt has 1,212
   no-catalogue clock identity cases, 18 secondary fallback cases, six production
   constructor checks, four rejected invalid dump supports and an endpoint
   fallback check. FIX 114 supplies the mask catalogue period and epoch as well
   as secondary phase to the Stage 3 checks. This does not establish agreement
   on every real event or on fitted mask timing offsets.

4. **CONFIRMED, node 1: the first runtime smoke was too weak.** Two distinct
   clean design star-sectors, one per campaign, had zero events in all variants.
   One had too little data after masking; the other loaded successfully.
   Sixteen comparisons were equal, but that is empty-event identity, not a
   useful proof of event preservation. Evidence:
   `data/astra/042c/identity-summary.json` and its private runtime groups.
   A second matrix selects the first clean group in each campaign with saved
   baseline events, before observing any candidate outcome. All variants use
   those same groups. Its result is recorded below.

## Event-bearing identity matrix

Pending completion when this report was first written. The final receipt is
`data/astra/042c/eventful-identity-summary.json`; qualification remains pending
regardless of this small smoke's outcome.

## Commands and completed work

From the checkout root:

```powershell
& 'D:\second-sun\.venv\Scripts\python.exe' -I -B research/astra/scripts/042c_finish.py verify
& 'D:\second-sun\.venv\Scripts\python.exe' -I -B research/astra/scripts/042c_finish.py matrix
```

The second command is a resumable **identity smoke only**, not the T156 bench.
It uses the 042b guarded runtime harness with output redirection to 042c,
candidate hash validation, two workers and process-local NUMBA_NUM_THREADS=2.
The clean-design guard removes the eight excluded entries, asserting 696 remain.
The matrix includes the frozen-copy baseline, six separate candidates and bundle.
No threshold was selected from these results.

**Unfinished brief requirement:** no validated command for the complete new
T156 matrix is delivered. The existing 023/033 runners target different recipes
and need an adapter for these candidate modules and the current clean-design
exclusions. Running them unchanged would not measure this patch set. Providing
their command as if it did would be false. Raw injections, background reruns,
planet aggregation, whole-star intervals and period/brightness/product/era
splits remain to be implemented and validated for this matrix.

## Files for Claude

**Exact list to copy into a new frozen version now: none.** No patch qualifies.
For later integration review, `research/astra/petrova-next/candidates/bundle.patch`
changes exactly these seven frozen-module counterparts:

- `stage2_search.py`
- `detect_v2.py`
- `stage3_core.py`
- `stage3.py`
- `stage3_report.py`
- `vopts.py`
- `petrova_mask.py`

Use the patch for review, not a blind copy of the harness-redirected modules.
The 042b source commit is `782b8146`; its merge is `f56d4514`; this brief is
`133bec08`. No commit was created here. The runner owns committing the worktree.
The user-requested report filename supersedes the brief's 042b report filename.

## What I did NOT check

- Full T156/P qualification, whole-star intervals or science improvement.
- Broad unaffected-star identity, all products/eras, or all excluded-star cases.
- End-to-end bug3 behavior with a validated independent coverage provider.
- Independent review. Hash equality proves bytes, not correctness.
- The account usage meter, which is unavailable through the exposed tools.

## STOP SIGNS hit

No frozen-code edit, fenced-light experiment or external write was attempted.
The user's no-Git-write instruction overrides the brief's commit requests.
No approval request or automatic approval rejection occurred.
The missing bench adapter is unfinished work, not an authorization blocker.

## QUEUE PROPOSALS

Node 1, existing FIX 111 bug3: retain the production-coverage integration gap
under the current item before declaring the repair complete. No duplicate queue
item is needed. Claude files any queue change.

## IDEAS

None added.

## Disagreements with Claude

No scientific disagreement. Helper-level test passes cannot yet justify freezing.

## Questions for Ahmed

None.

## Usage

Predicted 30 five-hour points / 5 weekly points; cap 6 weekly points.
Actual NOT VERIFIED because the usage meter is unavailable. Lesson: test real
event preservation explicitly; empty output equality can hide unexercised paths.

**Next:** Claude reviews this report and the unresolved production-coverage gap
before scheduling the missing bench adapter; review cost is small but unmeasured,
and Claude owns the handoff.
