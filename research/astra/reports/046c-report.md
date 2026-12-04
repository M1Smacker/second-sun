Runtime model and effort are not exposed for verification; brief requests Sol medium.

**Path slip on continuation:** attempted to read a nonexistent skill at `C:/Users/hanzl/.agents/skills/second-sun-auditor/SKILL.md` before reading the correct project-local skill. The read failed; no contents were accessed and nothing was written there.

# 046c AI eye test, node 3.1

Codex, 5 Dec 2026, Kuwait clock checked with Get-Date before finalization.

**Plain verdict:** 1 allocation issue needs review. The authorized input exclusion and G3 qualification are complete; the first draw refused its quotas. No real decks, key or sealed decisions were written. No real answers were scored.

**Branch:** astra/046c-ai-eye-decks, retained throughout. No Git writes by Codex; runner lock left alone. The failed skill-path read is disclosed above.

## Continuation verification, 5 Dec 2026, 1:54 am Kuwait

The prior run left untracked delivery files, not a new commit. Read-only `git log` and status were inspected; the existing report and scripts were preserved. This continuation did not retry assembly or change the attempted seed, allocation implementation, science rules or private qualification pools.

**CONFIRMED, synthetic proposal delivered for protocol review:** `046c_allocator_proposal.py` reserves A and B host slots jointly with integer flow. It accepts an already randomized item order and practice-host exclusions. It does not read real files and is not wired into the assembler. The scarce overlapping-host example first demonstrates greedy failure, then successful joint allocation. The proposed allocator agrees with independent exhaustive subset enumeration on 300 made-up pools, is deterministic, and refuses short or duplicate pools. This supports feasibility correctness on those tests; it does not establish uniform sampling or approval of a changed draw procedure. No real pool was passed to the proposal. Command:

```powershell
& D:/second-sun/.venv/Scripts/python.exe -I -B research/astra/scripts/046c_allocator_proposal.py
```

**CONFIRMED, saved terminal state rechecked:** G2 has 9,804 checked and 8,048 qualified rows, G3 has 727 checked and 727 qualified rows. Both declare complete with strict B reconstruction. SHA256 again confirms G2 byte preservation and the original draw-attempt linkage to the refusal receipt. Two exclusion records remain. Final decks, key, decisions and final draw are absent, and progress remains `draw_refused`. This is integrity verification, not a repeat reconstruction or independent scientific review.

Runtime checks rerun in this continuation: original draw selftest, public answer validator selftest, and scoring core selftest, all using made-up items only, passed their stated cases. The actual final audit, visual preview, real Git seal integration, full-project tests and K execution remain NOT TESTED. The seal simulation was not rerun in this continuation. Prior findings below describe checks from the preceding run.

## Findings

1. **CONFIRMED: both excluded files are also K inputs.** Both are available QLP entries in K's sealed `data/astra/045/visits.json`. `045c_runtime.Runtime.passes`, used by `045g_runtime`, checks every available visit before preparing products. The relocated 046c runtime reproduced exactly the expected sky-identity refusal on both sealed files. K therefore needs the same exclusion before its execution seal. No K source, seal or output was changed here. Private evidence: `data/astra/046c/sky-identity-exclusions.json`, including exact paths, sealed hashes through the runtime check, and reasons. The two source visits remain listed in the existing K package; I did not execute K.

2. **CONFIRMED: the same fixed exclusion applies to A and B, with the original tolerance.** `046c_runtime.py` requires exactly the two authorized available QLP entries from the written decision, verifies their original refusal, removes only those files from raw passes, and retains the host's other products. `046c_prepare.py` also filters rejected-product archived events before ranking. Any additional failure propagates and stops the job. The original three-arcsecond comparison is unchanged. Synthetic excluded-product tests refuse QLP and its SAP form at the affected visits while retaining another product and an unrelated host. Metadata checks precede science imports. Actual complete G3 qualification encountered no further identity failure.

3. **CONFIRMED: both qualified pools are complete.** G2 was copied byte-for-byte, verified by SHA256, and not re-run. Its 8,048 qualified rows came from 9,804 candidates with 1,756 picture/reconstruction refusals. The 046b report's claim of one refusal is superseded by this direct count. G3 requalified all 727 candidates and produced 727 rows, zero refusals. The previous failed G3 run had saved progress but no partial rows, so G3 restarted from its beginning. Evidence: `qualified-g2.json`, `qualified-g3.json`, `prepare-progress-g3.json`, terminal logs, and `source-hashes.json`, all under `data/astra/046c/`.

4. **CONFIRMED: the greedy allocator failed, although a complete allocation is feasible.** The one attempted seed selected 50 A and 50 B practice items from 64 hosts, then reached only 255 A against 300 B in the scored selection. The combined qualified pool has 4,588 A rows on 175 hosts and 4,187 B rows on 336 hosts. Before practice its separate three-per-host upper bounds are 468 A and 832 B. A new integer capacity calculation, without importing the assembler or pipeline, finds room for all 600 scored items with the SAME practice hosts excluded and a three-item host cap. Each arm has a capacity of 300, so a total of 600 establishes both quotas. This proves a selection-algorithm problem rather than global pool insufficiency; it does not establish a valid final randomized draw. `046c_diagnose.py` replays only the already attempted permutation for diagnosis, checks candidate uniqueness, and tests the independent capacity calculation on three made-up graphs. It never assembles decks or uses tiers, kept decisions or scores. The greedy method can spend scarce A-host slots on B too early. No allocator patch, second seed or second assembly attempt was made.

