# Codex 067 report (copied by Claude 20 Dec 8:25 pm from astra/067-second-key-p17, commit fdb53f90). Claude verdict: excellent; recount and 688 trace CONFIRMED; engine-difference finding CHECKED: same set for 1.6 and 1.7, comparison fair (FIX 156).

﻿**Plain verdict: found something. Frozen hashes pass, but the bench engine is not functionally identical to the frozen engine. Recount confirmed; one loss traced; the other mechanism remains uncertain.**

# 067 second key, Petrova 1.7

Codex GPT-6, effort not independently exposed. Brief specifies no model. 20 Dec 2026, 20:19 Kuwait.
Branch: `astra/067-second-key-p17`. No Git writes or commits. Existing untracked engines and runner lock preserved.

## A. Freeze integrity

CONFIRMED: all 136 listed Python SHA256 hashes match, with zero unlisted Python files. This establishes byte identity with the manifest, not scientific correctness. Reproduction: `D:/second-sun/.venv/Scripts/python.exe -B research/astra/scripts/067_audit.py`. Details: `data/astra/067/audit.json`.

AST comparisons of bench `source/` versus `pinned_p17`, including function bodies and class methods:

| File | Exact AST result | Difference |
| --- | --- | --- |
| common_time.py | PASS | None |
| dataset.py | PASS for functions | No functions; module paths differ, not covered by this comparison |
| periodcheck_l18.py | PASS | None |
| sap_twin.py | PASS | None |
| stage3_report.py | PASS | None |
| vopts.py | PASS for functions | Module constants not covered |
| audit_all.py | FAIL | Paths, window output, Census dispatch |
| audit_paths.py | FAIL | Path in spoc_twin |
| detect_v2.py | FAIL | Docstring only in intersect_windows |
| petrova_mask.py | FAIL | Bench lacks Census catalogue branch |
| stage2_search.py | FAIL | Extra builder-clock mask, plus paths |
| stage3.py | FAIL | add_pdc confirmation algorithm and cache token |
| stage3_core.py | FAIL | Ephem secondary phase source, extra helper, Census widths dispatch |

CONFIRMED: these are not all path-only changes. In particular, frozen `stage3.add_pdc` maximizes finite box scores in a centre neighbourhood, while the bench calls `snr_near`; cache tokens also differ. `Ephem` uses target-table secondary phases in the pin versus catalogue-loaded phases in the bench. The bench launch script sets `ASTRA_059_CLOCK_MASK=0`, disabling its extra mask. Census-specific branches are outside the g2/g3 bench path. No claim that these differences changed the two losses: their effect on the freeze's scientific equivalence is NOT TESTED. Exact diffs are private in `data/astra/067/ast.diff`, alongside the AST JSON.

Runtime tests used copies in `data/astra/067/pin`, with checkout paths redirected here, temporary files and Numba cache under 067, and a Python audit hook refusing writes elsewhere and forbidden science paths. Original frozen files untouched. Reproduction: `D:/second-sun/.venv/Scripts/python.exe -B research/astra/scripts/067_runtime.py`.

All three final processes exited 0. Last lines:

```
ALL 1.7 TESTS PASS
ALL L22 1.6 TESTS PASS
pin: points 7200, deep times 0, dmax 0.0000, product files used 1 segment(s); overlap points from a second product: 0
PASS
```

The L22 test's final label says 1.6 in its source despite running the 1.7 copy. Initial harness attempts were refused by the guard before forbidden reads or outside writes; fixing path redirection and cache placement allowed the final tests to run. These are producer regression tests, not independent proof of the whole filter.

## B. Independent saved bench recount

CONFIRMED by `067_audit.py`, which imports no pipeline:

| Version | Trials | Found | Found with minimum real_holds tier in 1A/1B/1L |
| --- | ---: | ---: | ---: |
| 1.6 | 1,986 | 886 | 521 |
| 1.7 | 1,986 | 886 | 519 |

Every changed trial: g2 trial 688, 1A to 2; g2 trial 1267, 1A to 2. Zero gains. Saved row details stay in 067 data. This recount does not measure background false alarms or rerun injections.

## C. Trial 688

CONFIRMED with a qualification: Claude's proposed L24 to dominated chain is supported, but omits a tier-dependent intermediate label. The eclipse is not unlabelled at the scorer's final rival decision in 1.6: it receives `orbit_lock`.

