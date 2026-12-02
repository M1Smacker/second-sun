# 040: find and stack small real gains in P (Codex, GPT-6 Astra high). Sent by Claude on Ahmed's go, 2 Dec 2026, 8:46 pm

## Before you start (Claude does steps 0a and 0b)
0a. You are on branch `astra/040-p-gains`, made from current main by the runner.
0b. Read AGENTS.md, `research/stage3/POINTS-LEDGER.md`, `research/stage3/SMALL-STEP-RULE-2026-12-02.md`, F4, F1, X1, X5/X11, D2-RESULT, RECOUNT-030.

## Your job
Raise P (share of possible planted planets reaching tier 1) by small, real, stackable steps, against B on frozen Petrova 1.0.0 (P 48.4, alarms 174 / 79). You may read every part of the filter.

1. **Reproduce first.** Rerun B's numbers and the ledger rows D2 notch, C3 and X1 with your own scorer. Any row you cannot reproduce within 0.2 points: stop and report.
2. **Stack the rule-safe pieces.** Price the combinations of D2's notch, C3, gap-edge and eclipse-overlap releases on the CHOOSING bench only. Report each combination's gain and alarms; do not pick a winner by its score on any fresh seed.
3. **Unlock X1/F1 honestly.** M2 and DS add new real events that are mostly eclipse leftovers (F1 section 4). Find a rule, the same on both arms, that holds those leftovers (for example: an event within one eclipse width of a predicted eclipse time on a star whose eclipses the catalogue cannot place). Price it on the choosing bench under rule 3 of the small-step rule.
4. **Hunt new small gains** (at most 3, each priced like F4): your own reading of where the 968 planets stop. Ideas already open: a better step test (23 planets behind the step flag; mono-cbp's model comparison is one candidate), vouching limited to soft flags, QLP bit 31 after Sector 56 (FIX 84).
5. **Propose ONE combined candidate** with its expected gain, written before any confirmation run. Claude runs the single confirmation on a new seed under the small-step rule; you do not see that seed.

## Hard rules
- Fences A and B: never touch G1 light or design_seen == 0 stars. Design stars (704), planted light and known published systems only.
- Never edit frozen files; changes live in bench copies behind switches.
- Never use seeds 2026120101 or 2026120102 or any seed not on the choosing bench.
- Every number with its 95% range; label CONFIRMED, LIKELY, UNCERTAIN, NOT TESTED.
- Never push. Report in `research/astra/reports/040-report.md`; one row per measurement for the points ledger.

## Usage cap (Ahmed, 2 Dec 2026, 8:46 pm, exact)
- **Stop when your weekly usage meter reaches 50%.** Check it before every long step. Save your work (commit) before you stop.
- **Never raise the cap yourself.** If there is more you would like to do, say so straight at the end of your report, under the heading `## Wants more usage`: what exactly you would do, why, and **how many more weekly percent points** it needs. Claude reports this to Ahmed; only Ahmed can raise the cap.
- If you finish before 50%, stop anyway and report; do not invent extra work to fill the cap.
