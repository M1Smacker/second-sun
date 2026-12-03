# 041b: T190 gate and Kepler-47 forecast, AS-041b

Codex, runtime model and effort unverified; brief specifies neither.
3 Dec 2026, Kuwait. Branch: `astra/041b-t190-t184`.

**Part A: NOT CLEAR. Real-light gate NOT TESTED.** Eight synthetic contract
check groups passed and three wrong-code variants were rejected. No measured
recovery, alarm or clean-exposure result exists for the 20 drawn stars.

**Part B: timing CONFIRMED for all 5 A-star windows and 5 B-star diagnostics.**
Maximum difference from Donnie is 19.87 seconds. The integration to BTJD 4900
completed. Chip geometry is NOT independently checked, so the full T184 freeze
remains incomplete. No probability claim is made.

## Scope, authority and seal

The current chat forbids every Git write and delegates committing to the runner.
041b Part A requires the preregistration AND a fitter/runner addendum to be
committed before opening light. The earlier preregistration is now committed
in `6ee7e06f15e4000b022096df483eb535cffa7ca9`, merged by current HEAD
`6030be20` (read-only Git checks). It explicitly says the fitter, split manifest,
injection runner and separate guards experiment are not implemented. That commit
is therefore NOT the executable experiment seal demanded by 041b. No new
commit was made and no light was opened. A runner commit after completion cannot
retroactively seal an experiment that ran earlier.

CONFIRMED, node 1.7: the synthetic lookup still passes eight contract groups and
rejects three mutations. Evidence: `data/astra/041b/secondary_fixtures.json`.
This exercises isolated mask functions and epoch records, not an eclipse finder
or full detector. The original 20-star draw is retained without substitutions;
its SHA256 is independently checked against
`383504f8f7f527058b42edfee55680ccbd3a3bd1b46e4b0a1226710021d6fccf`.
Missing later visits must remain no-validated-clock cases with the 0.5 fallback;
no visit sufficiency or coverage measurement was performed here.

## Forecast method and error margin, node 1.3

041b explicitly accepts 041's historical residuals as sufficiently small against
the T184 engineering tolerances. The old 0.05-day failed gate remains recorded in
041; this is an authorized continuation, not a silent change of that result.

`041b_kepler47.py` copies the table parser and Newtonian integrator from 041,
with outputs redirected to 041b. It integrates the same five-body initial state
to BTJD 4900, using IAS15 and 0.025-day sampling of projected-separation minima,
finite planet radii, and the historically matched positive-z observer. It does
not import the pipeline, change frozen code, tune the orbit, or read photometry.

For each planet, fit signed historical residual (model minus paper) as a straight
line versus years from its last table transit. Let a be the fitted final residual,
b its slope in days/year, q the maximum absolute residual about that fitted line,
and H the maximum historical absolute residual. The descriptive model margin
at future time t is max(H, abs(a + b * years_after_last) + q). Add this to the
original +/-1-day b or +/-2-day c tolerance, retaining Donnie's nominal centre.
This uses a historical floor and the full observed scatter, rather than claiming
the fitted trend alone bounds future error. No bias correction is applied.
For B-star diagnostics the A-star margin is only a proxy: it was not validated
on B-star timing residuals or grazing-transit geometry.

