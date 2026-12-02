# 040 P gains (Codex, GPT-6 Astra high, 2 Dec 2026, 20:52 Kuwait)

**Plain verdict: found something. The allowed choosing-bench recounts agree, but the reproduction gate is incomplete. D2 is misnamed as a notch, and its quoted planet gain requires a draw the brief forbids. PARTIAL, stopped before designing or stacking.**

**Branch:** `astra/040-p-gains`, unchanged. No git writes, commits, pushes or branch switches. Runtime model and effort verified from this session's own metadata, matching the brief. Tree node **1**, filter improvement.

## Findings

1. **CONFIRMED: B, C3 and X1 reproduce on the choosing bench.** My new program independently joins the original 006 injection journals to host radii and archived trial outcomes. It recovers the fixed sample of 1,098 observed draws, including 968 possible planets on 453 hosts. Every tested P estimate is within the brief's 0.2-point tolerance. This verifies aggregate scoring from saved outcomes, not the underlying detector or tier assignments.
2. **CONFIRMED: the D2 ledger label is wrong.** `research/stage3/POINTS-LEDGER.md` calls D2 a notch at threshold 6. `research/astra/scripts/033_prepare.py:42` removes the notch import and detector installation. `033_generate.py:33` and `033_planet_generate.py:30` wrap the existing `Prod.events` threshold instead. `research/stage3/d2/D2-RESULT-2026-11-30.md` describes B plus the depth cap and lower threshold. D2 is the original box detector at 6 with the cap. The notch N1 is the separate 030 experiment. Treating them as the same change would test the wrong candidate.
3. **NOT TESTED: D2's quoted fresh planet gain.** The ledger's +2.78 points, historical 95% +1.49 to +4.11, belongs to `fresh_new`, generated with seed `2026112401` in `033_draws.py`. It is not a choosing-bench gain. The cited 033 run stores choosing-background outputs, baseline choosing-planet outcomes, and candidate planet outcomes on new draws. I did not open those new-draw outputs. C3's historical fresh +1.56 and X1's historical fresh +3.94 also remain unrecounted here; their choosing rows below are explicitly different measurements.
4. **CONFIRMED: D2's allowed background counts reproduce.** At threshold 6 with the cap: 140 real and 76 upside-down. Its threshold-7 cap-off reference reproduces 174 and 79. The historical new-event count also reproduces, 45 real and 27 upside-down, once its own matching definition is used.
5. **CONFIRMED: historical new-event definitions differ.** X11 matches within the same product; `033_summary.py:61` does not require the product to match. Both use the same duration-dependent time tolerance. My initial common, product-aware matching counted 29 new D2 upside-down events; reproducing 033's definition gives 27. This is a definition difference, not a changed detector result. A combined candidate needs one definition written in advance. No prior verdict is changed.

## Measurement rows for the points ledger

All rows below are **CONFIRMED as aggregate recounts**. Values in brackets are my 95% whole-star bootstrap ranges. Gains are percentage points against the same choosing B. Original sample sizes and observed event totals are exact censuses of the saved files, not uncertain estimates of those files' contents.

| Measurement | P, 95% range | Paired gain, 95% range | Real alarms, 95% range | Upside-down alarms, 95% range |
|---|---|---|---|---|
| Choosing B, adopted scoring layers | 48.404 [43.885, 52.774] | 0 [0, 0] | 174 [129, 226] | 79 [54, 110] |
| Choosing C3, cap + ramp and gap-edge release | 51.066 [46.433, 55.535] | +2.662 [+1.663, +3.756] | 173 [123, 233] | 73 [48, 104] |
| Choosing X1, cap + R2 + M2 | 52.486 [47.913, 56.751] | +4.081 [+2.757, +5.546] | 172 [124, 231] | 66 [42, 98] |
| D2 box at 6, background only | NOT TESTED | NOT TESTED | 140 [97, 195] | 76 [51, 107] |
| D2 cap-off box at 7, background reference | NOT TESTED | NOT TESTED | 174 [129, 226] | 79 [54, 110] |

The B label means the archived adopted scoring set used by these studies. Reproducing its numbers does not establish that these are the output of an unmodified frozen 1.0.0 executable.

| Candidate | New real, 95% range | New upside-down, 95% range | Rule-3 excess, 95% range |
|---|---|---|---|
| C3 | 49 [32, 68] | 20 [11, 31] | +3.0 [-26.3, +31.0] |
| X1 | 57 [36, 82] | 13 [6, 21] | +27.1 [-1.4, +55.3] |
| D2, historical product-independent match | 45 [27, 65] | 27 [17, 38] | -17.1 [-48.4, +13.6] |

The approved alarm and new-event rules use the observed counts, not these uncertainty ranges. In particular, X1 still exceeds the allowed excess of 5; an interval reaching below 5 does not rescue it.

