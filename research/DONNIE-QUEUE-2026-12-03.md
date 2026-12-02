# Donnie's work queue (Claude, 3 Dec 2026, 12:20 am)

Send one task at a time, after Donnie finishes the current pass. Each task stands alone. Same rules every time: **read only; no Codex or Work tasks; no access to Ahmed's computer; exact repo paths and lines; label CONFIRMED, LIKELY, UNCERTAIN or NOT TESTED; unknown stays unknown; small gains count.** Repo: https://github.com/M1Smacker/second-sun (main). Background: `research/DONNIE-BRIEF-2026-12-03.md`.

Ranked by how much each could change our decisions.

---

## Task 1: unlock the +4 points stuck behind leftover eclipses
Copy:
> Donnie, task 1. Our best measured gain, X1 (+3.94 points on fresh planets), fails one rule because it adds new real alarms that are mostly leftover stellar eclipses, not planets (`research/fable-method/F1-PETROVA-1.1-VERDICT.md` section 4, `research/fable-method/X5-PATH-TO-075.md`, `research/stage3/POINTS-LEDGER.md`). Find how published vetting tools tell an eclipse leftover from a planet transit: for example LEO-Vetter, DAVE, TRICERATOPS, the Kepler Robovetter, and the TESS circumbinary papers (Kostov et al.). For each test they use (odd and even depth, secondary search, shape V against U, centroid shift, phase-folded at the binary period, and so on), say whether Petrova already has it (exact file and line), whether it treats real and upside-down light the same (our fairness rule), and whether it needs data we have (one sector of light, catalogue period and eclipse times). End with the 2 or 3 tests most likely to remove the leftovers while keeping planted planets, and the smallest test on saved events. Quote the exact sentence from each paper.

## Task 2: were any of our "failed" ideas killed by a bug?
Copy:
> Donnie, task 2. You found that our new-alarm count can reuse one old event. Check whether a bug like that, or any other, could have wrongly failed an idea we then dropped. Re-read the code and verdicts of: D1 (`research/stage3/rs040/D1-RESULT-2026-11-30.md`), mask M4 (Codex 026), shorter detrending c1a (Codex 027, `research/fable-method/X11-C1A-MIRROR.md`), the notch N1 (`research/stage3/rs039/RECOUNT-030-2026-11-18.md`), D2's rule f fail by 0.01 (`research/stage3/d2/D2-RESULT-2026-11-30.md`), and orbit vouching X2. For each: the rule it failed, the code that computed that rule (exact lines), and whether anything in that code could flip the verdict (matching, double counting, wrong denominator, wrong arm, sentinel values, bins). Say "verdict safe" or "verdict suspect, because ...". Do not re-judge on taste; only on code errors.

## Task 3: the 45 planets outside the searched windows
Copy:
> Donnie, task 3. On our scoreboard, 45 of 222 Saturn-like planets were lost because their dip fell outside the windows Petrova searches, and 7 more because a star had no safe windows at all (`research/TREE.md` top, node 1.2 and nearby). Find in `pipeline/` exactly how windows are chosen and what makes a stretch unsafe (eclipses, gaps, edges, flags). Then say which rule loses the most planted dips, whether it treats real and upside-down light the same, and what smaller change (for example a narrower guard around eclipses) could recover some of them. Check `research/stage3/rs025/`, `research/stage3/rs037/`, `research/fable-method/X7-NEVER-SCORED.md` first so you do not repeat a measured result. Give the smallest saved-output test.

## Task 4: is P itself measuring the right thing?
Copy:
> Donnie, task 4. Red-team our yardstick. P comes from planted planets (`research/stage3/G1-PLANET-BAR.md`, the 006 design files in `research/astra/`, `research/astra/scripts/040_recount.py`). Check: (a) are the planted depths, durations, periods and crossing times realistic for real circumbinary planets (compare with the known TESS and Kepler ones, with sources)? (b) is a planted dip added to the light the same way a real one would appear (before or after detrending, quality flags, exposure smearing)? (c) the "possible planet" rule and the 47 hosts with no radius you found; (d) the five-bin average and the whole-star bootstrap: is a paired +10 even detectable with 968 planets, and how many candidates were compared on the same choosing bench (a forking-paths risk)? Say what in P could be biased, in which direction, and how big.

## Task 5: the detector's score, line by line
Copy:
> Donnie, task 5. Audit the box detector and its noise scale in `pipeline/detect_v2.py` and `pipeline/stage2_search.py`: the MAD normalisation (you found infinities when MAD is 0), the red-noise factor, the threshold of 7 (and D2's 6), how box lengths are chosen (3 to 20 h), how events are merged, and how SNR is reported. Find anything that loses faint dips for a fixable reason, or that treats dips and bumps differently. For each: exact lines, a made-up example that shows it, and the expected direction of the effect on P and alarms.

## Task 6: a second channel for circumbinary planets (big idea, kept apart from P)
Copy:
> Donnie, task 6. Our search only looks for transit dips. Circumbinary planets can also show up as eclipse timing variations of the binary, and as transits whose timing and length change orbit to orbit. Read the primary literature (for example Kepler-16, 34, 35, 47 and TOI-1338 papers; ETV searches in TESS by Kostov, Orosz, Getley, Borkovits) and say: could TESS eclipse times for our design stars find or support a planet that our dip search misses, how many sectors that needs, and the smallest feasibility test. This is a new channel, so report it separately from P; do not propose changing Petrova.
