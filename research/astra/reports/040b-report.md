# 040b continuation checkpoint (GPT-6 Astra high, 2 Dec 2026)

**Plain verdict: PARTIAL. The reproduction gate passes; no combined candidate is established.**
**Branch:** `astra/040b-p-gains`. No Git writes or commits by Codex.
**Tree:** node 1, with release work under node 1.6.

## Findings

1. **CONFIRMED, saved-outcome recount:** B and the choosing C3/X1 rows reproduce, and all three authorized historical-fresh gains reproduce within 0.2 percentage points. This resolves the 040 reproduction stop. Historical verdicts stand. Fresh outcomes were used for reproduction only.

| Historical fresh row | Possible planets | B P, 95% | Candidate P, 95% | Paired gain, 95% |
|---|---:|---|---|---|
| C3 | 941 | 52.182 [47.326, 56.822] | 53.741 [48.963, 58.383] | +1.559 [+0.783, +2.445] |
| X1 | 941 | 52.182 [47.326, 56.822] | 56.123 [51.548, 60.489] | +3.941 [+2.111, +6.114] |
| D2 | 971 | 50.755 [46.166, 55.114] | 53.532 [48.998, 57.721] | +2.777 [+1.486, +4.074] |

2. **CONFIRMED:** using the fixed product-independent event match for every candidate leaves the reproduced background totals and new-event counts unchanged. X1 still fails the observed new-event excess limit of 5. Intervals are uncertainty descriptions, not substitutes for the count-based pass rules.

| Configuration | Real alarms, 95% | Upside-down alarms, 95% | New real, 95% | New upside-down, 95% | Excess, 95% |
|---|---|---|---|---|---|
| BASELINE | 174 [129, 227] | 79 [54, 108] | 0 [0, 0] | 0 [0, 0] | +0.0 [+0.0, +0.0] |
| C3 | 173 [125, 233] | 73 [48, 104] | 49 [32, 68] | 20 [11, 31] | +3.0 [-26.1, +31.3] |
| X1 | 172 [123, 231] | 66 [41, 97] | 57 [36, 81] | 13 [6, 21] | +27.1 [-0.5, +57.6] |
| D2 | 140 [96, 195] | 76 [50, 106] | 45 [27, 65] | 27 [17, 38] | -17.1 [-48.5, +13.6] |

3. **NOT TESTED to completion at this checkpoint:** step 2 combined planet gains. A one-worker saved-background rescore was launched for all eight subsets of ramp, gap-edge and eclipse-overlap releases, each with D2's cap, at box thresholds 7 and 6. It also records uncapped controls. It must reproduce exact accepted event payloads for the unchanged and cap columns before its completion markers are valid. This is alarm pricing only. D2 uses its four-source cap; C3 historically used header radii, so the threshold-7 combinations here are not automatically identical to historical C3.

## Method and checks actually performed

- `040b_recount.py` ran successfully. It builds on `040_recount.py` without editing it, redirects its outputs to 040b, independently joins fresh outcomes to the original draw records, and applies the possible-depth definition from the header radius table. No pipeline is imported by either recount.
- P gives equal weight to the five period bins. Whole-host resampling keeps correlated planets on one host together and pairs both arms/configurations. There are 5,000 numerical resamples using seed 40, not new planet draws. Alarm intervals resample all 704 design hosts including hosts with zero events.
- Draw keys, host/bin pairing, design membership, possible denominators, saved identity markers and baseline equality were checked. Synthetic product-only matches, wrong-arm and distant-time mutations, and an unauthorized outcome path rejection passed. Inherited 040 checks also passed.
- `040b_checks.py` ran successfully: all eight synthetic release subsets, both-arm hard holds, cap enforcement, known-event protection, dump protection, and a deliberately broken known-event protection control. These are producer tests, not independent review.
- Initial syntax checks parsed the recount, background worker and supervisor. Final static checks parsed all five 040b Python scripts; all six new script/report files passed dash and trailing-space checks.

## Reproduce and resume

Use `D:/second-sun/.venv/Scripts/python.exe -I -B` followed by the named script. All scripts live in `research/astra/scripts/`.

- `040b_recount.py`: fresh and choosing recount; primary evidence `data/astra/040b/recount-040b.json`, log `recount-040b.log`. The inherited `recount.json` retains 040's incomplete historical gate; use `recount-040b.json` for the corrected gate.
- `040b_checks.py`: synthetic release checks.
- `040b_run_background.py`: supervisor already launched, PID 3896. Do not start a second copy. It writes `progress.json`, worker logs and terminal identity markers under 040b. Its conservative unmeasured finish estimate is 15 minutes after launch, about 21:19 Kuwait. The process launch followed a clock reading at 21:04 and a Python-process count of 2; one worker, two threads.
- After supervisor status is `complete`, `040b_background_summary.py` produces counts, whole-star ranges and observed alarm/new-event gates. On failure, inspect the failed worker log before proceeding. Do not infer planet gains from the background table.

No healthy-job logs were read. One bounded blocking status wait returned without a terminal message, followed by a bounded process wait at handoff. The final bounded process wait returned: supervisor still running; no logs inspected. Background results remain unverified at handoff.

## What I did NOT check

- Steps 3 and 4: no leftover-eclipse rule, new small-gain design or priced gain hunt.
- Step 5: no combined candidate chosen, no expected combined gain asserted, no confirmation run.
- No new planet draws, unused December seeds, raw-light replay, fenced light, T156 rerun, known-system rerun, pixel review or new event-cause classification.
- No brightness/product/era fairness remeasurement. Both-arm and period-bin recount diagnostics are in the JSON; they do not establish all fairness gates for a new stack.
- No full fence-check execution or independent review. Hashes record byte provenance, not semantic correctness.
- No frozen code edits, downloads, outside-service actions, Git writes or publication. The runner lock was preserved. Read-only Git status showed only the usage row, this report, five new scripts and the pre-existing lock. Tracked whitespace checks passed; Git emitted a permission warning for its default global ignore path, which was not opened or changed.

## STOP SIGNS hit

No scientific reproduction stop remains. At 21:06 Kuwait the observed meter was 78% five-hour and 13% weekly. AGENTS section 7 requires stopping near 80% five-hour. Work is saved for continuation; the 50% weekly cap was not raised. This is a usage checkpoint, not completion of the brief.

## QUEUE PROPOSALS

None yet. The current brief already authorizes the unfinished node 1 work.

## IDEAS

None added.

## Disagreements with Claude

None newly established. Corrected D2 identity and matching definition were followed.

## Questions for Ahmed

None. Continuation uses the same authorization and weekly ceiling.

## Usage

Predicted before analysis: 25 five-hour / 5 weekly points for reproduction and bounded preparation, with full replay cost unspecified. First observed during instruction reads: 53% / 9%. Latest before handoff: 78% / 13%, rounded account-wide increases of 25 / 4; initial reads and final bookkeeping excluded. Model and effort were verified from this session metadata. Lesson: separate cheap background stack rejection from expensive combined injection replays, and preserve the gate before starting either.

## Wants more usage

No increase above the 50% weekly cap requested. After the five-hour reset, finishing choosing-only stack scoring, one leftover-eclipse rule, at most three small-gain ideas and a single proposed candidate is estimated at 5 to 10 additional weekly points, UNCERTAIN and unmeasured. Reassess before a long replay; the current background run can continue without model polling.

Next: Claude or the runner should resume this same brief after the five-hour reset, starting from the terminal background result, to finish steps 2 to 5; estimated additional usage 5 to 10 weekly points, within the existing ceiling.