## Method and checks actually performed

Program: `research/astra/scripts/040_recount.py`. One command:

```powershell
& D:/second-sun/.venv/Scripts/python.exe -B research/astra/scripts/040_recount.py
```

Outputs: `data/astra/040/recount.json` and the captured `recount.log`. JSON includes source hashes, bin counts for both arms, intervals, all checks and `brief_gate_passed: false`.

P is the average of the five period-bin recovery fractions, not the pooled fraction. Whole-star resampling keeps every planted planet on the same host together, because they share the same light and are not independent observations. I used 5,000 resamples of the possible-planet hosts for P, paired across configurations and arms. Alarm ranges resample all 704 design hosts, retaining zero-event hosts. Resampling seed 40 is solely for numerical uncertainty estimation, not a generated planet bench.

Runtime checks passed: original draw-to-outcome joins; unique trial keys; paired host and bin identities; possible-planet denominator; design-only membership; unchanged saved identity markers; C3's B outcomes agree with the independent baseline archive on both arms; the three choosing P rows and background totals; D2's baseline, candidate and new-event counts. Four small verification checks ran: unequal-bin weighting, rejected wrong-host pairing, rejected fresh-file access before reading, and a zero-change interval. These are producer checks, not independent review of this new program.

Static close-out checks: the new script parses; both new files have no en/em dashes or trailing whitespace; tracked `git diff --check` is clean. Saved results contain passing recount checks, an incomplete brief gate, and no fresh/T156 input paths in their provenance. Read-only status shows only the usage log, new report and new recount script as task changes, plus the pre-existing runner lock. No tracked frozen file is changed.

## What I did NOT check

- No raw-light replay or independent reconstruction of event-level tier decisions. Saved flags remain an input assumption.
- No fresh planet outcomes, either prohibited December seed, or any other non-choosing planet draw. Reading the supplied historical reports and source code did not grant access to their fresh trial files.
- No new combinations, leftover-eclipse rule, new small-gain hunt, final combined candidate or confirmation run. Steps 2 to 5 remain NOT TESTED.
- No T156 or known-system replay, new fairness verdict, brightness/product/era split, pixel review or event-cause classification. Period-bin hit counts and both-arm totals are saved only as recount diagnostics.
- No frozen-file execution or modification, fenced light, downloads, outside-service actions, or publication. No full fence-check tool or independent review was run.

## STOP SIGNS hit

Brief 040 step 1 says: **"Any row you cannot reproduce within 0.2 points: stop and report."** Its hard rule also bars **"any seed not on the choosing bench."** The fresh D2 row cannot be fully reproduced under that restriction. This is an incomplete gate, not a measured disagreement exceeding 0.2 points.

Separately, silently substituting a box detector for the requested "D2 notch" would change Claude's named technical direction. AGENTS section 1 requires the discrepancy to be reported rather than silently fixed. No candidate was selected.

No path or fence slip identified. Read-only git status emitted an access-denied warning for Git's default global ignore location; I did not open or change that file. The existing runner lock and logs were preserved. All machine outputs from this work are under `data/astra/040/`.

## QUEUE PROPOSALS

**FIX, node 1:** correct the D2 name in the points ledger and brief, identify the intended detector, and label every gain with its choosing or historical-fresh population. Specify the combined candidate's event-matching definition before a run. Claude files this; shared ledger and queues were not edited.

## IDEAS

None added. The existing brief already contains the remaining authorized research directions, behind the reproduction gate.

## Disagreements with Claude

The D2-as-notch label contradicts the runnable generator, as detailed above. No disagreement with the historical D2 failure or the approved small-step rule. Neither verdict was reinterpreted.

## Questions for Ahmed

None needed now. Claude can clarify the intended detector and revise the reproduction scope in a follow-up brief; any change to Ahmed's seed-access restriction needs his authority.

## Usage

Predicted after initial reads: 40 five-hour points and 7 weekly points. First observed meter: 19% five-hour / 4% weekly. At close-out: 39% / 7%, an account-wide rounded increase of 20 / 3; earlier initial reads and final bookkeeping are excluded. Actual/predicted weekly increase is approximately 0.43. Weekly cap remains 50%, not reached. Lesson: verify detector identity and the authorized draw population before planning a stack. The usage row is in `research/astra/USAGE.md`.

## Wants more usage

No cap increase requested. The stop is a specification and reproduction-gate issue, not exhaustion of the usage allowance. Remaining design/run cost has not been sized because the intended detector is unresolved.

Next: Claude should issue one corrected 040 continuation brief resolving the detector, historical-recount permission and matching definition, so the existing recount can gate the stack. Estimated cost: under 1 weekly point for that clarification, not measured; Claude owns it, with Ahmed needed only if the seed restriction changes.
