# Donnie audit: free work 26 (visit policy, real stars first), 5 Dec 2026, 8:05 pm

**Claude's note (read only, numbers not re-derived):** Donnie did well. He finished at 7:49 pm (STATE says no jobs running, nothing blocked by a rule or limit). He walked back his own 22 vs 3 headline (about 1 trial in 202; exploratory interval +0.05 to +1.12 points), found that only 1 to 2 of 135 fresh hosts had enough later visits (gate was 40), ran one real host, and found the frozen eclipse mask removes ALL 61,422 later cadences (period error of about 5.12 minutes per cycle widens the windows to cover everything). One host is n = 1, not a rate. Verdict: keep Petrova unchanged. Weakness: he stopped at the end of the piece although the window says keep going.

---

KEEP PETROVA UNCHANGED. The only immediately testable new-visit host had 61,422 good later cadences; the eclipse mask rejected every one. Rank only after checking for searchable windows.



STATE 1/5: Complete for the verified scope: old recount, corrected archive feasibility, one real detector pilot, mask attribution and historical timing check.
STATE 2/5: No adoption. 61,422 later hard-quality cadences to zero after mask; historical geometry improved, not recovery evidence.
STATE 3/5: Do not re-run this roster as fresh. Next: a larger viable cohort or a separate validated clock-readiness test, only if useful.
STATE 4/5: PLAN.md, work/free-26/ evidence 03–08, and the final report in outbox/free-26-REPORT.md.
STATE 5/5: No jobs running, no official P result, no production changes or Git writes.

## Why this matters

We need a **second piece of evidence to go with a dip we can already detect**, not just a policy that does well on its two new visits in isolation. The old test is promising, but cannot tell us which policy more often gets us from one detected crossing to two. Do not adopt, do not discard the idea, and don't rerun the same 40 stars as fresh evidence.

## 1. Independent recount on saved real TESS results

**CONFIRMED, original scope only**: I matched the saved Task 021 truth/outcome file to its published SHA256. On Ahmed's PC, independent code regenerated the two policy outcomes from distinct-sector links for the same original world/depth draws. Both portfolios have two extra visits, and are identical on 5 of 40 hosts. Source: [Task 021 report](021-single-visit-depth-test-REPORT.md); source implementation `work/021/depth_test.py:59-73,88-95,116-145`. These are injected trial recoveries on real flux, not new planet detections and not synthetic backgrounds.

| Saved endpoint, 3,840 shallow trial draws | Gap filling | Newest first | Gap only / newest only |
|---|---:|---:|---:|
| At least one added visit, planted dimming | 689 | 573 | 409 / 293 |
| Both added visits, planted dimming | 22 | 3 | 22 / 3 |
| At least one added visit, planted brightening | 643 | 542 | 370 / 269 |
| Both added visits, planted brightening | 24 | 4 | 24 / 4 |
| Unplanted real detector alerts | 22 | 29 | Not an event-identity comparison |
| Unplanted flipped detector alerts | 30 | 43 | Not an event-identity comparison |

Whole-host percentile bootstrap, 50,000 fixed draws, real-dimming differences: any added visit +3.02 pp, 95% [-0.08, +6.48]; both added visits +0.495 pp, exploratory 95% [+0.052, +1.120]. This is the same previously viewed cohort, not confirmation. Original any-visit verdict remains not passed. The 22 versus 3 headline sounds large; the absolute difference is about one trial in 202. The true number of review cards not measured.

**CONFIRMED**: aggregate raw alert reduction hides churn: 13 hosts have fewer real alerts, 17 tie, 10 have more; flipped 11 fewer, 24 tie, 5 more. Bright hosts provide +133 at-least-one recoveries; middle -16, faint -1 (2 versus 3 on only five hosts). No faint-star improvement shown. The flips are a separate diagnostic, not proof of real false-positive equivalence. The original novelty rule rejects a candidate too close to an already present alert (`depth_test.py:93-94`), so the saved positive/negative flags cannot separate low detectability from a collision with a preexisting event.

## 2. The missing comparison, quantified

**CONFIRMED, mathematical sensitivity under fixed additive visits**: Let r,n count recovered additional visits from the two strategies and b count already recovered base visits for the same planted draw. The second-crossing contrast is 1[b+r>=2] minus 1[b+n>=2]. The saved file did not measure b (the older visits only contributed geometry). With b allowed to vary by draw over 0/1/2, the sample's additive contrast can range from -295 to +424 draws, or -7.68 to +11.04 percentage points. This is a loose identification range, not a probable range or a confidence interval. Providing even zero or one older recovered crossing for 20 recent-only single-hit cases is enough to show how the nominal +19 could become -1 in a hypothetical assignment; no claim those base transits were actually observable. The general conclusion is that the sign is not identified by these outcomes.

