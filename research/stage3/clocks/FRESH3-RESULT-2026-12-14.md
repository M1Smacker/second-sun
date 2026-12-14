# Fresh clock test 3 (T206 v1c, blind): PASSED all three gates (Claude, 14 Dec 2026, 8:12 pm)
Preregistered in PREREG-fresh3.md (6:58 pm, before any star was chosen); list locked 7:05 pm; predictions locked in commit af7a80a3 (sha256 7a7ff597) before any held-out light.
First measure: 7 of 8 untestable stars had MAST connection errors on the held-out download (`fetch_heldout.csv`), not missing data. Fetch retried with predictions unchanged, then measured again. Both are reported:
| | testable | v1c PASS | over 60 min v1c / v1 | local clocks testable | median local half-window v1c / v1 |
|---|---|---|---|---|---|
| first measure (try1 files kept) | 22 | 22 | 0 / 1 | 3 | 158 / 296 min |
| after the download retry | 28 | 28 | 0 / 1 | 5 | 175 / 212 min |
Gates: (1) v1c PASS >= 90% of testable: 28 of 28; (2) over 60 min, v1c no more than v1: 0 vs 1; (3) local median half-window, v1c no wider than v1: 175 vs 212 min. **All pass.** Median |error| 1.8 min (catalogue 3.6). The one v1 miss: TIC 316248815, v1 216 min off (window 745 min), v1c 0.5 min (window 188 min).
Small sample caveat: only 5 local clocks were testable; the gain is shown on one large miss plus narrower windows. Fresh tests 1 to 3 together: v1c over 60 min 0 of 75 builder stars vs v1 5 (tests 1 and 2 not blind).
Decision per PREREG: v1c replaces v1 as the Census clock source. Its effect on planted planets is measured separately (arm A run 3, running). Label: CONFIRMED.
Downloads: training 143 files 59 MB, held-out about 26 MB more (85 MB total, data/clocks/fresh3/lc).
