"""Render counts-only handoff and verify delivery, without new science work."""
import ast
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'data/astra/044d'
REPORT=ROOT/'research/astra/reports/044d-report.md'


def read(name):
    return json.loads((OUT/name).read_text(encoding='utf-8'))


def main():
    seal=read('normalized-seal.json')
    audit=read('reference-audit.json')
    assert audit['absent_reference_trials']==151
    assert audit['relative_decrease_percent']>10
    for campaign in ('g2','g3'):
        assert read('identity-'+campaign+'.json')['status']=='complete'
        assert read('final-identity-'+campaign+'.json')['complete_final_records_equal']
    text='''# 044d short dips lane, 4 Dec 2026

Model/effort: runtime identity unverified; brief requests Sol medium.

**Plain verdict: NOT YET.** Normalized input seal and lane-disabled raw-light
identity passed. Paired science execution is BLOCKED by a reference-denominator
conflict, not a KILL verdict for the short lane.

**Branch:** astra/044d-t192-science. No branch switch, Git writes or commits.

## Findings, node 1.3

1. **CONFIRMED, input seal.** The 044d rule compares tracked merge inputs after
   replacing CRLF with LF. PREREG.md still matches the merged Git blob exactly:
   `c41e7606650ea846ee3ff14960d5ccf20d8963e7` at merge
   `4a33391f97389037e64006eac7ebf8dada080aff`, reachable from local main.
   All 59 original raw source locks and six raw artifact locks also match,
   as do inventory availability, canonical paths, sizes and file membership.
   Exactly 25 tracked inputs differ only by line endings. Three deliberate
   non-line-ending faults were rejected. No execution input was normalized on
   disk. Evidence: 044d_verify_package.py and normalized-seal.json. Package SHA256:
   `03072366918d29fa162508e7d111d98ab53a18f4a4e69a3c030ae2a063a4adbb`.

2. **CONFIRMED, bounded runtime qualification.** A new subclass adds a separate
   effective-width queue to the path-adapted frozen Prod, with stock priority,
   threshold 7 and template deduplication. It leaves the frozen source files
   untouched. A 71-input adapter receipt was sealed before opening raw light.
   Synthetic checks cover disabled delegation, 30-minute duplicates, trapezoid
   integration and six bad FITS header cases. Four code mutations were rejected.
   Static extraction confirms the frozen C8 call forwards the event's width.
   Actual enabled-short C8 and complete enabled-short final-tier behavior remain
   NOT TESTED. This is not a qualified short-lane science engine yet.

3. **CONFIRMED, lane-disabled raw identity.** The existing catalogue fence
   checker plus scene quarantine reconstructs exactly the locked 696 clean hosts.
   Before each selected FITS enters preparation, the wrapper checks canonical
   path, size, TIC/sector headers, sky position against the catalogue, and
   TDB/BTJD clock headers. The read/write audit hook confines outputs to 044d;
   the frozen dump-reference adapter temporarily permits its machine inputs.
   The 36 locked sample rows collapse to 27 distinct host-visits: G2 9 and G3 18.
   Both arms are generated in each frozen group. Complete JSON records match
   for 41 groups, G2 15 and G3 26, including SAP/PDC passes where applicable.
   Frozen final SAP union, common-moment, orbit-lock, phase-veto and tier logic
   also matches in complete event records: G2 34 and G3 47. These 81 sample
   records are NOT population alarms or detections. Evidence: identity-*.json,
   final-identity-*.json, their private logs, 044d_qualify.py and
   044d_final_identity.py. Producer verification, not independent review.

4. **CONFIRMED, reference coverage conflict.** The sealed planets-trials.json
   retains 1,237 trials, including 1,011 fresh and 226 pilot. The completed
   042d clean frozen reference has scores for 1,086 of those exact trials,
   including 881 fresh and 205 pilot. All scored trial keys, hosts and period
   bins match the sealed draw. The other 151 have no row in that reference,
   130 fresh and 21 pilot. This was re-derived in 044d_reference_audit.py without
   importing the pipeline or scorer, or reopening mixed-population journals.
   Saved reference rows contain 521 native-arm successes. Their equal-bin
   conditional rate independently reproduces 48.2012405716%.

   PREREG.md says to retain the 1,237-trial denominator and that availability
   does not filter it, while also requiring unchanged official P. The archived
   023_score.py selects only records with nonempty observed crossings; 023_summary.py
   constructs its denominator from the scored rows. The 042d gate therefore
   cannot establish the explicit 1,237-row denominator requested here.
   The exact cause for each absent trial is NOT TESTED in this job.

   As a diagnostic only, assigning all 151 absent rows a failure would give
   42.0965003542%, a 6.1047402174 percentage-point or 12.6651101610% relative
   decrease. That assignment is NOT authorized and was NOT filed as new P.
   Dropping the rows silently would also change the sealed population.
   Historical P and its verdict remain unchanged. No score-based denominator
   choice, replacement trial, protocol edit or reseal was made.

| Reference binary period, d | Locked trials | Scored trials | Native successes | Absent rows |
|---|---:|---:|---:|---:|
'''
    labels=['5 to <10','10 to <14','14 to <20','20 to <27.4','>=27.4']
    for label,row in zip(labels,audit['bins']):
        text+=f"| {label} | {row['locked']} | {row['scored']} | {row['caught']} | {row['absent']} |\n"
    text+='''
These are historical reference counts, not T192 gains or recovery fractions.
The reference draw has no under-5-day bin.

## What I did NOT check

No paired short-plant science trial was executed, and no enabled-short real-light
result was examined. The 582 fresh hosts and 114 pilot hosts remain the planned
science population, not completed science trials. No new P, paired change,
gains/losses, 10,000-host bootstrap intervals, width/depth/brightness/product/era/
period/cadence/adjacency/history science splits, workload, untouched population
alarms or chronic phase-clustering verdict was computed. These are NOT TESTED,
not zeros. Original T156 and planet trials were not rerun; 042d saved reference
rows were independently recounted only. Enabled-short qualification, the paired
science driver, placement/support accounting and final analysis remain unfinished.
Native-exposure integration was checked on synthetic arrays only. FITS content
hashing and full-population header/scene/clock validation were not performed.
No original pilot score journals, fenced photometry, outside service, downloads,
usage panel or independent reviewer was accessed.

## STOP SIGNS hit

The baseline denominator conflicts with the sealed execution requirements.
The [auditor skill](../../../.agents/skills/second-sun-auditor/SKILL.md), section 7,
requires stopping when "a decision number changes by more than about 10% under
your re-derivation, in either direction". The diagnostic denominator sensitivity
is 12.67%. PREREG also explicitly assigns missing baseline reproduction NOT YET.
Claude must reconcile the official observed-trial P denominator with the locked
attempted-trial population and explicitly account for the 151 absent rows.
Any protocol change needs the reviewed seal process. Codex has not chosen a
scientific interpretation or weakened a gate.

Two pre-light preparation corrections were made: NumPy here provides trapz rather
than trapezoid; the locked manifests use rows and author keys. Initial local
adapter receipts were preserved privately before resealing these corrections.
The sealed adapter and qualifier were not changed after raw-light identity began.
The first G2 PowerShell wrapper returned exit 1 after treating native warnings as
NativeCommandError records, despite its completed JSON and final success line.
G3 uses a subprocess log wrapper and returned exit 0. Both completed JSON records
and finalizers were checked; no healthy long-job logs were polled. A trailing CR
on the new usage row was corrected after git diff --check flagged it.
The pre-existing .codex_run.lock was preserved. Read-only Git warned that its
global ignore file was inaccessible; it was not opened directly.

## QUEUE PROPOSALS

FIX, node 1.3: reconcile the 1,237 retained reference trials with the 1,086-row
observed reference before qualifying T192. Evidence: 044d_reference_audit.py and
reference-audit.json. This is a protocol/reference harness issue, not evidence
against the short-lane configuration. Claude files the entry.

## IDEAS

None beyond the authorized task.

## Disagreements with Claude

The normalized seal method works. The remaining scientific execution gate does
not follow from the 042d saved-score pass: it covers 1,086 planet rows while the
new protocol explicitly retains 1,237. The script and table above are the case
for review. No historical verdict is disputed or reinterpreted here.

## Questions for Ahmed

None. Claude can first reconcile the denominator through the existing review
process. No runnable science resume command is claimed: its paired driver and
enabled-short qualification remain unfinished. Read-only reproduction of the
blocking count is:

```powershell
& D:\\second-sun\\.venv\\Scripts\\python.exe -I -B research/astra/scripts/044d_reference_audit.py
```

## Usage

Predicted 30 five-hour / 5 weekly points, cap 6 weekly. Actual NOT VERIFIED:
the usage panel is unavailable. Work stopped at a mandatory scientific gate,
not a claimed measured cap. Lesson: a successful observed-row replay does not
prove identity of an attempted-trial denominator.

## Normalized input SHA256s

Delivery checks: eight new Python files parsed; nine new public files were
scanned against the actual catalogue identifiers, with zero matches. All 71
pre-light adapter/source/artifact locks still match. git diff --check exited 0
after the usage-row correction; it covers tracked changes only. These are
producer static checks, not independent review or additional runtime science.

These are SHA256 after CRLF-to-LF conversion in memory, for every source input.
Tracked merged inputs have identical normalized hashes. Untracked machine inputs
also passed their stricter original byte locks. Hash equality proves byte/text
identity, not semantic correctness or scientific validity.

| Input | Normalized SHA256 |
|---|---|
'''
    for row in seal['inputs']:
        text+=f"| `{row['path']}` | `{row['normalized_sha256']}` |\n"
    text+='\nPrivate artifacts, also checked against their original raw locks:\n\n| Input | Normalized SHA256 |\n|---|---|\n'
    package=json.loads((ROOT/'data/astra/044b/package.json').read_text(encoding='utf-8'))
    for name in sorted(package['artifacts']):
        digest=hashlib.sha256((ROOT/'data/astra/044b'/name).read_bytes().replace(b'\r\n',b'\n')).hexdigest()
        text+=f'| `{name}` | `{digest}` |\n'
    text+='\nNew delivery source SHA256s:\n\n| Source | SHA256 |\n|---|---|\n'
    sources=sorted((ROOT/'research/astra/scripts').glob('044d_*.py'))+[ROOT/'research/astra/t192/runtime_adapter.py']
    for path in sources:
        ast.parse(path.read_text(encoding='utf-8'))
        digest=hashlib.sha256(path.read_bytes()).hexdigest()
        text+=f'| `{path.relative_to(ROOT).as_posix()}` | `{digest}` |\n'
    text+='''
Next: Claude reconciles the reference denominator so a later runner can follow
one unambiguous rule; small unmeasured review usage, requires Claude.

BLOCKED, the reference covers 1,086 of 1,237 locked planet trials; choosing a denominator would require scientific review.
'''
    assert '\u2013' not in text and '\u2014' not in text
    REPORT.write_bytes(text.encode('utf-8'))
    # Public payload scan against actual catalogue identities, never print them.
    import csv,re
    forbidden=set()
    for path in (ROOT/'targets/r1_targets.csv',ROOT/'research/astra/tools/fence_catalog/r1_crossmatch_2026-12-03.csv'):
        with path.open(encoding='utf-8-sig') as f:
            for row in csv.DictReader(l for l in f if not l.startswith('#')):
                forbidden.update(str(row[k]) for k in ('tic','gaia_dr2','gaia_dr3','kic')
                                 if k in row and row[k].isdigit() and len(row[k])>=7)
    public=sources+[REPORT]
    for path in public:
        content=path.read_text(encoding='utf-8')
        assert not set(re.findall(r'(?<![A-Za-z0-9])[0-9]{7,}(?![A-Za-z0-9])',content))&forbidden
    locks=read('adapter-seal.json')['sha256']
    for relative,expected in locks.items():
        assert hashlib.sha256((ROOT/relative).read_bytes()).hexdigest()==expected
    delivery=dict(report_written=True,python_asts=len(sources),public_files_scanned=len(public),
                  normalized_sources=len(seal['inputs']),normalized_artifacts=len(package['artifacts']),
                  catalogue_identity_matches=0,adapter_locks_unchanged=len(locks))
    (OUT/'delivery-checks.json').write_text(json.dumps(delivery,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(delivery))


if __name__=='__main__':main()
