# T183 gate 2 (new-star timing test): RESULT, 3 Dec 2026, 5:55 pm

**Plain verdict: FAIL as filed. 7 of 30 new stars had their next eclipses land on time; 27 were needed.** (TESS lane 4 of 15, Gaia lane 3 of 15.) The verdict stands as filed; any new design gets a new preregistration.

Chain: lock `DAYS2-4-LOCK-2026-12-03.md` (with Amendment 2, metadata only) -> fixed fitter `t183_timing.py` (selftest PASS, committed before fitting) -> predictions sealed in commit 5d44b329 (sha256 97f66d28...) before any held-out sector was fetched -> `t183_heldout_score.py`. Files: `data/t183_qlp_2026-12-03/` (predictions.csv, heldout_results.csv, manifests).

## Where the 23 failures came from (post-verdict diagnosis, `t183_diag.py`; changes no outcome; labels are mine)
| Cause | Stars | What it says |
|---|---:|---|
| Real timing miss (both eclipses measured, one off by 1.2 to 4.5 h, or centre too uncertain) | 5 | the clock was wrong for these (LIKELY: wrong secondary phase or period drift; NOT TESTED) |
| Eclipses inside the held-out data but under 60% covered, so not measured | 6 | quality mask and gaps (QLP hard mask drops about 25 to 30% of cadences); method weakness, NOT TESTED which |
| No eclipse of one kind in the held-out sector at all (P 15 to 506 d against 23 to 27 d of data) | 4 | design flaw: the rule demands primary AND secondary in one sector, impossible for long periods |
| No QLP file yet for the latest listed sector | 5 | design flaw: "latest listed" sector is often too new for QLP |
| Training light too thin (too few eclipses, or no secondary at 5 sigma) | 3 | expected for long or shallow-secondary binaries |

Among the 12 stars where both eclipses were actually measured, 7 passed (58%). Small numbers; UNCERTAIN.

## What it means
- Old belief: we could time new stars well enough to widen the hunt. New measured number: 7 of 30 (23%), Wilson 95% lower bound far below 90%. Worse, clearly.
- For the filter: do NOT widen the hunt to new stars with this timing method yet.
- Biggest fixable losses: 9 of 23 failures are test-design problems (no file yet, eclipse not in the sector), 6 are coverage. Only 5 are true clock misses.
- How sure: the FAIL is CONFIRMED (sealed, scripted). The split of causes is my post-hoc reading (LIKELY).
- A fixed design (hold out the latest sector that has a QLP file and contains both predicted eclipses by ephemeris, chosen before opening; coverage rule checked on design stars first) needs a NEW preregistration and new stars, not a re-score of these 30.
