# Recipe K fresh confirmation lock, part 1

Tree node 1.6. Prepared 4 December 2026. Claude's merge is the seal.
This is a proposed confirmation protocol, not an adoption or a filter freeze.
No confirmation seed has been generated, opened or scored in preparing it.

Package SHA256: `13e895f60d0e42992142665dec7999650887b78ec762758ade85276611bde4c8`

## Candidate and reference

One candidate only: K, `V0/cap4 +ramp +gap +eclipse`, index 12 in
`research/astra/scripts/040c_rules.py`. Reference B is index 0, frozen
Petrova 1.0.0 with `c6,p1`, box threshold 7 and tier set {1A, 1B, 1L}.
K uses exactly the existing four-source cap in `033_radii.py` and
`033_policy.depth_cap`, with the current catalogue coverage and matching.
The executable radius constant takes precedence over rounded prose.
No valid radius means no candidate cap. Save radius provenance and every
input radius, selected radius and applied cap privately.

Recompute unchanged tier context and dominated state, then clear ramp and
eclipse-overlap holds. Gap/dump becomes known-interval overlap OR the
literal momentum-dump flag. Keep primary-product selection, C5, step,
orbit lock, phase veto, repeat, mirror and every other hold unchanged.
Both signs use identical logic. No M2, box 6, secondary-phase change,
alternate-product selection, new radius retrieval or fallback candidate.
Source hashes in the package identify the actual definitions.

## Population and order of access

The input package contains the 696 clean design hosts. Before any draw,
repeat direct TIC, release-specific Gaia alias including bridge chains,
3 arcsec scene checks and current quarantine subtraction using the sealed
catalogue, position-only exceptions and scene list. Incomplete metadata
refuses authorization. Exclude both fences and all quarantined/alias hosts.
No historical unused seed, fresh score or confirmation output is opened.
Unseen means new randomized trials on allowed design hosts, not new stars.

No science package may load before this identity check. Before opening each
FITS, assert its campaign, host, filename, resolved path and membership in
the sealed visit list. Never traverse the other Codex worktree. Runtime
outputs, source copies, logs, plots, journals and seeds stay under
`data/astra/045/`. Existing metadata and flags spanning fences are machine
inputs only; do not print their star-level contents. No fenced light enters
the experimental population. Reference momentum-dump input access follows
the existing permitted machine-input harness, never used to tune a setting.

## One seed and fixed draw budget

Only after the merged protocol, input verification, executable source seal
and all pre-seed qualification checks pass, 045b generates one 256-bit seed
with `secrets.token_bytes(32)`. Atomically create `seed.bin` exclusively;
save its SHA256 and the merged commit in a private journal. Existing seed
means resume that same journal or refuse, never generate a replacement.
Derive domain-separated SHA256 substreams for host ordering, orbit/depth,
T156 and inference. For each draw coordinate use SHA256(seed bytes ||
NUL byte || UTF8 JSON array), with compact separators, ASCII escaping,
no NaN and domain label, bin, campaign, decimal TIC string, slot index,
coordinate index in that order. Convert the digest as an unsigned
big-endian integer and divide by 2**256 for a uniform in [0,1).
Inference uses the same construction with label "bootstrap", replicate
index and host-draw index; choose host floor(696*U) in sorted host order.
Keep the seed private; publish its digest only.
Do not derive it from a user-chosen number, clock or known earlier seed.

Freeze five bins: [5,10), [10,14), [14,20), [20,27.4), [27.4,infinity) days.
There are exactly 400 possible-planet slots per bin, 2,000 total.
Host cap is nine slots per host in this population. This was set from the
pre-draw input eligibility count: the longest bin has 46 eligible hosts,
so eight slots would supply only 368 trials, while nine can supply 400.
No seed or recovery result informed this input-only capacity correction.
Order eligible hosts
by SHA256(seed || NUL || UTF8 compact JSON ["hosts",bin,campaign,tic]); ties use
campaign then integer TIC. Cycle this order at most nine times, taking
one slot per host per cycle, stopping at 400 slots. Never borrow across
bins, enlarge the cap, replace a failed slot or stop for significance.

Input eligibility requires finite catalogue binary period and epoch,
at least one listed available visit, and an original possible-planet depth
cap at least 3,000 ppm. With a valid positive original header radius,
this cap is `1e6 * min(1, (0.2009/radius)**2)`; missing original radius
has no cap, exactly as in `040c_planet_summary.load`, and remains eligible.
Use the original choosing membership cap and equality convention from the
sealed planet scorer, without substituting K's four-source radius.
Sources are sealed catalogue/file metadata only. Missing eligibility and
capacity shortfalls remain named attrition slots, not recovered failures.
Report host capacity before drawing. A bin with fewer than 400 slots
cannot claim the planned 2,000 possible draws were achieved.

