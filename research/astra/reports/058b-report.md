# weak-plant recovery real vs upside-down arm, CHECK verdict

Codex, runtime model and effort not exposed, 14 Dec 2026 Kuwait. Branch: `astra/058b-weak-check`.

**Plain verdict:** Weak-plant recovery was near zero and asymmetric. The native arm recovered 0 weak events; the upside-down arm recovered 1 stock event and 5 events in the combined two-dip lane on DEV. CHECK recovered none, and both CHECK alarm gates passed.

## Findings

1. **CONFIRMED, fixed shared cut and easy gate:** the strict stock rule was score greater than 13.336121678253685 on both arms. The saved easy trials re-scored at that cut passed 12 of 12, with 6 per arm. The calibration budget was 32 review items from 378 DEV controls. The earlier fixed-cut summary records 76 native control alarms above the cut. Evidence: `data/astra/058/summary.json`, `data/astra/058/weak-check/calibration.json`, `easy-checks.json`, and `research/astra/scripts/058_recount.py`.

2. **CONFIRMED, weak-plant recovery:** there were 846 injected weak events per arm on DEV and 567 per arm on CHECK. On DEV, native recovered 0 stock events and 0 combined-lane events; upside-down recovered 1 stock event and 5 combined-lane events. On CHECK, both arms recovered 0 in both lanes. These are separate stock and combined scores, so do not add them as unique recoveries. Evidence: `DEV-plants.json`, `CHECK-plants.json`, independently summed by `058_recount.py` without importing pipeline code.

3. **CONFIRMED, CHECK alarm verdict:** all 255 CHECK hosts completed. The native arm added 0 hosts, with one-sided 95% upper bound 1.168%, and passed the strict 2% gate. The upside-down arm added 1 host, upper bound 1.847%, and also passed. DEV gates passed with 0 added hosts out of 378 on each arm, upper bound 0.789%. Evidence: `summary.json`; the recount script verifies completion and the saved gate verdicts. The binomial limits assume independent host outcomes.

4. **CONFIRMED, recovery bins:** all five combined-lane upside-down recoveries were on DEV; none were native or on CHECK. By binary period, they were 3 in [5,10) days and 2 in [14,20) days; other period bins had zero. By Tmag, 1 was below 10 and 4 were in [10,12); the [12,14) bin had zero. By product, they were 1 QLP+SPOC, 2 SPOC+TESS-SPOC, and 2 TESS-SPOC. By era, 2 were in the mixed 56-to-93, 94-plus and pre-56 group, and 3 were pre-56. Every native bin was zero. The script also prints every bin, including zero bins.

5. **UNCERTAIN, meaning of the sign difference:** six combined-lane recoveries versus none is a small count and does not identify a cause. This is evidence about the fixed scoped benchmark, not proof that real astronomical dips are preferentially lost.

6. **CONFIRMED, scope and completion:** the run used 633 timed design hosts from the 696-host split, with the 056e clock windows applied to both signs. The runner reported `state=complete`, 255 of 255 CHECK controls processed, and wrote both plant tables and the summary. The 056e controls and easy outputs were read-only inputs. New machine outputs are under `data/astra/058/weak-check/`.

The shared cut is useful because it gives both signs the same minimum score. The combined lane retained its original control-calibrated rule from 056e, as required by that lane's scoring method.

## What I did NOT check

- The full Petrova Tier-1 pipeline, official planet recovery score P, or T156. This is the scoped 047 stock comparison with its two-dip lane, not a production result.
- Manual review, pixel localisation, or whether any individual event is astrophysical.
- The 63 hosts outside the timing-admitted 633, or any fenced light.
- Whether this circular box-train injection mix represents eccentric planets or realistic transit shapes.
- The cause of the shell wrapper's exit code 1. The saved runner status is complete and the log has no traceback, but the wrapper exit code is unresolved.

## STOP SIGNS hit

- The first metadata-only preparation stopped because its resume-block template did not match the saved runner. It opened no light. I corrected the isolated script and reran preparation successfully before the science run.
- PowerShell reported exit code 1 after the full run, alongside Lightkurve quality-mask warnings. `progress.json` says `complete`, all output tables exist, and the log contains no traceback. Treat the saved scientific outputs as complete, while leaving the wrapper exit cause unresolved.
- Fourteen Python processes were present before launch. The run used one foreground worker and two Numba threads. The process command-line inventory was denied by Windows, so I could not establish whose other processes were active.
- No frozen production file was changed. No Git write, commit, push, publish or external action was made.

## QUEUE PROPOSALS

- BUILD, Tree node 1.3, T199: Claude should review the fixed-cut result before deciding whether a follow-up sensitivity design is worthwhile. The weak-plant count is too small to support a cause claim.

## IDEAS

None. Any new plant distribution or threshold needs Claude's review before another run.

## Disagreements with Claude

None.

## Questions for Ahmed

None for this report. The measured result is ready for Claude's review.

## Usage

Predicted 25% of the five-hour bar and 4 weekly points. Actual usage is NOT VERIFIED because the usage panel was not exposed. One foreground worker completed in about 59 minutes. Lesson: re-score a passed gate from saved outputs before opening a long held-out run.

Next: Claude reviews the report and private counts before deciding whether T199 needs another design. Cost: a brief review, no new light run; needs Claude.