These windows are engineering tolerances, NOT probability bounds. A single
best-fit orbit and an extrapolated residual line do not propagate the joint
posterior or guarantee transit existence. GR and light travel time are omitted.
The paper states, "we have included the GR correction in the ODEs", and describes
light-travel correction before transit timing in section V.1.
[Orosz et al. 2019](https://arxiv.org/html/1904.07255v1).

## Numerical findings

CONFIRMED calculation, node 1.3: 87 historical rows still have unique matches.
The earlier fine-step historical times reproduce to less than 0.000001 day.
Relative Newtonian energy drift through BTJD 4900 is 7.77e-16.
These are runtime checks of this model, not validation of the omitted physics.

| Planet | Rows | Median absolute residual (d) | Maximum (d) | Signed trend (d/year) | Max scatter about line (d) |
|---|---:|---:|---:|---:|---:|
| b | 61 | 0.004783 | 0.020502 | +0.00004066 | 0.013539 |
| d | 16 | 0.002279 | 0.035400 | +0.00112448 | 0.028456 |
| c | 10 | 0.061031 | 0.208254 | +0.01095720 | 0.089246 |

For 2019 to 2026, b's fitted drift is nearly flat, about 3.5 seconds/year;
d drifts about 1.62 minutes/year and c about 15.78 minutes/year. These are
descriptive slopes, not significance claims. First/last actual residuals are
0.004260/0.020502 d for b, 0.000284/0.001379 d for d and
0.028685/0.208254 d for c. Actual residuals do not grow monotonically; transit
geometry leaves substantial scatter around the straight line.

CONFIRMED timing-only comparisons follow. All centres are BTJD, modeled in the
paper's dynamical convention with GR/LTT omitted. Published-system forecast
times are included as explicitly requested; no private search events are listed.
Half-widths are rounded UP for use. They include the original tolerance plus
the trend-based model margin, and remain centered on Donnie's nominal time.

| Sector | Planet/star | Nominal | New model | Model minus nominal (s) | Status | Proposed centre window (d) |
|---|---|---:|---:|---:|---|---|
| 119 | b/A | 4593.78822 | 4593.78823 | +0.50 | CONFIRMED | 4593.78822 +/- (1 + 0.021) |
| 119 | c/A | 4600.39706 | 4600.39711 | +4.01 | CONFIRMED | 4600.39706 +/- (2 + 0.218) |
| 121 | b/A | 4642.89824 | 4642.89825 | +0.77 | CONFIRMED | 4642.89824 +/- (1 + 0.021) |
| 126 | b/A | 4786.21538 | 4786.21541 | +2.92 | CONFIRMED | 4786.21538 +/- (1 + 0.021) |
| 127 | b/A | 4834.41916 | 4834.41904 | -10.69 | CONFIRMED | 4834.41916 +/- (1 + 0.021) |
| 119 | c/B | 4597.80653 | 4597.80653 | +0.36 | CONFIRMED | 4597.80653 +/- (2 + 0.218) |
| 119 | c/B | 4598.82235 | 4598.82258 | +19.87 | CONFIRMED | 4598.82235 +/- (2 + 0.218) |
| 119 | c/B | 4602.68680 | 4602.68687 | +6.42 | CONFIRMED | 4602.68680 +/- (2 + 0.218) |
| 126 | b/B | 4787.94342 | 4787.94343 | +1.07 | CONFIRMED | 4787.94342 +/- (1 + 0.021) |
| 127 | b/B | 4834.30227 | 4834.30234 | +5.89 | CONFIRMED | 4834.30227 +/- (1 + 0.021) |

The unrounded margins are 0.020523 to 0.020550 d for these b events and
0.217212 to 0.217358 d for these c events. The B margins are unvalidated proxies.
The S127 b/B event has impact parameter 1.06634, measured in secondary-star
radii: it transits only because the finite planet radius is included. Its
existence is especially sensitive to geometry. The S127 b/A centre is only
about 0.081 d before the schedule's approximate end, so even the nominal transit
may be clipped and its full uncertainty envelope extends beyond the sector.

## Complete calendar inventory for S119 to S127

CONFIRMED within this model: 8 A-star and 7 B-star transits fall between the
published calendar boundaries. Five A and five B entries are in the comparison
table above; the remaining five are listed below. No model transit occurs in
S120 or S123. Integration continues past S127 to BTJD 4900, with 17 total model
events from BTJD 4589 to 4900, of which 15 fall in S119 to S127.

| Sector | All A centres, planet | All B centres, planet | Chip interpretation |
|---|---|---|---|
| 119 | 4593.78823 b; 4600.39711 c | 4597.80653 c; 4598.82258 c; 4602.68687 c | Donnie reports on chip |
| 120 | none | none | Donnie reports on chip; model blank only |
| 121 | 4642.89825 b | none | Donnie reports on chip |
| 122 | 4689.96469 b | 4691.65965 b | NOT ON CHIP per Donnie, not independently verified |
| 123 | none | none | No model transit |
| 124 | 4738.89904 b | none | NOT ON CHIP per Donnie, not independently verified |
| 125 | 4762.94009 d | 4760.69027 d | NOT ON CHIP per Donnie, not independently verified |
| 126 | 4786.21541 b | 4787.94343 b | Donnie reports on chip |
| 127 | 4834.41904 b | 4834.30234 b | Donnie reports on chip; sector edge limitation |

UNCERTAIN chip dispositions: source is `research/DONNIE-AUDIT-7-2026-12-03.md`
section 5, which reports no S122 to S125 hit and says it used current attitudes.
This timing calculation does not independently establish NOT ON CHIP. Do not
promote these extra calendar events into T184 test windows without that check.

## Verification and reproduction

`041b_verify.py` recomputes all three slopes with centered sums, independently
of NumPy's polynomial fit; all agree within 1e-12 d/year. It checks unique
forecast/window matches, full calendar inventory accounting, the unchanged draw
hash, two source AST parses, the eight mask fixture groups and three mutations.
A deliberate 2000-day time-origin error is rejected by the window comparison.
These checks ran successfully. Future-step convergence was not rerun; historical
convergence is inherited from 041 and the new full integration reproduces its
historical times exactly (maximum difference 0.0 d). Donnie's separately implemented orbit supplies the future
timing cross-check, but shares the same published initial conditions.

Provenance SHA256 values:

- Orbit script: `35906f4711fb5721b7e47055968954a8510773b43338bc76942af79ed7f33019`.
- Source paper: `13d3ab02cbbe5f56497f5a3d752774402928dcf74659d087147cd9bd2f32b4de`.
- Forecast JSON: `5dc97138682f50c1c99a763423b7c9327cc5057cfd3a3fd4aaf08e7d48843c25`.

Hashes identify bytes only. They are not proof of semantic correctness or safety.
The legacy score's 0.05-day padded historical span contains only nine c events,
as explained in 041; all ten historical c rows still have distinct matches.
No missing c event is inferred from that narrow legacy counting span.

Run with `D:\second-sun\.venv\Scripts\python.exe -B`:
`research/astra/scripts/041b_kepler47.py`, then
`research/astra/scripts/041b_verify.py`. The schedule snapshot already exists;
`--prepare` is for a fresh, empty snapshot folder and deliberately refuses to
overwrite it. Full private outputs: `kepler47.json`, `verification.json`,
`secondary_fixtures.json`, `schedule.json`, `progress.json` and forecast logs,
all under `data/astra/041b/`. Reproduction writes only in that folder.

## Work log and limits

### Resume verification, 3 Dec 2026, 23:08 Kuwait

CONFIRMED: read-only Git history still ends at `6030be20`, on the requested
`astra/041b-t190-t184` branch. The saved forecast job already finished successfully;
its progress record is complete, not paused. The orbit script and forecast JSON
still match the SHA256 values above. No integration rerun was needed.

Reran `041b_verify.py` with the project Python and `-B`: exit 0. It rechecked
three residual slopes, ten unique nominal-window matches, the calendar inventory,
the original draw fingerprint, two source AST parses, the wrong-origin control,
eight synthetic mask contract groups and three rejected mutations. Output is
`data/astra/041b/resume_verification.log`; regenerated verification and fixture
JSON files remain in the same directory. This is producer verification of saved
results, not a new independent orbit integration or a real-light gate.

`git diff --check` returned exit 0 for tracked changes; it does not check
untracked files. No Git write, branch switch, new download, photometry read,
package installation or frozen-code change was performed on resumption.
The pre-light executable seal is still missing. The five-hour reset does not
remove that prerequisite, and the shared weekly budget remains unmeasured.
Part A remains NOT CLEAR / NOT TESTED; Part B retains its timing-only findings
and unverified chip geometry. This handoff is PARTIAL, not a completed T190 gate.

- Read AGENTS, RESUME's current block, mailbox README, auditor/mailbox/research
  skills, Tree ACTIVE path, blueprint, relevant standing rules, 041 and 041b
  briefs, 041 report/preregistration/scripts, and the T184 draft and Donnie's
  section 5. Onboarding reports already exist. Some batched instruction output
  was truncated; the relevant brief, preregistration and code were read separately.
- The full paper reading is documented in 041. This continuation reread the
  numerical-method and omitted-physics passages, not the whole paper or figures.
- Four Python processes existed before launch. One worker, process-local
  NUMBA_NUM_THREADS=2, project Python with -B, no installations. Started at
  18:21 Kuwait; expected finish approximately 18:27; actual finish 18:25:14.
  One bounded completion wait, no healthy-log reads or repeated job polling.
  Progress and logs are under 041b; the completed error log is empty.
- Downloaded a 92,657-byte HTML schedule snapshot from
  [HEASARC sector dates](https://heasarc.gsfc.nasa.gov/docs/tess/sector.html)
  to `data/astra/041b/schedule_snapshot/sector.html`; SHA256
  `bf57c2bec2bad332807e776e8b72aa1671818b79fd8ffa3da7fa185d3efa1e9c`.
  Nine sector rows parsed. Dates supply approximate day boundaries, not exact
  barycentric observing start/stop times. No other downloads.
- `tess_stars2px` is absent. No installation attempted. Donnie's earlier chip
  results are cited context, not an independently repeated focal-plane calculation.
  No NOT ON CHIP label will be inferred merely from an absent model transit.
- Producer verification is not independent review. Matching the historical output
  checks reproducibility; energy conservation checks numerics, not missing physics.

## What I did NOT check

Real-light T190 fitter, train/validation/evaluation visits, planted-dip recovery,
native/upside-down alarms, star bootstrap, clean exposure or stage3 guards.
No T156 run, fenced light, new detector run, identity/proper-motion validation,
pixel geometry, actual future coverage, GR/LTT implementation, posterior samples,
book edits, queue edits, pushes or publishing.

## STOP SIGNS hit

T190 needs a complete executable pre-light seal that does not exist. Git writes
are prohibited by the current user instruction. The gate remains closed; the
report does not invent an adoption verdict. Missing tess-point prevents a new
chip verification; no package installation is authorized by project rules.

## QUEUE PROPOSALS

Attach this report to existing T190 (node 1.7) and T184 (node 1.3), no new task.
T190 still needs implementation and a pre-light commit of the fitter and runner.
T184 keeps its separate geometry, identity and freeze prerequisites.

## IDEAS

None outside the requested work.

## Disagreements with Claude

None about accepting the historical approximation for this engineering forecast.
The current no-Git-writes instruction supersedes 041b's permission to commit.

## Questions for Ahmed

None. The unfulfilled prerequisites are identified for Claude's handoff.

## Usage

Predicted additional 6 five-hour / 1 weekly point, shared cap 8 weekly for
041 plus 041b, bounded to 25 additional tool calls after initial reads. Actual
usage and combined remaining budget NOT VERIFIED because no meter is exposed.
The earlier prediction of 7 weekly points is not an actual usage measurement.
Lesson: a forecast can reproduce another implementation closely while sharing
its physical approximations; timing agreement and chip coverage are separate checks.

Resume prediction: 2 five-hour / 0.3 weekly points, bounded to six further tool
calls after instruction reads. Actual usage is unavailable; the user's reset
statement concerns the five-hour window only, not the combined weekly cap.

Next: Claude reviews this partial handoff and resolves the pre-light executable
seal for T190; review cost is unmeasured and this step needs Claude.
