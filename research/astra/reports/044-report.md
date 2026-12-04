# 044 short dips lane, Codex, 4 Dec 2026, 04:23 Kuwait

Model/effort: runtime identity unverified; brief requests Sol medium.

**Plain verdict: NOT YET.** Preparation is partly complete. No full-filter gain,
planet P, recovery fraction or alarm-budget result has been measured. The required
pre-score commit and pilot-host membership are unavailable in this turn.

**Branch:** `astra/044-t192-short-dips`, unchanged. No Git write or commit.
Starting HEAD: `8f29c66a37063fd35f2808e37e230a0e9695fefd`, merged 042d.
The runner owns the eventual commit; its hash is not yet available.

## Findings, node 1.3

1. **CONFIRMED: 696 clean design stars by catalogue metadata.** The new independent
   metadata census found 704 design stars, one cross-fence catalogue-identity
   exclusion, eight design stars in the scene-quarantine file, and one overlap
   between those exclusions. That means seven additional scene exclusions and
   eight distinct exclusions total. No photometry or event files were opened.
   Evidence: `research/astra/t192/prepare.py` and
   `data/astra/044/preparation-final.json`. This is a population census, not the
   physical/FITS runtime fence guard needed to open light.

2. **CONFIRMED: short templates round to different effective durations.** Ten
   independent rational-arithmetic comparisons agree with the width expression
   extracted from frozen `detect_v2.box_scores`, without executing scores or
   importing the pipeline. At ideal 10-minute bins, requested 0.75, 1, 1.5, 2,
   2.5 h become 2/3, 1, 1.5, 2, 2.5 h. At ideal 30-minute bins they become
   1, 1, 1.5, 2, 2.5 h, so the first two templates duplicate one another.
   This rounding determines which width C8 and coverage must actually test.
   Actual FITS cadence support remains NOT TESTED.

3. **CONFIRMED, synthetic contract only: stock takes precedence in merging.**
   `lane_contract.py` supplies an isolated add-on queue contract. Disabled mode
   returns the stock object unchanged and never invokes the short callback.
   Enabled mode deduplicates effective widths, requires effective event widths,
   keeps stock records, and merges short events using the specified distance.
   Eight test groups passed, including disabled identity, stock priority,
   boundary equality, larger-width handling, within-lane ranking and input
   immutability, invalid inputs, width arithmetic, and the enabled facade.
   Four deliberate faulty variants were caught: stock displacement, boundary
   inequality, wrong maximum width, and ignored off switch. Evidence:
   `check_contract.py` and `data/astra/044/contract-checks.json`.
   **This is not a Stage 3 adapter.** C8, veto, cross-sector and tier integration
   are NOT IMPLEMENTED here. The callbacks are a contract, not production proof.

4. **CONFIRMED: the 12 frozen files remained byte-identical between the preparation
   census and final contract check.** Evidence: the two private receipts. Hashes
   establish byte identity, not scientific correctness. No frozen file changed.

5. **NOT TESTED: exact pilot overlap and fresh-star membership.** Claude's audit
   reports 114 clean pilot stars. If that roster matches this eligibility set,
   there would be 582 fresh and 114 previously used eligible stars. These are
   expected counts, not independently verified memberships. The exact pilot lock
   artifacts and roster are under Donnie's folder outside the allowed paths;
   they were not accessed. The protocol reserves fresh hosts for primary
   evaluation and pilot hosts for separate replication, but fails closed until
   membership and provenance can be checked.

## Protocol and reproducibility

`research/astra/t192/PREREG.md` specifies the population rule, raw-flux paired
plants including eclipse-adjacent placements, both arms, fixed threshold 7,
effective-width merging, full-tier requirements, identity gate, unchanged T156
yardstick, strata, whole-host bootstrap and kill rules. It explicitly says
PREPARATION ONLY, NOT SEALED. Its current SHA256 is
`a0e482549a07d3e9a910e708800998568a714cfbda0c4a4b53421a7a3d1fda5c`.
It still needs the provenance-backed roster and a completed input/baseline
manifest before a scientific seal. A runner commit of this draft alone is not
the launch gate. No score was read before or after writing it.

Commands actually run, sequentially, with exit 0 on the final versions:

```powershell
& 'D:\second-sun\.venv\Scripts\python.exe' -I -B research/astra/t192/prepare.py
& 'D:\second-sun\.venv\Scripts\python.exe' -I -B research/astra/t192/check_contract.py
& 'D:\second-sun\.venv\Scripts\python.exe' -I -B research/astra/t192/check_delivery.py
```

Preparation printed paths before work. All new machine outputs are under
`data/astra/044/`. `preparation.json` is an earlier, superseded receipt retained
there; `preparation-final.json` is authoritative. No downloads or heavy jobs.

The first metadata assertion incorrectly assumed the scene file contained seven
rows instead of eight including the alias. It failed, and the dependent check
then failed because the receipt was absent. Counts-only diagnostics established
the overlap; the corrected check explicitly requires one alias plus seven
additional scene stars. Both final commands passed. This was a script assumption
corrected before any light or score was accessed, not a change to the population.

## What I did NOT check

- No raw-light frozen identity sample or baseline T156 reproduction.
- No full-tier adapter, real-width C8 replay, injection run, planet-level P,
  binned recovery, native background, upside-down alarms or whole-host intervals.
- No terminal 042d benchmark results were read; they do not qualify this lane.
- No independently verified pilot membership, visit selection or runtime FITS guard.
- No independent review or usage-meter reading. The meter is unavailable here.

## STOP SIGNS hit

The brief requires a committed preregistration before scores, while the user's
explicit instruction reserves all Git writes for the runner. I prepared the
protocol and score-free contracts and stopped before science execution. The
missing pilot roster also prevents claiming a new-star split. No permission
question is needed, and no automatic approval rejection occurred.

`rg` was unavailable, so searches used PowerShell. One wildcard search also tried
directory entries and returned access errors; only named files were read after
that. Read-only Git emitted an ignore-file permission warning. No attempt was
made to access that file directly. The pre-existing `.codex_run.lock` was left
unchanged. No fenced light, secret, external service, or forbidden write was used.
One inline static-verification command failed at PowerShell quoting before Python
executed; it was replaced by the reviewable `check_delivery.py` script. Its static
scan covers the new protocol, report and Python files, not session logs or an
independent fence audit. `git diff --check` passed for tracked changes only.

## QUEUE PROPOSALS

Existing T192, node 1.3: retain NOT YET. The next package needs the exact pilot
roster staged under `data/astra/044/`, its source provenance, a metadata visit
manifest and baseline source/trial hashes, followed by the required seal. Then
full Stage 3 integration and scientific qualification remain. No duplicate task.

## IDEAS

None beyond the requested lane.

## Disagreements with Claude

None. A callback contract and a scoring improvement cannot establish official P.

## Questions for Ahmed

None. The remaining seal and source staging belong to the runner/Claude workflow.

## Usage

Predicted 15 five-hour points / 2 weekly points for bounded preparation; cap
6 weekly points. Actual NOT VERIFIED because the meter is unavailable. No claim
of cap exhaustion. Lesson: overlapping exclusion lists need a union count, and a
pre-score seal must include the actual eligible membership and executable inputs.

**Next:** Claude reviews and seals the completed input package for the short dips
test, including the staged pilot roster, so science execution has a valid starting
point; small unmeasured review usage, requires Claude/runner rather than Ahmed.