**CONFIRMED**: final tier cannot be reconstructed by adding summaries; the repeat-veto threshold itself changes with event-bearing sector count (`pipeline/petrova_mask.py:221-238`). Retier policies from their own complete context. An untouched-real raw detection is neither a known false alarm nor a confirmed candidate. A separate earlier 72-host geometry study measured 16,291 vs 14,630 incremental two-crossing opportunities in a moving-primary approximation, only +0.751 percentage points across 221,184 grid trials (11.35% relative to incremental newest-first). This is geometry, not flux recovery. Source: `work/free-02/visit-portfolio-runner-fix/aggregate-reconstructed.json`, moving base, geometry, recency and trial fields.

## 3. What would decide it

**NOT TESTED**: prespecify the triad of older visits alone, older plus newest two, and older plus gap-filling two. In all three, plant the same orbits in the same older visits as well as the new ones. Deduplicate same-photon products, count two actual recovered crossings one-to-one, rerun Stage 3 independently for each portfolio, and compare recovery, both alarm counts and review load. A valid win needs a positive paired host-level interval on two-crossing recovery, no more alerts in either arm, no review penalty and no material first-crossing regression. Full gates, rationale and smallest credible test are in [fresh replay protocol](../work/free-26/02-FRESH-REPLAY-PROTOCOL.md). A counterexample there shows why greedy geometry may miss a complementary visit pair; this is a geometry fixture, not a tested improvement, and does not replace the locked comparison.

The permissible saved outputs I verified do not contain old-visit recovery for the same draws or complete final-tier inputs for this comparison. Recipe K's published lock includes a pool of 696 design hosts; that is not clearance and can't establish safe nonoverlap (`research/astra/k-confirmation/LOCK.md:28-42`). I did not inspect sealed identities. A single [TIC-only roster request](ASK-free-26-fresh-design-roster.md) replaces a complex certification ask for this run; At this checkpoint, exact light-curve approval was still required; Ahmed later waived per-file approval for eligible fresh files in this run. No roster was inferred from the old practice list; see the later authorized roster audit below. Expected real planets gained: unknown. Cheapest test to kill the idea: paired three-policy replay on a small fresh approved cohort with comparable controls; if freshness or second-crossing recovery cannot be measured, no adoption call.

## Steps 1–2 inventory and pause confirmation

- Task 021 saved truth/outcomes: same draws, alternative added-visit detector matches and both unplanted counts; no baseline injection recovery or policy-local Tier 1. This is the only checked record that pairs the two target policies on the same measured recoveries.
- Free Work 02 moving/periodic archive: same-policy visit windows and older visits, but timing/quality geometry only, no same-draw recovery. Task 012's depth/moving-shape and fixed-card checks used other selections and signal draws; cannot supply the missing older arm to Task 021. Free Work 25's chronology corrections establish the available archive histories, not detections.
- 18:12 Kuwait follow-up: Ahmed confirmed Codex is preparing the roster. Stop after the saved-data work and wait for him to report it ready. At resume, reread rules and exact new roster scope; do not open light or start Phase 3 until exact input approval. The plan is prepared, not a completed fresh data test.
## Research and reproduction