For each assigned slot use independent uniforms U1,U2,U3 from its
domain-separated stream. Planet period = binary period * 4 * 2**U1;
planet epoch = U2 * planet period, in the same BTJD origin as the sealed
orbit definition. Depth is log-uniform from 3,000 to
min(6,000, original header-radius cap) ppm using U3. Boundary equality is
allowed. Use `033_orbits.Orbit` for the existing circular edge-on geometry,
with all listed eligible sectors. Plant into raw loaded flux before mask,
windows or detrending, with the same truth and changed sectors for B/K.
Both plant signs run. Save truth before processing.

To preserve the requested all-observed diagnostic without silently changing
the official possible population, ALSO retain each slot's unconditioned
parent depth = 3,000 * 2**U3 ppm at the same geometry. Replay that parent
pair on both signs when its depth differs; reuse byte-identical jobs.
These are fixed diagnostic companions, never additional candidates or
substitutes for a failed official slot. Report parent all-observed P
including depths outside the original cap, its possible subset and the
official conditional possible population separately. The parent diagnostic
is the population comparable to the choosing all-observed loss.

No-transit and no-support outcomes remain in the attempted journal.
Official possible P uses observed possible placements, exactly the
choosing definition; unobservable geometry is reported as attrition, with
no refill. Also report an intention-to-test score retaining all attempted
slots as misses. Missing files discovered after seal are a preflight
failure, not permission to select different light.

## Paired arms, attribution and identity

Use one sealed manifest for B and K, both plant signs and both no-plant
background arms. Run all eligible background star-sectors, all products
needed for the unchanged primary/SAP/context rules, not only drawn hosts.
No candidate-specific coverage, event-pool or context selection.

Save immutable event identities before and after tiering: campaign, host,
sector, sign, product, raw-event index, center, duration, measured depth,
flags, context membership, primary status, tier and cap decision. Save
the planted truth, source hashes and per-event match assignments beside
every trial. These details stay private under data, never in the report.

The official product-independent any-match criterion is the existing
040c rule: same campaign, host, sector and arm, center distance at most
0.1 days plus half the longer duration. Also compute independent
maximum-cardinality one-to-one assignment, minimizing total time distance
as tie-break. Never choose the more favorable result.

For every gained catch trace before/after raw and tier identities to an
injected crossing. A nearby accepted before event cannot earn new credit.
A pre-existing sub-tier feature promoted without an injection-induced
event change cannot earn new credit. Ambiguous provenance is unresolved,
not automatic recovery. File both conservative attributed and historical
matching summaries. Attribution or adoption-verdict disagreement withholds
adoption pending independent review, without a tuned rerun.

Preserve the historical reduced-before-context score officially; also
score full own-star plus same neighboring-camera context on both before
and after. Report all changed assignments and context disagreements.

Zero-injection checks run B raw replay versus frozen B on untouched visits
in every available campaign/product/era cell, two distinct hosts per cell,
chosen by lexicographic catalogue ordering before seed. Record empty cells.
K zero injection must equal its own no-plant K result. B and K need not
equal each other because K deliberately changes holds. On each planted
trial, untouched stars must retain their respective no-plant identities.
Any unexplained identity difference stops scoring.

Replay the existing TOI-1338 known-system windows and placebo definition
from the sealed T109 source with both recipes and signs. Preserve missing
windows and report every gain/loss and context. No new known-system
windows or thresholds are selected from the replay. This is a diagnostic
and implementation check, not a new numerical adoption gate.

## T156 raw-time check

Keep the full official T156 depth-duration grid and failed placements,
using the sealed original draw law in `003_design.py`: 2,000 raw attempts,
400 per bin, depth 1,000 * 10**U ppm, duration 3 * 6**V hours,
center uniformly over the selected visit's raw time baseline.
Use the same clean host population and maximum nine T156 attempts per
host, independently of the possible-planet host cap. Select host round
robin as above and a listed visit uniformly within host, before recovery.

Add exactly 400 reference-band raw-time slots, 80 per bin, fixed depth
3,000 ppm and duration 10 hours. Maximum two reference slots per host.
Select hosts by an independent fixed seeded ordering, cycle at most twice,
and select visit uniformly within host, center uniformly in its raw
time baseline. Empty cadence, mask losses, edge failures, window failures
and insufficient support count as misses, equally for B/K. No refill.
This is raw-time efficiency, not recovery conditional on surviving masks.
The official T156 rule-f population remains its reference band,
3,000 to 6,000 ppm and 6 to 12 hours within the complete grid, as in
`033_summary.py`. Retain its original possible-membership convention.
The extra 400 fixed reference-band slots are a separate raw-time check,
reported alongside the grid reference subset; they do not replace or
redefine rule f. Report complete-grid efficiency as well.

## Inference and prewritten decision line

P = 100 times the unweighted average of the five fixed period-bin recovery
fractions. Report denominators, wins, losses, distinct hosts and maximum
host contribution. Resample whole hosts jointly across bins, recipes,
signs and populations, with replacement from all 696 clean hosts,
10,000 replicates. Use percentile 2.5/97.5 endpoints, no normal shortcut.
Drop a replicate only for an empty relevant denominator and report how
many; an empty observed protected slice or undefined interval is NOT
ESTABLISHED. Never treat missing strata as a passing zero.

