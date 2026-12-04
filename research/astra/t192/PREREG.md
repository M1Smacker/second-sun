# 044 short dips lane: pre-score protocol, node 1.3

Status: PREPARATION ONLY, NOT SEALED. The runner must commit this protocol and
the completed input manifest before any science score is read. No Git write is
authorized for Codex. A commit of this incomplete preparation alone does not
authorize a run. The missing roster and baseline identity below remain gates.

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
Expected counts from Claude's audit are 582 new and 114 previously used hosts;
these are NOT independently verified membership counts. The exact roster is not
available in the authorized checkout. Before sealing, stage a provenance-backed
pilot roster under data/astra/044/, verify its agreement with the two pilot lock
artifacts named in the audit, and record the actual two counts and roster hashes
in the completed manifest. Missing membership is a hard launch failure.
Do not substitute an arbitrary 114-host draw or pretend all 696 hosts are new.

Use all authorized visits of selected hosts, without a score-based selection or
post-hoc sample expansion. Report missing products, files, clocks and ephemerides
as exclusions, not clean nondetections. Preregister a metadata manifest of exact
visits before opening their light. The existing physical-fence guard, FITS identity
and clock checks remain mandatory; the metadata count script is not that guard.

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