`067_trace.py` extracts pure functions by AST, loads the allowed star's saved trial and other-sector design groups, and replays repeat membership, tiers and orbit pairing. The selected strongest previously tier-1, non-repeat_p eclipse in the trial sector changes:

| Field | 1.6 | 1.7 |
| --- | --- | --- |
| repeat_p | false | true |
| Tier before orbit pairing | 1A | 2 |
| orbit_lock | true | false |
| Other rival exclusion labels | all false | all false |

Evidence: `data/astra/067/trace688.json`. The restricted SPOC frame has eight events in both versions. Saved scored holds show dominated false to true for both injected arms.

The code explains the apparent contradiction:

1. `stage3_core.orbit_locked:269` admits only tier-1 partners, including the event itself.
2. `stage3_report.apply_v7:63` clears and recomputes orbit_lock. The new repeat_p tier-2 eclipse cannot retain that label.
3. `033_planet_score:20` excludes rivals carrying c5, ecl_overlap, orbit_lock, p1_veto or repeater. It does not exclude repeat_p.
4. `decision:31` and `hold_details:57` compare SNR and separation within a same-star/sector/product pool. They impose no tier filter on the rival. `options:220` builds that pool without a kind filter either.

Thus the stronger eclipse enters the usable rival pool when it loses orbit_lock, and dominates the plant. Tier 2 alone does not disqualify a rival. This is an ordering interaction between two rules, rather than new evidence that the plant resembles an eclipse.

Limitation: the diagnostic replay isolates orbit pairing; it does not rerun full cross-star common-moment, SAP merging and p1-veto calculation. Its result agrees with the stored final plant holds, but is not a full end-to-end counterfactual with L24 disabled.

## D. Trial 1267

CONFIRMED: a private re-evaluation on unplanted source light gives six usable offset windows and of_f 0.5661, of_z 31.826, close to the saved figures in the brief. Each window uses one segment. Five windows are at least 0.76 d from their segment ends; one is only 0.11 d away. Window medians are saved privately. The pooled signal is driven largely by the last three windows, not six consistent dips.

Evidence: `067_offset.py`, private `offset1267.json` and inspected `offset.png`. The panels show substantial variability in several windows and a strong dip in one; two are near flat. This does not support labelling the match a clean repeated secondary eclipse. A segment-edge contribution is possible in one window, but an edge alone does not explain the other depressed windows. No product seam inside a comparison window was found.

UNCERTAIN: whether the remaining variability is astrophysical, instrumental, or mixed. I did not independently identify an eccentric secondary eclipse or establish a gap artefact as the sole cause. Raw product comparisons, quality-bit diagnostics and a stable phase fold would be needed before choosing one explanation. The offset diagnostic uses frozen deep-light preprocessing on original light, not the exact injected trial flux; this limits agreement with saved scores. Private input records and file paths are saved under 067.

## What I did NOT check

No new search, thresholds, filter edits, independent background recount, full injection rerun, scientific publication, or outside service writes. No sealed hunt outputs were opened. No broad claim of functional equivalence or scientific safety. No usage panel available.

## STOP SIGNS hit

Freeze-equivalence premise fails: substantive AST differences were found. Reported without changing Claude's design. The wrapper blocked hard paths during early attempts. No forbidden read or outside data write was permitted by that hook. The physical cause in D remains uncertain; no speculative fix built.

## QUEUE PROPOSALS

Node 1.3, FIX proposal: document and qualify the bench-versus-pin add_pdc and secondary-phase-source differences before treating the bench as a frozen-engine proof. Existing differences, not necessarily newly introduced by 1.7.

Node 1.3, BUILD proposal: exact same-trial L24-off counterfactual for the rival-label interaction, preserving matcher and other flags. Cost: one selected-trial replay and review; decision: whether a dedicated regression is needed. Claude files and authorizes any design change.

## IDEAS

None beyond the proposed verification above. No filter change proposed from the six offset windows.

## Disagreements with Claude

The exact bench-function equivalence claim is rejected by the AST evidence. The lost-plant count is confirmed. The L24 story is supported after adding the orbit_lock intermediate step. A secondary-eclipse explanation for trial 1267 remains unverified.

## Questions for Ahmed

None required for this handoff.

## Usage

Predicted 20% five-hour, at most 3 weekly points. Actual unavailable because the usage panel is inaccessible. No measured budget-compliance claim. Lesson: tier changes can alter exclusion labels, allowing a lower-tier event to become a stronger rival.

Next: Claude reviews the freeze-equivalence differences before using this bench as release evidence; human review, no further Codex usage required for the handoff.

