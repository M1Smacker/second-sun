# 047b known-planet check, AS-047b, node 3.2

Runtime model and effort are not independently exposed; brief requests Sol medium.
Codex, 4 December 2026, 21:24 Kuwait, clock read with Get-Date.

**Plain verdict: found something, but PARTIAL.** Added two published measured transit centres and six published predictions. The draft now has 11 MEASURED entries, 10 PREDICTED entries and zero certified decoys. It is not sealed or usable for scoring. All twelve system inventories remain incomplete.

**Branch:** astra/047b-truth-list, retained throughout. No commits, branch switches, Git writes, pushes, publishing or agents. The runner's pre-existing `.codex_run.lock` was left alone. Only research/astra notes and scripts changed; all machine outputs and downloaded text are under data/astra/047b/. The old 047 package was read and preserved.

Decision: prepare the source-backed, pre-light truth key for T109. Cap: 5 weekly points, at most 60 tool calls after setup. Predicted usage: 30 five-hour / 5 weekly points. Actual usage is NOT VERIFIED because the panel is unavailable; no claim that the numerical cap was measured. No full-literature completion or seal is claimed.

## Findings

1. **CONFIRMED as extracted published values:** the private draft contains the following entries. These are not completeness counts or verified observable transits. A published fit is labelled MEASURED; a paper forecast stays PREDICTED even after its calendar date has passed.

| System | MEASURED | PREDICTED extracted | NONE IN TESS |
|---|---:|---:|---|
| Kepler-16 | 0 | 0 | UNRESOLVED |
| Kepler-34 | 0 | 0 | UNRESOLVED |
| Kepler-35 | 0 | 0 | UNRESOLVED |
| Kepler-38 | 0 | 0 | UNRESOLVED |
| Kepler-47 b | 0 | 5 | Not established |
| Kepler-47 c | 0 | 1 | Not established |
| Kepler-47 d | 0 | 0 | UNRESOLVED |
| Kepler-413 | 0 | 0 | UNRESOLVED |
| Kepler-453 | 0 | 0 | UNRESOLVED |
| Kepler-1647 | 0 | 0 | UNRESOLVED |
| Kepler-1661 | 0 | 0 | Conditional source-model absence only |
| PH1 | 0 | 0 | UNRESOLVED |
| TOI-1338 | 9 | 4 | Not established |
| 2021 TESS system | 2 | 0 | Not established |

Evidence: `047b_build.py`, `data/astra/047b/truth-list.json`, `047b_verify.py` and its private `verification.json`. Nine measured and four predicted TOI-1338 entries are inherited from 047; the independent source parser rechecked their values and uncertainties. Kepler-47's six predicted centres fall inside at least one saved metadata envelope, but this does not certify cadence coverage.

2. **CONFIRMED source finding, UNCERTAIN preferred forecast:** the 2021 TESS system's [2023 follow-up](https://arxiv.org/html/2310.07527#S4.SS4), Section 4.4 and footnote 5, publishes two precise ELC transit centres with one-sigma errors. They describe the same pair of observed transits, not additional transits. The [discovery](https://arxiv.org/html/2105.08614), Sections III.1, III.2 and Table 7, has six competing orbital families; its forecasts are not six simultaneous truths. The later paper reports a different orbit and distinguishes mean Keplerian from instantaneous dynamical parameters. I did not choose a family or manufacture a new ephemeris. The exact published time scale is retained as BJD; TDB versus UTC is not explicitly stated in the cited timing paragraph. All source sentences and values are private.

