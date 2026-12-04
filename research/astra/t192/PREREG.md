# 044 short dips lane: pre-score protocol, node 1.3

Status: FINAL INPUT PACKAGE, AWAITING CLAUDE MERGE. Claude's merge of 044b is
the seal. No science run is authorized by this preparation job. The later 044c
runner must refuse to start if this file differs byte for byte from that merged
copy, or any locked input has changed. No Git write is authorized for Codex.
The physical fence guard, executable full-tier adapter and runtime baseline
identity remain mandatory execution gates, not results of this package.

## Decision and population

Compare the stock frozen Petrova path against stock plus a separate short lane.
ADOPT FOR NEXT VERSION requires higher planet-level P on the unchanged T156
yardstick, with neither native nor upside-down final background counts exceeding
stock, and no lost stock planet. Otherwise NOT YET or KILL under the rules below.
No threshold or sample change is allowed after looking at its scores.

Only the 696 clean design stars are eligible. Derive the exclusion of the known
cross-fence alias from catalogue Gaia identity, then exclude the seven design
additional scene-quarantine stars. The scene file has eight design stars total,
including the alias, so remove eight distinct stars, not nine. Fence A and Fence B
photometry is never opened.

Primary short-plant evaluation: all eligible hosts absent from Donnie's complete
114-host pilot roster, with all available authorized visits and products. Separate
replication stratum: eligible pilot hosts, never pooled as fresh confirmation.
Verified metadata membership: 582 fresh hosts and 114 pilot hosts, 696 total.
The staged roster is data/astra/044/pilot-roster.csv. Its provenance JSON attests
the two source journals' SHA256s and 114 distinct hosts. All staged hosts are
eligible. The original journals were not opened, because they contain scores and
are outside this job's allowed sources. Claude's staged provenance supplies that
link; this is not an independent recount of those journals. Exact membership,
history and catalogue metadata are locked in hosts.json. Missing membership is
a hard launch failure.
Do not substitute an arbitrary 114-host draw or pretend all 696 hosts are new.

Use all authorized visits of selected hosts, without a score-based selection or
post-hoc sample expansion. Report missing products, files, clocks and ephemerides
as exclusions, not clean nondetections. Preregister a metadata manifest of exact
visits before opening their light. The existing physical-fence guard, FITS identity
and clock checks remain mandatory; the metadata count script is not that guard.

The locked visit manifest contains 21,640 unique available files over 9,607
star-sectors: 5,746 SPOC, 6,393 TESS-SPOC and 9,501 QLP. All 696 hosts have files.
There are zero missing or unmanifested FITS files in the eligible host folders;
700 repeated manifest rows were deduplicated by campaign, host and filename.
Inventory checked names, canonical paths and byte sizes only. File contents,
cadences, clock validity, geometry availability and exposure support are untested.
Missing/changed files or newly available files require a reviewed package update
and new merge seal before execution, never silent sample expansion.

## Paired plants and controls

Seed 192044, paired between versions and arms. Cross widths 0.75, 1.5, 2.4, 4.5 h
with depths 1500, 3500, 6500 ppm. One plant per realization, before masking,
windows, detrending or binning, in every available product at the same time.
Use multiplicative trapezoids with ingress and egress each 10% of total width,
integrated over native exposures by 21 equally spaced sub-exposure samples.
No injection after conditioning is claimed to test the upstream SPOC pipeline.

For each width/depth/visit, attempt one general-support placement and one with
centre within one full catalogue eclipse width of an eclipse centre. General
placement is a uniform draw across the raw visit baseline. Adjacent placement
chooses a catalogue eclipse centre within that baseline uniformly, then a uniform
offset in plus or minus one full catalogue width. Choose primary and secondary
equally when both have usable catalogue widths. Draw before inspecting flux.
Missing geometry or insufficient observed support is retained as a failed or
unobservable attempt, with a separate observable denominator. Do not relocate
plants to improve recovery. Same geometry in both arms: native flux f times
(1 - pulse); inverted flux (2 - f) times (1 + pulse). The untouched controls are
f and 2 - f. Keep product and arm-specific loading failures explicit.

Match at distance <= max(0.025 d, injected full width / 48) to a final tier-1 event.
Subtract qualifying untouched background matches separately for each version.
Report missing, unobservable, attempted and background-confounded trials.

## Add-on contract

Stock grid stays 3, 4, 5, 6.5, 8, 10, 12, 15, 20 h, with its original events,
ordering, widths and decisions untouched. The short bank is 0.75, 1, 1.5, 2, 2.5 h
at score >= 7, fixed in advance. No calibration or threshold scan is authorized.
Do not place both banks in one greedy merge. Drop a short event when any stock
event is within 0.1 d plus half the larger full box width. Apply the same greedy
rule within the short queue, ranked by descending score, then centre and width.
Boundary equality counts as overlapping. Work per star, sector, product and arm.

Use the actual bin width, exactly matching the scorer's rounded integer bin count.
Collapse duplicate effective templates. Report both requested and effective widths.
Expected effective hours for the short bank:

| Input cadence | Search bin | Effective short widths, h |
|---|---|---|
| 20 s, 2 min, 200 s, 10 min | 10 min | 2/3, 1, 1.5, 2, 2.5 |
| 30 min | 30 min | 1, 1, 1.5, 2, 2.5 |

The 30-minute duplicate is scored only once. Do not relabel a 40-minute box as
45 minutes when testing C8, coverage, vetoes or merging. Retain requested width
only as provenance. Real runtime cadence can differ from these ideal values.
All short events must traverse the same full Stage 3 C8/second-product, systematics,
merge, cross-sector and tier logic, at effective width. No callback-only test
qualifies as full Stage 3 integration. Confirm C8 actually queries that width.

## Identity gate and frozen benchmark

Before paired science runs, seal the exact baseline source hashes, adapter hashes,
options and T156 trial manifest. The baseline must be the frozen reference, not
the unqualified 042 candidate bundle. Reproduce the unchanged T156 baseline on
the same clean eligible population before interpreting a difference.

Lane disabled must call only the stock path. Check exact complete event records
on a metadata-ranked sample containing both campaigns, both arms, SPOC and FFI,
and pre-56, 56 to 93, 94 onward eras wherever available. Rank by SHA256 of
seed/campaign/host/sector, choose the first two distinct hosts in each nonempty
campaign/product/era stratum. Empty cells are NOT TESTED. Any difference blocks
qualification; disclose every difference and stop without tuning. A synthetic
contract check is not this raw-light identity proof.

Keep official P and its original weighting, planet definition, eligible trial
denominator and whole-host clustering unchanged. Fence-ineligible reference trials
are not reopened: report the clean subset and the limit on comparability to the
historical headline. A new plant recovery fraction is not official P.

## Analysis and stop rules

Report paired planet P and change; short-plant recovery by injected width, depth,
brightness (<11, 11 to <12, >=12), binary period (5, 10, 14, 20, 27.4 d edges,
with underflow/overflow), product, cadence and era (1 to 26, 27 to 55, 56 to 93,
94 onward), plus eclipse-adjacent status and pilot history. Empty bins remain
visible. Count final tier-1 controls in both arms and all-event/human workload.
Use 10000 paired bootstrap resamples of whole hosts, seed 192045, 95% percentile
intervals. Keep all visits/products/plants of a host together. Report both exact
counts and intervals, including paired gains/losses. Do not treat plants as
independent stars.

## Exact input and execution lock, completed by 044b

All private package artifacts live under data/astra/044b/. hosts.json contains
the exact fresh/pilot split; visits.json identifies every file by campaign, host,
sector, product, relative path and metadata size. identity-sample.json fixes two
distinct hosts in each of 18 campaign/product/era cells, 36 host-visits total,
with both arms required. There are no empty cells in this metadata sample.
Full event records, not just their counts, must match with the lane disabled.

short-trial-plan.json fixes 230,568 paired geometries, 24 per available
star-sector, before scoring. Both versions and arms share each geometry, and all
available products use the same centre. A visit is a host-sector, not a separate
independent trial for every product. The raw time union across products supplies
the visit baseline after the seal; individual product support is tested separately.
For each cell seed random.Random with the big-endian integer SHA256 of UTF-8
compact JSON [192044,campaign,tic,sector,width_index,depth_index,placement], with
zero-based indices, tic a decimal string, and placement the exact string general
or eclipse_adjacent. Use json.dumps separators=(',',':'), ensure_ascii=True.
General placement consumes one uniform baseline draw. Adjacent placement first
chooses equally between usable primary/secondary eclipse types, then uniformly
chooses an eclipse centre in the baseline, then draws a uniform width offset.
Missing geometry or support never triggers a replacement. No raw flux is read
in this package, and no actual centre is selected yet.

T156-trials.json retains 1,983 of the original 2,000 detection trials, excluding
17 on catalogue-ineligible hosts. planets-trials.json retains 1,237 of the
original 1,250 planet trials, excluding 13. These are the unchanged historical
draws with only the required clean-host restriction, not a redraw. Fresh/pilot
counts are 1,527/456 detection trials and 1,011/226 planet trials. Neither product
availability nor pilot history filters these reference denominators. Keep the
five original period-bin weights and report missing trials as missing. The
historical full-population headline and clean subset are not interchangeable.
Primary short-plant confirmation uses fresh hosts only; pilot replication is
separate. For the reference yardstick show both the full clean subset and history
strata, without describing pilot results as fresh confirmation.

Baseline options are c6,p1. Freeze the 12 pipeline source bytes and the already
path-adapted baseline copies under research/astra/petrova-next/candidates/baseline/.
Do not use any candidate-patch variant. The archived scoring comparison uses
023_score.py V0 index 0, adopted recipe B, as in the frozen 042d gate. A saved
scoring gate does not substitute for raw-light identity or a full-tier short lane.
package.json locks source/catalogue/machine-input hashes, both original trial
design hashes, and the six private artifact hashes. It does not hash FITS content:
this is a metadata inventory, and equal sizes cannot establish content identity.
The runtime physical identity/scene/clock guard is still required before flux.

