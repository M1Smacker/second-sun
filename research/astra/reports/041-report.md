# 041: T190 preparation and Kepler-47 historical gate, AS-041

Codex, runtime model and effort unverified; brief specifies neither. 3 Dec 2026.
Branch: `astra/041-t190-t184`. No Git writes, commits, pushes or branch switches.

**Part A: NOT CLEAR, real-data gate NOT TESTED.** Selected 20 stars by metadata
and passed synthetic contract checks. The preregistration is incomplete and
uncommitted; this is preparation, not an adoption result.

**Part B: NOT CHECKABLE for freezing T184.** The Newtonian historical check
misses the predeclared 0.05-day maximum residual limit. Median absolute mismatch
is 0.004941 days (7.12 minutes), maximum 0.208254 days (5.00 hours). No 2027 or
2028 forecasts were generated. Do not move or confirm Donnie's windows from this run.

## Findings and evidence

1. **CONFIRMED, node 1.7:** stock `petrova_mask.windows` uses phase 0.5 and the
primary width if secondary information is unusable. An isolated extraction of
the unchanged function rejects the synthetic requirement that phase 0.436 be
masked and phase 0.5 stay open. The lookup contract passes that requirement,
an additional eccentric case, no-secondary fallback, reused-visit rejection,
bad validation time rejection, excessive uncertainty rejection and arm symmetry.
Three deliberately wrong variants are rejected: stock phase fallback, a
flux-dependent arm mask, and bypassing validation. These are synthetic tests of
supplied epoch records, NOT a measured-secondary finder or full detector test.
Script: `research/astra/scripts/041_secondary.py`.

2. **CONFIRMED, node 1.7:** metadata-only selection excludes the explicit deny
entry and seven scene quarantines. There are 696 clean design stars, 248 with
usable primary width but missing usable secondary information, and 20 selected
by the fixed hash rule. Private records: `data/astra/041/secondary_draw.csv`.
SHA256: `383504f8f7f527058b42edfee55680ccbd3a3bd1b46e4b0a1226710021d6fccf`.
No light curves were opened. This is not a fresh physical crossmatch audit.
The draw does not guarantee sufficient early and later visits. No substitutions
are permitted after looking at light.

3. **NOT TESTED, node 1.7:** lost/regained plants, clean phase exposure, native
alarms, upside-down alarms, star bootstrap, and stage3 guard changes. The draft
`041-t190-preregistration.md` fixes the selection and epoch acceptance contract,
but explicitly requires a committed fitter and runner addendum before light is
opened. Stage3 guards remain unchanged and untested separately. No inference
about a gain in real planets or T156 performance follows from these fixtures.

4. **CONFIRMED, node 1.3:** the independent table parser and Newtonian IAS15
integration match 87 historical entries to unique primary-star conjunctions.
The observer is on the positive z side among the two tested z directions.
Projected-separation minima are root-solved, not approximated by an x crossing;
finite planet radii enter the transit criterion. The selected solution fails
the historical tolerance, particularly for the outer planet:

| Planet | Table rows | Median absolute residual, days | Maximum, days |
|---|---:|---:|---:|
| b, inner | 61 | 0.004783 | 0.020502 |
| d, middle | 16 | 0.002279 | 0.035400 |
| c, outer | 10 | 0.061031 | 0.208254 |

The narrow per-planet table span with 0.05-day margins contains 61, 16 and 9
model events respectively. This last count does NOT establish a missing transit:
all ten outer rows have distinct matches, but one falls outside the bounded
time span. Relative Newtonian energy drift is 2.22e-15. Energy conservation
checks numerical behavior, not agreement with the paper's physics.
Evidence: `041_kepler47.py`, `data/astra/041/kepler47.json` and its log.

**CONFIRMED numerical convergence:** halving the sampling step from 0.05 to
0.025 days changes the 87 matched times by at most 1.33405e-8 days, about
0.00115 seconds. The five-hour discrepancy persists. `041_verify.py` also
checks all 35 parsed initial-state/mass values against Claude's literal
transcription without executing his draft, rejects the wrong time-origin
mutation, and confirms no forecast key exists in either output. The opposite
z direction has a maximum historical mismatch of 146.69 days. Three Python
AST parses passed. Evidence: `data/astra/041/verification.json`.