3. **CONFIRMED extraction, NOT TESTED current completeness:** [Orosz et al. 2019](https://arxiv.org/html/1904.07255), Section VI.5 and Table 10, provides transit predictions and uncertainties for all three Kepler-47 planets. Its uncertainties come from posterior orbital solutions. The source ledger holds all 87 rows: 61 inner, 16 middle and 10 outer. Six overlap the saved TESS date envelopes and appear once in the extracted transit list. The 2012 discovery and a complete subsequent-literature census are unfinished.

4. **CONFIRMED as a published model prediction, not a measured absence:** [Socia et al. 2020](https://arxiv.org/html/2001.02840), Sections IV.2.2 and V and Table 5, says: "Thus no transits are expected during the TESS Primary Mission." It places the next transit cycle in 2045. All 34 saved metadata rows lie between the published past and future cycles. The private key records a source-supported NONE IN TESS claim with this model scope. Its unconditional `none_in_tess_established` flag remains false because the current follow-up census is incomplete. No orbit was integrated here.

5. **CONFIRMED bookkeeping:** 180 additional forecast source claims are preserved with source table, row, uncertainty, time convention, conversion and source hash: Kepler-47 87, TOI-1338 discovery 39, 2021 TESS discovery 54. Seventeen overlap at least one metadata envelope, including the six Kepler-47 entries already represented in the main draft. Do not add the source ledger to the event count. The TOI-1338 discovery forecasts require reconciliation against measured and newer predicted events. The 54 competing-family forecasts have zero envelope overlaps; that alone is not evidence for no other transits.

6. **CONFIRMED inherited metadata snapshot, limited scope:** twelve COMPLETE MAST queries, 659 selected light-curve catalogue rows, zero unresolved sector tokens. The counts-only summary lists every system's sectors and products. This is archive availability, not an inventory of local files, a unique-event count, or certified cadence/scene coverage. TOI-1338 used an exact target-name fallback with a local position filter; other aliases may be missing. That limitation was present in the saved metadata and is not erased by COMPLETE query status. No new MAST request or light-curve download occurred in 047b.

## Papers read and sources still open

Read in full during 047b means all extracted article text, including tables, references, captions, footnotes and appendices listed below. Figure images were not visually inspected. These are producer readings, not independent review.

| Source | Reading completed |
|---|---|
| [Kostov et al. 2021](https://arxiv.org/html/2105.08614) | Sections I to V; Tables 1 to 25 including appendix tables; references, captions and notes |
| [Sairam et al. 2023](https://arxiv.org/html/2310.07527) | Sections 1 to 5; Tables 1 and 2; Appendix A; references, captions and footnotes |
| [Socia et al. 2020](https://arxiv.org/html/2001.02840) | Sections I to V; Tables 1 to 5; Appendix A; references, captions and notes |
| [Orosz et al. 2019](https://arxiv.org/html/1904.07255) | Sections I to VII; Tables 1 to 11; Appendix A; references, captions and notes |
| [Kostov et al. 2020](https://arxiv.org/html/2004.07783) | Inherited full-reading declaration from 047: Sections I to VI, Tables 1 to 6, references, captions and notes. Not reread in full here. Forecast table newly extracted here. |
| [Wang and Liu 2024](https://arxiv.org/html/2404.18415) | Inherited full-reading declaration from 047: Sections I to V, Appendices A and B, Tables 1 to 3, references, captions and notes. Not reread in full here. Timing tables independently checked. |

Fetched but not read in full: [Welsh et al., Kepler-34/35](https://arxiv.org/html/1204.3955), [Kepler-38 discovery](https://arxiv.org/html/1208.3712), [Kepler-47 discovery](https://arxiv.org/html/1208.5489), [PH1 discovery](https://arxiv.org/html/1210.3612), [Kepler-413 discovery](https://arxiv.org/html/1401.7275), [Kepler-453 discovery](https://arxiv.org/html/1409.1605), [Kepler-1647 discovery](https://arxiv.org/html/1512.00189), [dynamics/habitability follow-up](https://arxiv.org/html/2111.08235), [orbital-methods follow-up](https://arxiv.org/html/2212.05016). A truncated display of the dynamics/habitability paper does not count as a full reading. Kepler-16's [discovery HTML](https://arxiv.org/html/1109.3432) returned HTTP 404 again. Alternative full-text retrieval remains open.

The private inventory records 15 available HTML papers, their hashes and read states, and all transit-captioned tables for continuation. Search results also identified an ESA CHEOPS programme called "Solving the orbital ambiguity". This is an unread lead, not a published timing solution. Discovery and TESS-era follow-up coverage is therefore NOT COMPLETE for any system. No absence of a search result was promoted to absence of a paper or transit.

## Downloads

Python fetched only arXiv HTML, not science files. All three successful fetches went to the previously empty corresponding paths under data/astra/047b/papers/; receipts include URL, size and SHA256.

| Source | Bytes |
|---|---:|
| https://arxiv.org/html/1208.5489 | 575627 |
| https://arxiv.org/html/1409.1605 | 236118 |
| https://arxiv.org/html/2310.07527 | 302162 |
| Total | 1113907 |

Twelve saved HTML papers and the two inherited JSON inputs were copied byte-for-byte from 047 into 047b; no originals changed. This is a local continuation copy, not a new download. No browser file links were opened.

## Verification actually performed

Command: `D:\second-sun\.venv\Scripts\python.exe -B research/astra/scripts/047b_verify.py`.

- Alternate raw-HTML parser and Decimal arithmetic matched the two new measured centres and errors, all 180 additional forecasts, nine inherited measured values and all 27 inherited Wang/Liu forecasts including those outside the metadata envelopes.
- Per-planet counts and all six alternative-family assignments matched source headings. The extracted list has no duplicate system/planet/centre keys. This duplicate check does not reconcile old versus new orbital models.
- Five intentional corruptions were rejected: measured centre, measured uncertainty, source hash, planet assignment and missing orbital family.
- The standalone scoring gate rejected both the actual draft and a falsely labelled seal. This is a tested consumer guard supplied here, not a claim that other consumers cannot ignore JSON flags.
- Seven artifact hashes matched; twelve metadata-query statuses and 659 rows were checked. The source-model absence interval brackets the saved Kepler-1661 observation dates.
- Static checks: all three new scripts compile; five new public files contain no extracted BTJD centre strings and no en/em dash characters. `git diff --check` initially found CRLF append whitespace in the two new usage rows; those rows were corrected without changing older bytes, and the rerun was clean. This scan is not Claude's full fence check, which remains his merge gate.

Two real extraction-check failures were corrected during this task. Empty trailing table cells defeated the exact header match, causing lost family labels and incorrect planet labels. The per-planet expected-count check failed before the parser fix; five new corruption checks pass afterwards. Separately, the alternate parser initially lost plain digits when only the plus/minus was MathML. Its source check failed; retaining text around each math element corrected it. Neither failure touched the frozen filter or prior 047 files.

Initial read attempts also exposed PowerShell line-versus-whole-file slicing and Windows stdout encoding errors. The replacement reader uses explicit UTF-8 stdout. Failed and truncated displays were not counted as completed readings.

Useful concept: a source claim and an event are different objects. Several published models can predict different windows for one event; keeping their provenance separately prevents counting competing models as extra planets or transits.

These checks are producer verification using a different extraction method, not independent scientific review. No detector, injection, recovery, science runtime or light-curve tests ran.

## Hashes

| Artifact | SHA256 |
|---|---|
| Private truth-list.json | d792e0c2badb5c6b09781b829f9d5bd8f37277fb562b1fd445837b985d9a0fc2 |
| research/astra/047b-TRUTH-LIST-SUMMARY.md | f75813224a9fd157fd7b5ef876af89f8165be0998ca21808eced1bcf9b6b1698 |
| Inherited metadata snapshot | 3289e1689e113a8e9ab95b8d56369af6c24a044eeba3cdaf5c8a43aaea2614b4 |

The private hashes.json additionally identifies the source inventory, transit-table inventory, absence table and unchanged 047 decoy protocol. Hash equality establishes byte identity only.

## What I did NOT check

Every discovery paper and every TESS-era follow-up in full; completeness of published timings for all systems; reconciliation of old forecasts against new timings; current preferred orbit of the 2021 TESS system; exact barycentric cadence membership, gaps, quality flags, eclipse exclusions, core/flank coverage; local file holdings; independent human/agent review. No light, FITS, event files, plots or pipeline modules were opened. No period extrapolation, orbit fitting or threshold choice was made.

## STOP SIGNS hit

Node 3.2: decoy certification cannot proceed under the unchanged 047 protocol without internal gap intervals, binary eclipse exclusions and the final core/flank scoring contract. Product start/stop times are insufficient. This blocks step 4 and the seal, not the remaining literature work. I did not weaken the rule, generate pretend empty windows or choose a scoring tolerance. Step 1 and the comprehensive part of step 2 remain unfinished in this capped continuation; step 3 has an inherited bounded metadata snapshot; step 5 has an explicitly partial private draft and counts-only summary. No fence breach or forbidden write occurred.

## QUEUE PROPOSALS

BUILD, node 3.2, continuation of T109 rather than a new project: complete the unread discovery/follow-up ledger and reconcile source claims; supply the coverage/scoring inputs required by the already fixed decoy rule before sealing. The missing inputs are prerequisites, not permission to inspect light in this brief.

## IDEAS

None beyond the authorized truth-list work.

## Disagreements with Claude

None. The brief's complete result is not yet delivered; this report must not be treated as a seal.

## Questions for Ahmed

None requiring his decision during this continuation.

## Usage

Predicted: 30 five-hour / 5 weekly points; cap 5 weekly. Actual: NOT VERIFIED, usage panel unavailable. Lesson: header-count checks catch silent scientific mislabelling that a numeric conversion check alone misses. The runner owns meter enforcement; no measured spend is invented.

Next: Claude reviews this partial package to scope the remaining T109 evidence and missing decoy prerequisites; low review usage, requires Claude.

PARTIAL, full literature/timing completeness and certified decoys remain unfinished.