Before opening light, 044c must invoke the project Python with -I -B and
research/astra/scripts/044b_verify_package.py --merged-ref <full Claude merge SHA>.
It requires the reference to be an ancestor of local main, exact protocol bytes
from that commit, current locked source and artifact hashes, matching tracked
source bytes at that commit, and unchanged file inventory and sizes. Missing
reference, missing package, changed protocol/input or changed inventory refuses
execution. No Git write occurs. This preflight is a required part of the future
runner; no science runner exists or executes in 044b. Its adapter must be built
and sealed before scores, without changing this fixed analysis from observed
results. An input seal alone does not qualify an adapter scientifically.

Kill this configuration if either final untouched-arm count exceeds stock, stock
planet recovery decreases, or P does not improve at the matched budget. Also kill
if all positive short-plant gains are confined to 0.75 h at 6500 ppm. For added
native events with catalogue geometry, report the share within one eclipse width
and compare to the time-support share. Define chronic phase clustering before
scores as at least three added events on a host in distinct visits with circular
phase span <= one full catalogue eclipse width and an excess over its support
share. Any such cluster blocks adoption pending a separately preregistered study.
Unknown geometry blocks a clean clustering verdict. No narrowing in this run;
a narrower lane requires a new protocol and fresh evaluation.

Missing seal, roster, path guard, full-tier adapter or baseline reproduction means
NOT YET, not evidence against the scientific idea. If execution reaches the cap,
report partial work without extrapolating P. Report actual effective widths and
input-centre/end coverage failures. No fenced-light experiment, frozen edit,
new-host candidate claim, threshold adjustment, or public write is authorized.

## SHA256 locks

Package SHA256: `03072366918d29fa162508e7d111d98ab53a18f4a4e69a3c030ae2a063a4adbb`

| Private artifact | SHA256 |
|---|---|
| T156-trials.json | `1291781e507b9aca87831ce8779746d57de89503fbbba92bc135ad49c9906b06` |
| hosts.json | `1f03d4519dd71405029743491e790548e16095b51cfebafae18861ec721849e7` |
| identity-sample.json | `9b6a919b2d1a1e37326d6366d3ebdf6255742f7460985b61e2a9ac613305f7db` |
| planets-trials.json | `4e3daa68f4cb59eb3126ff3bc8b010ec411238c87686d892f70fddf560d48dea` |
| short-trial-plan.json | `ea25e5b115269b016780b7d3d966d9cccaea9c731d84bff80e6bea64958570cd` |
| visits.json | `a7a3d3e0df2cbdf1eadb0268a65b58ea12787e7316dae23f3200a9f2d4e3de31` |

| Original input | SHA256 |
|---|---|
| data/astra/003/design.json | `31167df2f628ffbe117cb8ee53d91321cee44d62b9e9ee3f9a517dc57aa01f20` |
| data/astra/006/planet-design.json | `5d9417f9c02de5fe9a77dcbc73af242a0a676fb47755e5cfd13b73f5b4035552` |
| data/astra/044/pilot-roster-provenance.json | `a01393d71df53be6ef2d2497baa67db08a8083c4c6fc9cb8e82c53afea6f013a` |
| data/astra/044/pilot-roster.csv | `767dd4375594c0551b9fde758f87b8f76333f391260fb196bf36393682c7e053` |

| Frozen pipeline file | SHA256 |
|---|---|
| audit_all.py | `4baa8815c98524b710963c129c86902432acae80c4fa18dfce2b22a87d87ec51` |
| audit_paths.py | `3a99eb61c7c4997402d6998b5317db6713182540b3dbbed5ebe7a548e54e6278` |
| common_time.py | `e3486163802a6fdcd2da7cfece9b05a932b57a0ae6e80012d0daa25e17d6e9ab` |
| dataset.py | `c25092709ea0d2474ea87badf9a42cc41679a340fdd2c2c0223608ea48d9c9b5` |
| detect_v2.py | `266b1ae18ec5d7d61cfe06e3bccd099111e8bed3faf2642a56bbbc8e2525088d` |
| petrova_mask.py | `6607d67442768b934cab6256feeb5b06fa803da6f14fa9be9f4293e5b777571e` |
| sap_twin.py | `094aa68179ac3c3424f04ba71ca88ab5cd71d36c3db9e04d8aaf2e64e4d7be3f` |
| stage2_search.py | `40b1b29fb86a05d1cfb923aa5d7308737f589bea9760624a31dd06d76a3bcf61` |
| stage3.py | `a701fc5aff46b6c250c507b1f76f50ee5610055091df11d314e7f288e10ab31d` |
| stage3_core.py | `8cc9664882c84f7aa7b57c72424876b26b9c45100384679b207aaf3f4b16f002` |
| stage3_report.py | `97818f14ac66bcb90dfe66830cfe5f3e12675dbfa0548e18597494e28447c098` |
| vopts.py | `91e3731be757c50c9c5ad763e65064955c8a67360c4cd190cbc1e62ff771ab16` |