5. **CONFIRMED: synthetic preparation and scoring checks pass within their stated scope.** `046c_draw.py selftest` passes 100/600 quotas, class counts, combined cap three, practice/scored host separation, deterministic packaging, every item hash, short-pool refusal and extra truth-field refusal on a generous made-up pool. The actual failure shows that those tests did not cover a scarce overlapping pool. `046c_public_check.py selftest` accepts complete made-up answers and refuses ten malformed cases. `046c_seal_checks.py` simulates merge/answer linkage and eight refusals, including wrong ancestor, changed main draw, wrong answer hash, changed private bytes and invalid paths. The new checker also fixes traversal-path and malformed-container validation gaps found during this work. These are simulated Git checks, not proof of a real merge seal. `046_scoring.py selftest` passed ties, 100 weighted exhaustive threshold comparisons, whole-star PASS and FAIL scenarios, and four malformed inputs. No actual answers or key were scored. Ten new 046c scripts parse statically.

## Delivered files and state

All machine output is under `data/astra/046c/`. The rules' key destination would be `data/astra/046c/key.json`, replacing the original `data/t194/` and earlier `046b/` locations. The rules file was not edited.

| Requested delivery | Actual state |
|---|---|
| Authorized two-file exclusion and K overlap | Verified and privately recorded |
| Complete qualified pools | 8,048 G2 rows preserved; 727 G3 rows completed |
| 100 practice and 600 scored cards | Allocation refused; no card files written |
| Private key and Petrova kept decisions | Absent, since packaging never completed |
| Final seed, strata and item hashes | No final draw; original attempt seed and bootstrap seed preserved in refusal receipt |
| Yes/no readiness checker | Delivered, synthetic checks passed; actual CLI returned READY: NO |
| Scoring script tested on made-up items | Existing 046 core rerun successfully; no real-scoring invocation |
| Final integrity audit and visual preview | Scripts delivered but NOT RUN, because actual decks do not exist |

`research/astra/t194/DRAW-046c-REFUSED.json` is explicitly a refusal receipt, NOT a final draw or execution seal. It records the original attempted seed, bootstrap seed, quota shortfall, capacity result and SHA256 of the private original attempt. It contains no star identifiers, times, depths, tiers or kept counts. Final per-stratum deck counts and item hashes cannot be supplied for nonexistent decks.

The private `draw-attempt.json` SHA256 is `6ed06ba041337cd2fb4319e5e042943578ca2fc499b5489dce343387220ec150`. Qualification and script hashes are in the private source receipt. Hash equality establishes byte identity, not scientific correctness.

## Execution and engineering explanation

One worker with two Numba threads ran G3; eight Python processes were counted before launch. The clock-derived 15-minute scheduling allowance was recorded in progress before work. The supervisor completed in about 14 minutes, including initialization; the preparation loop reported 332.89 seconds. One shell Wait-Process waited for termination; healthy logs were not read. After the failed draw, `progress.json` records `draw_refused`, qualification complete, draw attempted, no decks written and no scoring.

A greedy selection takes each available item immediately. Here A and B share a limit of three items per host, so choosing B can consume the last slots needed by A. The independent capacity check reserves slots jointly and demonstrates the missing feasibility case. Choosing a new random seed until this disappears would undermine the declared single-attempt procedure.

## What I did NOT check

No completed final draw, final deck strata, final forbidden-host audit, actual key linkage, card rendering or visual inspection can be certified. The final audit and preview scripts remain unexecuted. Producer verification is not independent review. No real merge-seal integration, one-attempt answer enforcement by a later real-scoring driver, K execution, full-project tests or fence-check tool was run. No downloads, browser work, live Eyes access, publication, push, merge or commit occurred. Frozen source files were not edited. T174's half-orbit secondary-eclipse display convention is inherited; eccentric secondary timing remains a limitation.

## STOP SIGNS hit

The first draw refused. The assembler explicitly requires written protocol review before retrying an attempted draw. I stopped assembly rather than changing the allocation rule after seeing the attempted selection. The original attempt and qualified pools remain intact. No real scoring occurred. Bootstrap convention remains recalibration of the fake-budget cut within each whole-star resample, equal-tail percentiles, 10,000 resamples; Claude still needs to review that convention before real scoring.

## QUEUE PROPOSALS

FIX, node 3.1: review the T194 greedy shared-host allocation failure. Evidence: fixed attempt reaches 255/300 A/B, while an independent capacity calculation permits 300/300 with the same practice-host exclusions. Decide a documented continuation before patching or retrying. This is not permission to redraw or to change quotas, host limits, strata or science settings.

## IDEAS

The synthetic allocator proposal above belongs to the existing allocation issue, node 3.1. Claude must decide and document its sampling procedure and whether the saved seed and practice split are retained before integration. No outcome or kept tier was used by the proposal. Review cost is unmeasured; no extra study is proposed.

## Disagreements with Claude

None.

## Questions for Ahmed

None.

## Usage

Predicted 20 five-hour / 3 weekly points, cap 4 weekly. Actual NOT VERIFIED: no usage panel is exposed. Lesson: a generous synthetic pool can pass while a real shared-host allocation fails; test a scarce overlapping pool before persisting a draw seed.

Continuation predicted 5 five-hour / 0.5 weekly points, within the original cap where available; actual and remaining cap NOT VERIFIED because no usage panel is exposed. Added lesson: make the proposed correction reviewable with a brute-force synthetic oracle while preserving a stopped real draw.

Next: Claude reviews the tested allocator proposal and records the permitted continuation for the failed draw, so deck assembly can resume under a documented procedure; review usage cost is unmeasured and needs Claude.

PARTIAL: input exclusions and full qualification are complete; the first draw hit an allocation bug, so no real decks, key, decisions seal or score was produced.
