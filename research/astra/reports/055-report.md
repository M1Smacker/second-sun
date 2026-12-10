# 055 independent recount, node 3.2

Codex, runtime model and effort not exposed; the brief specifies neither. Written 10 Dec 2026, 03:12 Kuwait, clock read with Get-Date.

**Plain verdict: 2 issues, both need a fix before a trustworthy final recount.** A partial input-audit tool is delivered. The requested primary-event totals, S2 bootstrap and private lead sheet are BLOCKED by missing input evidence. No statistical verdict is changed.

**Branch:** `astra/055-g1-recount`, unchanged. No commits or Git writes. Existing `.codex_run.lock` preserved.

**Operational deviation:** two light, read-only Python scans briefly overlapped, exceeding the brief's one-process limit. I interrupted my preliminary schema scan and continued with one process. No foreign process was stopped. The dedicated census checks the 3 GiB free-RAM floor before scanning and every 100 groups.

## Findings

1. **CONFIRMED: primary products are not identifiable from the permitted inputs alone (node 3.2).** The G2 census found 3,049 search groups and 1,672 SAP groups. None of their metadata or event rows contains `best`, and none of their events contains `primary`. Search groups include 2,526 with multiple products. The readout obtains the chosen product from a separate table at `pipeline/stage3_report.py:89`. That table's selection uses injection success and noise at `pipeline/audit_all_summary.py:26`, quantities absent from this group's metadata. Choosing a product by name, row order or event SNR would change the prescribed selection. Evidence: `research/astra/scripts/055_recount.py`, `data/astra/055/g2/input-audit.json`.

2. **CONFIRMED: saved tiers are intermediate, and the completion marker is early (node 3.2).** None of G2's 7,008 event rows stores `common`, `orbit_lock` or `p1_veto`. `pipeline/stage3_report.py:94` and `:96` merge SAP events and apply final flags at readout time. This means counting saved tiers directly cannot reproduce final tiers. Separately, `pipeline/r1_run.py:139` writes `v7.json` BEFORE `:140` runs `pdc_pass`. Presence of that marker alone cannot establish completion. All 1,672 finished G2 SAP groups do have `pdc_check == v7u`; that observation does not prove what happens after interruption in other runs.

The useful engineering distinction is between stored intermediate results and the final view assembled from them. A second counter needs the inputs that define that final view, even when it imports none of the producer's code.

## Delivered and verification

- `research/astra/scripts/055_recount.py RUN_FOLDER OUT_DIR`: standard-library-only raw census and input-sufficiency audit. It restricts outputs to `data/astra/055`, requires the marker before listing groups, records schema and raw counts, and exits nonzero without emitting misleading final totals or leads. It is deliberately labelled a partial tool, not the requested finished counter.
- `research/astra/scripts/055_verify.py`: compares the supported file and status counts with the G2/G3 readouts and drops one group in a minimal temporary copy. This mutation tests raw-count sensitivity only, not final tier correctness.
- **CONFIRMED runtime checks:** G2 search/SAP files 3,049/1,672 and all four status counts match its readout exactly: ok 9,646, masked too short 612, no safe windows 201, too little data 2. G3 files 1,604/76 and both status counts match: ok 1,357 and no safe windows 439. These are supported file-count matches, not event-count validation. Evidence: `data/astra/055/verification.json` and both `input-audit.json` files.
- **CONFIRMED mutation:** dropping the one search group from the minimal temporary copy changed group files 1 to 0, metadata rows 3 to 0 and raw events 2 to 0. The verification driver exited 0. This is not the requested full-run final-count mutation, which remains blocked.
- **CONFIRMED G1 availability:** at 03:13 Kuwait, `Test-Path` returned False for the authorized `v7.json` sentinel. No group listing or content read followed. There is no G1 count or lead claim.
- **CONFIRMED bounded tool checks:** both scripts parse with Python's AST parser (static syntax check). Runtime refusal tests rejected the absent G1 marker and an output path outside `data/astra/055`, creating neither test output directory. This did not test the missing final recount functionality.

Commands, using the approved interpreter:

```powershell
& D:\second-sun\.venv\Scripts\python.exe -B research/astra/scripts/055_recount.py data/stage3_g2/r1_g2_unseen_bcd29c7aabb0 data/astra/055/g2
& D:\second-sun\.venv\Scripts\python.exe -B research/astra/scripts/055_verify.py
```

## What I did NOT check

No light curves, searches, injections, pipeline imports, frozen edits, K inputs, seeds, keys, outside services or downloads. Only the expressly authorized finished G2/G3 group outputs were examined. No G1 group contents were read. No primary-event or final-tier count was matched, no per-period or Tmag split was produced, no S2 interval was computed, and no `leads_private.csv` was created. No S1 chances, old power estimates or reference/design-star counts were re-derived. Static source inspection and the raw-census runtime check are not independent review of the frozen filter.

## STOP SIGNS hit

- The brief allows only group JSONs and `v7.json` as run inputs, plus the named target catalogue for bin labels. I did not widen that to read the external best-product table. Its absence blocks final primary counts and everything derived from them.
- I did not substitute intermediate saved tiers for final tiers or invent a completion signal. Readout-time flags must be independently implemented once adequate inputs and completion evidence are authorized.

## QUEUE PROPOSALS

Node 3.2, BUILD: Claude should revise 055 to permit the frozen run's best-product mapping, with its provenance, and catalogue period rows required by c6, then request independent implementation of final SAP union and flags, all-count comparisons and the star bootstrap.

Node 3.2, FIX: use a marker written only after successful `pdc_pass` as the recount launch condition. This proposes a runner change; nothing was edited or rerun here.

## IDEAS

None beyond the prerequisite repairs above.

## Disagreements with Claude

The brief's claim that `v7.json` is written at the end is contradicted by `r1_run.py:139` to `:140`. Its group-only input specification omits the mapping used by `stage3_report.py:89`. Both are reproducible source/data findings, not a silent change to Claude's design.

## Questions for Ahmed

None. Claude can supply the missing input authorization and completion evidence through a revised brief.

## Usage

Predicted 12 five-hour / 2 weekly points, bounded 25 further calls after initial inspection. Actual NOT VERIFIED: usage panel unavailable. Lesson: inspect data sufficiency before promising an independent final recount. Initial required inspection preceded the prediction row; this timing limitation is disclosed.

Next: Claude should revise the recount brief's input and completion requirements so the final counter can be built; this needs Claude, with a small brief-edit cost and a new bounded coding run.