All SMALL-STEP-RULE items 1 to 7 apply as written:

1. Paired possible P gain, whole-star 95% lower endpoint strictly above 0.
2. Untouched alarms at most 174 real and 79 upside-down. Additionally K
   upside-down alarms must be no more than same-manifest B. Do not scale
   historical limits downward or relax them after exclusions.
3. Observed new real minus 2.3 times observed new upside-down at most 5.
   List EVERY new real privately for an eye check of eclipse leftovers.
   Missing eye adjudication means adoption pending, not passed.
4. T156 rule f: a negative point change is allowed only if its paired
   whole-host 95% interval reaches 0. Positive change passes this gate.
5. Planted dips and bumps move together in every bin, with zero-planet
   identity on untouched stars. Report paired real-minus-flip gain
   intervals per bin, faint slice and all descriptive strata. An interval
   containing 0 alone is not evidence of equivalence. No numerical
   equivalence margin was approved in this brief. Therefore the software
   must never auto-pass fairness from a significance test: independent
   review must establish rule 5, or adoption remains NOT ESTABLISHED.
6. Two keys, independent Codex recount by a separate program, and Ahmed's
   yes before freeze. Producer verification is not independent review.
7. One run for K, no tuning after scoring. A failed run is filed and closed.
   Resume only identical interrupted tasks with verified completion hashes.

Protected recovery slices: each period bin and Tmag >=12. For EACH, the
real planted recovery change's 95% whole-star lower bound must be strictly
above -3 percentage points. An observed loss over 3 points also fails.
Unknown Tmag is reported separately and is never silently called faint.
Protected alarm slices: each era before sector 56, 56 through 93, 94 on;
each product SPOC, TESS-SPOC, QLP and each SAP version separately. In
EVERY slice K upside-down count must be <= B. Unknown product labels
require resolution before adoption. Sparse mixed plant-product/era strata
are descriptive; background alarms belong to their actual product/era.

Report official possible P beside unconditioned-parent all-observed P,
cap-binding/nonbinding/no-cap splits, each radius-source coverage pattern,
no-original-radius membership and all choosing/confirmation denominator
differences. All-observed P is descriptive, NOT an adoption gate. No
general improvement claim across all depths follows from possible P.

The phrase "more planets without more alarms" requires strict T156 point
improvement AND no increase in either paired background alarm arm.
Passing softened rule f alone does not authorize that phrase.

## Seals, execution and cost

Private `data/astra/045/package.json` pins all artifacts; `input-hashes.json`
contains SHA256 of raw allowed FITS bytes, catalogues, radii, flag lists,
manifests, configuration and a conservative source-code superset. These
hashes prove input identity only. Public source paths contain no events.

Exact mandatory part-2 preflight command, from this worktree:

```powershell
& D:\second-sun\.venv\Scripts\python.exe -I -B research/astra/scripts/045_verify.py --merged-ref <FULL_CLAUDE_MERGE_SHA>
```

It requires the merge to be reachable from local main and EXACT protocol
bytes to equal its merged copy. Actual input byte hashes must match.
Committed code text compares after CRLF-to-LF normalization only; this
does not relax the exact protocol or actual-byte input hash checks.
Any input change requires a new reviewed pre-seed seal, never silent repair.

Exact reserved 045b science interface, to be implemented in part 2:

```powershell
& D:\second-sun\.venv\Scripts\python.exe -I -B research/astra/scripts/045b_run.py --merged-ref <FULL_CLAUDE_MERGE_SHA> --workers 2 --output data/astra/045
```

Part 1 does NOT implement this science runner. Before drawing, part 2 must
seal its complete execution sources and configuration by Claude merge,
pin that second commit and verify BOTH seals in the same process, then
pass synthetic rule/provenance/identity mutations and frozen-B runtime
qualification. A missing runner/source seal refuses the draw. Its CLI
must invoke this lock verifier before seed or science access; no bypass.
No source may be added or edited after the seed. This is a preparation
boundary, not permission to write scoring code after seeing outcomes.

Machine estimate is UNCERTAIN: 24 to 72 hours at two workers for paired
backgrounds, 2,000 possible placements plus fixed parent companions,
full T156 and reference slots on both signs, attribution and controls.
Planning range only, no K confirmation timing has been measured. Reserve
up to 96 hours for low host eligibility/product overhead. At most three
workers while Claude's replay is active; default two, NUMBA_NUM_THREADS=2
per worker and BLAS threads one. Set only child-process variables.
Long jobs detach hidden with logs, progress and expected finish written
at launch; follow the no-polling rule. Do not stop others' jobs.

## What the merge approves

Claude reviews the conditional depth draw plus fixed parent diagnostic,
nine-slot host cap, attribution contract, T156 definitions and the
unresolved qualitative fairness gate BEFORE merging. If those do not
implement the intended population, change them before seal, never after
draw. The approved quantitative decision lines above are not weakened.
No result or seed is available to influence that review.
