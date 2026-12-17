# Donnie audit 065: neural network system plan (17 Dec 2026)

Source: `D:\second-sun-donnie\outbox\065-NEURAL-NETWORK-SYSTEM-PLAN-REPORT.md` (203 lines, 73 KB, finished 9:36 am Kuwait). Work folder `work/065/` (LOG.md, 1,326 active-time receipts, integrated draft, literature ledger, about 20 working notes). Audited by Claude at 3:15 pm.

## Verdict on how Donnie did
Strong, careful and honest; the most disciplined Donnie report so far. Hard to read: very dense, long sentences, many guard clauses. Ahmed asked to understand everything, so the ideas are right but the writing needs a plain-words pass before it goes on any screen.

## What Donnie recommends (plain)
1. First build: a read-only "Judge" network that only re-orders dips Petrova already found, shown beside the normal list, never removing anything. It cannot raise P by itself; it measures whether review gets better.
2. A "Finder" network that proposes missed dips comes later, and only if at least 15 missed planted planets per sign are judged recoverable at all (the existing screen). Below 15, Finder stops.
3. Every candidate network must beat a simple non-neural ranking at the same review effort.
4. Two frozen Judge versions failing the registered gate end the T196 effort (a clean stop rule).
5. Logs ("tabs"): runs and visits, predictions, evidence and mistakes, labels, dataset and model cards, gate and release records, health and drift. One local SQLite store plus a visible folder; no server.
6. PC screens: Today, Compare, Mistakes, Labels, Versions, Coverage. Phone: a short dated health card only; no event data leaves the PC in the first pilot.
7. Ranked ideas: Judge first; second-visit follow-up; Finder with a matched-cost gate; target priority. All yield numbers are labelled as invented planning examples, not forecasts.

## Decisions Donnie says only Ahmed can make (section 7)
- Who holds the never-trained real false-alarm set, so the person tuning never sees it.
- How many review minutes per week can go to a matched test without losing normal review.
- Whether a phone drill-down beyond the summary card is wanted.

## Checks run by script (Claude)
| Claim | Check | Result |
|---|---|---|
| 5 h 0 min 6 s active research | Sum of the last counter (17,250,257 ms) plus 756 s documented earlier | 5.0017 h: CONFIRMED |
| Started after Ahmed's go, research only | LOG.md first line 2:40 am "Ahmed authorized starting" | CONFIRMED |
| No fenced files touched | grep LOG for key files, blind38, g1run, rs2, Fence B, HD 191939, secrets | 0 hits: CONFIRMED (log-based only) |
| Batch 145 runs Petrova 1.2 | run folder `c_census145_pinned_p12_fix134b_135_136_138` | CONFIRMED |
| 049d tiering losses 70 / 67 | `research/astra/inbox/049d-attack-the-two-big-losses.md` line 6 | CONFIRMED |
| GPU: three synthetic checks passed | `research/stage3/t196/GPU-SETUP-RESULT-2026-12-17.md` lines 9 to 11 | CONFIRMED |
| Free Work 32 rejected the gap correction | cited in DONNIE-AUDIT-064 | LIKELY (mention found, numbers not re-derived) |
| Outside paper numbers (MonoCBP 1,647 / 548; Thornton vs Baroch equation mismatch; AstroNet v2 recall and precision) | not re-read | NOT TESTED |

## Points I agree and disagree with
- Agree: the 888 to 886 switch was an owner decision, not a scientific pass. That is how we filed it.
- Agree: Judge first is the cheapest fair test, and a network that only re-orders cannot be credited with P gains.
- Push back: the plan has no simple first step Ahmed can see this week. I would start with the Labels screen and the label store (both needed in any route) before any network code.

## Turned into plan changes
- T196 plan: Judge-first route, Finder gate (15 per sign), two-failure stop rule, the plain-language rewrite. Awaits Ahmed's answers to the three section 7 questions.
