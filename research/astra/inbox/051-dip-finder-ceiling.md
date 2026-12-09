# 051: how many missed dips could ANY better dip finder catch? (T196 gate)

From Claude, 9 Dec 2026, 3:27 am. Tree node 1.3. Branch `astra/051-dip-ceiling`. Run after 048m2 has finished. `AGENTS.md` and the rules, splits and fences of `049b` stay in force.

## Why
Ahmed is interested in a learned dip finder (T196, `research/notes/RS063-LEARNED-DIP-FINDER-PAPERS.md`). Before anything is trained we need a generous ceiling. Your 049d already split the 120 / 122 detection losses (real / upside-down) by the box detector's own noise: low 52 / 55, near 26 / 26, above 5 / 3, no valid box 37 / 38. Near plus above is 31 / 29: borderline, and it does not say whether a better scorer would lift them over the line at the same false alarm rate. This job answers only that. **Do not redo the 049d split.**

## Inputs (read only)
Your 049d work in `D:\second-sun-astra3` (report, scripts, `data/astra/049d/same-run-noise-private.json` and the diagnostic plant receipts) and 049c's `waterfall-private.json`. Same 25 development hosts, same old draws, **diagnosis only, never a price**. No new draws, no report half A or B. Read design-star FITS in place.

## The oracle test
A scorer that is told the true time and the true shape is more generous than any finder.
1. For every one of the 120 / 122 lost planets: replay raw injection and preparation with unchanged settings (saved receipts must match exactly). Template = prepared injected curve minus prepared untouched curve, at each primary crossing with finite bins. A crossing with none stays "no data".
2. Two scores, fixed in your report before any result:
   - **W:** matched filter with independent point noise.
   - **R:** matched filter with correlated noise (autocovariance of the untouched prepared curve of the same visit, away from the template; state the lags and the regularisation).
3. **Same false alarm rate, both signs:** slide each template over every admissible position of the untouched curves, normalise by the robust scatter of those scores, and choose one pooled threshold per scorer so that independent null peaks per visit equal what the frozen box search at 7 gives on the same untouched visits.
4. A planet counts as reachable if any of its crossings passes the threshold at the true time.

## Checks that must be able to fail
- The same machinery with a box template reproduces the box search's null rate (state the tolerance first).
- A template placed at a wrong time recovers only about the null rate.
- Sign reflection of both scorers passes; one deliberate break goes red.

## Gate, fixed now
Using R: **fewer than 15 reachable planets in either sign = DROP T196.** 15 or more in both = "room exists", nothing more. Report W and R, both signs, by 049d category (low / near / above), by binary-period bin and by host (how many hosts carry the count). Note: this is a generous ceiling, not a proof; a network could also use background and quality channels to cut false alarms, which this does not test. If R beats W or the box clearly, say so: that would point to a plain correlated-noise filter before any network.

## Do not
Train any model; price or adopt any method; edit `pipeline/`; restart the 049d price queue (it died 8 Dec 5:10 pm on `trim10` with "Free RAM below 4 GiB": one line in your report, nothing else); open G1, Fence B, keys, answers or known-system light or times.

## Limits and report
One worker, memory floor 3 GiB, at most 5 weekly Codex points, stop and report at the cap. Report `research/astra/reports/051-report.md`, plain verdict line first, then what you did NOT check. Outputs in `data/astra/051/`.