- [Burke and McCullough, Transit and Radial Velocity Survey Efficiency Comparison](https://arxiv.org/html/1406.6381): reviewed main argument, window calculations, numerical comparisons and appendix. Their exact timing calculations expose aliases that simple duty cycle models smooth away. The experiment here needs actual eligible windows and moving-star injections, not this paper's single-star scheduling approximations. I did not use the v1 displayed Poisson probabilities; the general complement equation gives the correct convention.
- [Christiansen et al., Measuring Transit Signal Recovery IV](https://arxiv.org/html/2010.04796): reviewed methods, results, discussion and appendix. Pixel-level injection measures more of the processing chain than adding flux after mission extraction; correlated noise and instrument/target stratification matter. Kepler's rates are not transferable to Petrova. [Thompson et al. DR25 catalog](https://doi.org/10.3847/1538-4365/aab4f9): consulted only inverted/scrambled reliability discussion, not claiming full review. Keep the two background arms separate.
- [Audit lock](../work/free-26/021-AUDIT-LOCK.md), [independent Python](../work/free-26/021_independent_audit.py), [aggregate results](../work/free-26/021-independent-audit.json), [time ledger](../work/free-26/TIME-LEDGER.csv). Rerun on Ahmed’s PC: `& 'D:\second-sun\.venv\Scripts\python.exe' -B 'D:\second-sun-donnie\work\free-26\021_independent_audit.py'`. It reads only the SHA-pinned Task 021 result and compares with an existing output on retry. Counts are saved without target IDs/timings. No new downloads, production modifications, or official tests.

## Fresh roster result and decision (5 Dec evening)

**CONFIRMED, starts with a data constraint:** of 135 roster entries vetted by Codex, 129 remained after excluding six prior local study hosts. The independent catalogue guard found no additional exclusions. I rederived the corrected Free Work 25 archive chronology, including the formerly omitted long sectors: 127 of the 129 have complete known histories, six have at least three catalogued later visits, only two also have two usable-manifest older visits, and only one has at least three later SPOC/TESS-SPOC files already local. Both projected viable hosts are brighter than Tmag 11; no credible faint-star comparison is possible. The original gate called for 40 assessable hosts. This is a result for the current roster and index, not a guarantee other archive data are absent. Evidence: [intake](../work/free-26/03-INTAKE-SUMMARY.json), [reconstructed chronology](../work/free-26/05-CORRECTED-CHRONOLOGY.json). No new downloads.

**CONFIRMED, one authorized real TESS host only:** 48 common moving-primary orbit draws at each of two depths, three portfolios (two older visits alone; older plus latest two; older plus gap fill). The added portfolios were completely disjoint. At either 1,250 or 2,250 ppm, each portfolio recovered a first dip on 17 of 48 real-arm draws and a second dip on 0 of 48. In the inverted planted arm all portfolios gave 16/48 and 17/48 first hits respectively and zero seconds. Untouched raw alerts were 0 real and 0 flipped in all three. Detector-only and one host; zero alarms is not a survey false-alarm estimate. [Pilot lock](../work/free-26/04-PILOT-LOCK.md), [result](../work/free-26/04-PILOT-RESULT.json). File lock and truth stay on the PC.

**CONFIRMED mechanism: the binary-clock mask, not a lack of visits, killed this comparison.** All four later visits had a combined **61,422 cadences after hard quality flags. Zero survived the frozen catalogue eclipse mask.** The moving validation grid has 1,411 two-crossing opportunities for newest and 1,451 for gap fill after quality but before eclipse masks; after them both have zero. The binary period is 8.222261 d; its catalogue period error is about 5.12 minutes per cycle. The propagated uncertainty term alone supplies roughly 35%–40% of a whole orbit to each eclipse's half-width in the later visits. The model places two windows about half an orbit apart, so these broad windows cover everything. Setting only period error to zero in a timestamp counterfactual restored 58,491 of 61,422, **not demonstrated as safe or recoverable**. Phase uncertainty is scientifically real until a validated clock resolves it. Do not simply zero the error or narrow masks by hand. [Timing funnel](../work/free-26/07-PILOT-COVERAGE-LOSS.json), [attribution](../work/free-26/08-MASK-ATTRIBUTION.json), `pipeline/petrova_mask.py:75–89`.

**Decision:** keep Petrova unchanged. Before ranking revisits, run a timing-only readiness screen with the frozen hard quality and binary eclipse masks. If it shows zero marginal searchable windows for every eligible extra visit, do not spend flux-search time on that portfolio. Queue it separately for a physically motivated, independently validated eclipse-clock repair if warranted. For this system, fit the clock on permitted early eclipses and validate both primary and secondary on independent later data with frozen timing-error and coverage limits; reject on wrong-cycle/branch prediction, no added supported windows, or increased untouched/flip Tier 1 alarms. The smallest test of this planning gate is held-out calibration against signed injections near eclipse and in restored windows, with full policy-local Stage 3. Expected planets gained remains unknown. True prospective deployment of the visit rule is **NOT TESTED**, not disproved across stars.

## Optional work after core verdict

**CONFIRMED geometry only, independent historical split:** 39 eligible fresh-design hosts by manifest; 36 passed file/header/time checks (three assertions, excluded without opening flux). Seven assessable were faint. Using actual archived TIMES/QUALITY and the frozen catalogue mask, alternate phase/orbit grid, and 2,304 training vs 3,072 validation draws per host:

| Two-crossing opportunities across 110,592 validation draws | Count |
|---|---:|
| Historical older visits only | 47,478 |
| Older + newest two | 63,327 |
| Older + greedy gap-fill two | 66,045 |
| Older + exact best pair on the training grid | 66,013 |

Greedy vs newest: **+2,718 / 110,592 = +2.46 percentage points**, paired host-bootstrap 95% [1.14, 3.90]; 16 hosts improved, 15 tied, 5 fell. Exact-pair optimization improved the training W2 on one host but cost 32 held opportunities overall; no demonstrated value from changing to it. These are geometric opportunities with real timestamps, not real dips, fresh later-visit recovery, or evidence on Tier 1 or false alarms. Retain phase ranking as a scheduling heuristic after readiness, not an automatic production search change. [Protocol](../work/free-26/06-ARCHIVE-TIME-LOCK.md), [result](../work/free-26/06-ARCHIVE-TIME-RESULT.json).

**Restart and reproduction.** New scripts are numbered 03–08 under `work/free-26/`. 03 and 05 read only metadata. On Ahmed's PC, run `04_pilot.py lock` then `run` and `06_archive_time.py lock` then `run` with the approved local venv and single worker; these use exclusive output paths and refuse to overwrite. 07/08 depend on the pilot artifacts. To audit, use the committed outputs/read-only truth and SHA manifest; do not rerun held inputs as fresh. Work ran in separate blocks, not continuously. Elapsed UTC blocks and unverified intervals are in the corrected ledger. No external message, candidate claim, official test, Git write, or production edit.

## Basically

On the one usable fresh host, better scheduling could not help because Petrova's eclipse mask removed all four later visits. Check for usable light after masking before you choose what to search. The historical timing result supports gap fill as a planning tool, but it does not show more planet detections.