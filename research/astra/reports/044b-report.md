# 044b short dips input package, 4 Dec 2026

Model/effort: runtime identity unverified; brief requests Sol medium.

**Plain verdict: DONE for the input package.** 582 fresh and 114 pilot stars are
locked. No science score, light curve or lane run was read or executed. The
package awaits Claude's merge seal; this is not a scientific adoption verdict.

**Branch:** astra/044b-t192-package. No Git writes or commits by Codex.

## Findings, node 1.3

1. **CONFIRMED, metadata:** 704 design hosts minus eight distinct exclusions
   gives 696 clean hosts. The scene list overlaps the cross-fence alias once.
   All 114 staged pilot hosts are eligible, leaving 582 fresh hosts. Pilot source
   journal hashes are Claude's staged attestation, not independently re-read
   journals. Evidence: 044b_package.py, hosts.json and package.json under
   data/astra/044b/. Original score journals were never opened.

2. **CONFIRMED, metadata:** 21,640 distinct available files across 9,607
   star-sectors: SPOC 5,746, TESS-SPOC 6,393, QLP 9,501. All 696 hosts have files;
   zero missing and zero unmanifested eligible FITS files. There were 700 repeated
   manifest rows, deduplicated by campaign/host/filename. Paths and file sizes
   agree with metadata. No FITS content, header, cadence or quality was read.
   The identity sample locks 36 host-visits across 18 populated strata, both arms.

3. **CONFIRMED, original draw subsets:** 1,983/2,000 T156 detection trials and
   1,237/1,250 planet trials remain after eligibility exclusions alone. Fresh/pilot
   trial counts are respectively 1,527/456 and 1,011/226. Original parameters and
   ordering remain exact. The short-plant plan fixes 230,568 paired geometries
   over all visits, with fresh confirmation and pilot replication kept separate.
   These are planned attempts, not successful observations or recoveries.

4. **CONFIRMED, static provenance:** the 12 frozen source hashes agree with 044
   and 042b receipts. The package locks those files, path-adapted baseline copies,
   scorer recipe, catalogue/machine inputs, original designs and six private
   artifacts. PREREG.md contains the package and artifact hashes. Hash equality
   establishes byte identity, not correctness. Package hashes bind a manifest to
   its sources so later changes cannot silently redefine the experiment.

   Final package SHA256:
   `03072366918d29fa162508e7d111d98ab53a18f4a4e69a3c030ae2a063a4adbb`.
   Final PREREG SHA256:
   `0f07dd0682c025da154521b2c159e625bd2d9f2ce0ff93e119dad17faf38b312`.
   The receipt locks 59 source files and six private artifacts.

5. **CONFIRMED, producer preflight:** 044b_verify_package.py checks the merged
   protocol against current bytes, source/artifact hashes and file inventory.
   It requires a full reference reachable from local main. 044c must call it
   before light access. The positive real-merge gate cannot pass before Claude
   merges; the later science runner and adapter are still outside this brief.

## Verification actually performed

Metadata builder and separate recount checker use project Python -I -B. The
checker re-derives eligible membership with direct catalogue joins, compares the
pilot set, eligible manifest coverage and original trial subsets, verifies hashes,
parses three Python files and scans five public files for catalogue identifiers
and forbidden dashes. It also exercises failures for changed protocol/source
bytes, changed artifacts, absent/changed package hash and missing merge reference.
Source/artifact faults use mocked reads against the actual verifier, leaving real
inputs unchanged. See checks.json.
These are producer checks, not an independent review or runtime science tests.
Final checker exit 0: membership, manifest coverage, original trial identity,
59 source hashes, six artifact hashes, three ASTs and five public-file scans.
All six negative tests rejected faulty inputs. A separate actual CLI invocation
with the existing HEAD refused the changed protocol before input access, exit 1
as expected; evidence: data/astra/044b/seal-refusal.json. This tests the real
pre-merge rejection path, not a positive post-merge launch.

Commands, using D:\second-sun\.venv\Scripts\python.exe with -I -B:

- research/astra/scripts/044b_package.py
- research/astra/scripts/044b_check_package.py

Read-only git diff --check covers tracked changes only. The separate checker
also reads the new untracked public files. Its initial catalogue reader missed
comment-prefixed headers and failed; that reader was corrected before the final
check. No sample rule or source catalogue changed.

## What I did NOT check

No scores, archived outcomes, photometry, runtime FITS fence/clock/scene checks,
actual cadence support, exposure coverage, full-tier adapter, raw identity,
baseline reproduction, recovery, P, alarms or inference. No original pilot
journals, external folders/services, independent fence audit or usage panel.
FITS bytes are not hashed; metadata sizes alone cannot detect same-size changes.
The post-merge positive seal gate remains for Claude/044c.

## STOP SIGNS hit

None blocking this metadata package. Claude's merge is still pending by design.
No frozen files, thresholds, queues or unrelated user files were changed.
The pre-existing .codex_run.lock was left unchanged. Read-only Git warned about
an inaccessible global ignore file; it was not opened directly. rg was absent,
so PowerShell was used. An initial TESS-SPOC filename parser rejected the
hyphenated sector marker and was corrected before completing the inventory.
The initial package receipt is preserved privately as package-initial.json;
the final receipt additionally locks the completed inventory guard.
Two identical initial metadata-builder invocations overlapped after one session
handle was omitted during output handling. Both used the same fixed metadata and
immutable outputs; no extra science job ran. Subsequent verification was sequential.

## QUEUE PROPOSALS

No new entry. Existing T192, node 1.3, awaits merge seal then the separate 044c
integration and qualification job.

## IDEAS

None beyond scope.

## Disagreements with Claude

None.

## Questions for Ahmed

None.

## Usage

Predicted 15 five-hour / 2 weekly points; cap 4 weekly points. Actual NOT VERIFIED,
because no usage meter is exposed. Lesson: a metadata seal locks membership and
provenance but cannot substitute for FITS identity or full-tier runtime tests.

Next: Claude reviews and merges the package to seal the inputs for 044c; small,
unmeasured review usage, requires Claude.

DONE, requested metadata package completed; science execution awaits the merge seal.