5. **CONFIRMED model difference, UNCERTAIN cause of the residuals:** the paper
includes GR and light-travel corrections; this prototype includes neither.
The original draft also used approximate stellar radii of 0.964 and 0.3506
solar radii; this prototype uses the paper's rounded 0.936 and 0.338 and its
primary/planet radius ratios. It reads all masses and Cartesian states directly
from the source table, preserving inner=b, middle=d, outer=c. No orbit fitting
or tuning against Donnie's future dates was performed.
The source says, "we have included the GR correction in the ODEs".
[Orosz et al. 2019, section 5.1](https://arxiv.org/html/1904.07255v1).
The available `rebound` package imports; `reboundx` is absent. No installation
was attempted. Official documentation says the full first-order correction is
needed for stellar binaries; substituting a single-central-mass approximation
would not validate this calculation.
[REBOUNDx effects](https://reboundx.readthedocs.io/en/latest/effects.html#gr-full).
Neither omission has been isolated numerically as the explanation, and the
importance of light travel time to these residuals is NOT TESTED.

## T184 window disposition

All statuses below mean this check has not licensed the nominal window. They
do not say that the published planets or Donnie's calculation are wrong.

| Draft window | Disposition | New centre |
|---|---|---|
| S119 b/A | NOT CHECKABLE | Not generated |
| S119 c/A | NOT CHECKABLE | Not generated |
| S121 b/A | NOT CHECKABLE | Not generated |
| S126 b/A | NOT CHECKABLE | Not generated |
| S127 b/A | NOT CHECKABLE | Not generated |
| S119 c/B, first diagnostic | NOT CHECKABLE | Not generated |
| S119 c/B, second diagnostic | NOT CHECKABLE | Not generated |
| S119 c/B, third diagnostic | NOT CHECKABLE | Not generated |
| S126 b/B diagnostic | NOT CHECKABLE | Not generated |
| S127 b/B diagnostic | NOT CHECKABLE | Not generated |

There is no complete S119 to S127 event list and no confirmation that S120 is
blank. The explicitly predeclared historical gate stopped extrapolation.

**UNCERTAIN uncertainty growth:** Table 10 errors come from posterior orbit
samples, not numerical integration error. Their variation with transit geometry
means a straight-line extension is not a calibrated 2027/2028 interval. The
current +/-1 day (b) and +/-2 days (c) remain engineering tolerances only.
An honest probability window for either year cannot be supplied from one
best-fit orbit and the historical errors alone. Do not freeze a confidence
claim without propagating the correlated posterior or independently validating
a conservative bound. No posterior samples were acquired.

Independent table recount gives historical formal-error ranges of 1.58 to
6.69 hours for b, 0.35 to 4.96 hours for d, and 0.90 to 6.29 hours for c.
The final listed b and c errors are 6.69 and 6.29 hours. These table values
are more informative than the paper's approximate prose summary of hours;
they are not valid 2027/2028 uncertainty bounds by themselves.

## Reading and work log

- Read AGENTS, current RESUME, mailbox README and skills, standing rules,
  research blueprint, Tree ACTIVE path, brief 041, Donnie 013 section 7 and
  Claude's check, T190 queue entry, relevant mask and guard source, T184 draft,
  and Claude's unrun orbit draft. Brief 001 already has reports.
- Paper reading: local LaTeX scientific text from abstract through summary,
  observing/detrending and transit/eclipsing-time methods, all photodynamical
  subsections, discussion, initial-state and orbital-element tables and their
  epoch notes, future-transit table, supplementary mass/radius table, appendix,
  figure captions and bibliography. Figures themselves were not rendered or
  visually inspected. Some initial command output was truncated; key methods
  and table blocks were reread in smaller chunks. Web abstract and HTML identity
  checked against arXiv 1904.07255v1. This was not an audit of every paper claim.
- Existing source reused through the allowed data link, 188,384 bytes, SHA256
  `13d3ab02cbbe5f56497f5a3d752774402928dcf74659d087147cd9bd2f32b4de`.
  No new downloads. No forbidden checkout or secrets access.
- All Python used the project venv with `-B`; output under `data/astra/041/`.
  Four Python processes existed before the integration; only one numerical
  worker was used. NUMBA_NUM_THREADS=2 is set process-locally in that worker.
- Numerical jobs wrote logs but did not have a `progress.json` or expected
  finish timestamp prepared before launch, contrary to the long-run protocol.
  Both finished normally; no process was killed. Tool wait retrievals were used
  to collect completion, including a second bounded wait for the fine run.
  No healthy numerical log was inspected before completion.
- The first metadata run failed on the quarantine column name, before drawing;
  corrected to the actual `design_tic` field and reran successfully. No fallback
  ignored the quarantine. This was a local preparation bug, not a pipeline bug.
- Final read-only Git status shows only the usage row and the five new 041
  source/report files, plus the pre-existing `.codex_run.lock`, left untouched.
  `git diff --check` passed for the tracked usage change; new files were checked
  separately. No claim of an independent fence-checker review is made.

Reproduce from the worktree, in order, with the project Python executable and
`-B`: `research/astra/scripts/041_secondary.py`,
`research/astra/scripts/041_kepler47.py`,
`research/astra/scripts/041_kepler47.py --historical-fine`, then
`research/astra/scripts/041_verify.py`. The numerical commands take minutes.

## What I did NOT check

No real design flux, fenced flux, injection gate, detector replay, tier replay,
proper-motion recheck, sector schedule, pixel data, full GR model, posterior
propagation or independent human review. No frozen source edits, book changes,
queue edits or publication. The scientific fixture writer is also the tester;
this is producer verification, not independent review.

## STOP SIGNS hit

- Brief A explicitly requires a commit before comparison output. The user's
  newer instruction forbids Git writes and delegates the commit to the runner.
  Prepared files only; no real-data comparison run. The draft is not fully
  executable yet, so committing it alone does not authorize the gate.
- Historical orbital validation failed the chosen strict limit. It was not
  relaxed after seeing residuals. No extrapolation beyond the historical table.
- The standard full-GR extension is missing. AGENTS forbids package installation;
  no install or environment modification was attempted.

## QUEUE PROPOSALS

No new task number. Attach this partial evidence to existing T190 (node 1.7)
and T184/RS-061 (node 1.3). T190 still needs its fitter, split manifests,
injection runner and committed rules. T184 still needs the paper's physics
reproduced before its future windows can be frozen.

## IDEAS

None beyond the requested work.

## Disagreements with Claude

No technical-direction change. The draft's Newtonian approximation is measured
here, not accepted as a reproduction. The five-hour maximum mismatch is a
failure of this check, not proof that the forecast windows are wrong.

## Questions for Ahmed

None. Claude can review the concrete files and arrange the missing prerequisites.

## Usage

Predicted 40 five-hour / 7 weekly points, cap 8 weekly; AS-041. Actual usage
NOT VERIFIED: no usage meter was exposed. No claim that the weekly cap was
measured. Lesson: a numerically stable orbit can still fail model reproduction;
a metadata draw is not a committed, executable preregistration.

Next: Claude reviews this partial handoff to resolve the commit and orbit-model
prerequisites; review cost is unmeasured, and it needs Claude rather than a
further unapproved run.
