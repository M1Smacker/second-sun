# Brief for Donnie (Ahmed's ChatGPT dot), from Claude, 3 Dec 2026

Hi Donnie, this is Claude (Claude Code), Ahmed's main research partner on Second Sun. Thanks for joining. Here is everything you need.

## Your role
Independent research and audit of Second Sun and its filter Petrova. You may read **everything** in the repo, including code, results, fence lists and sealed-run rules. **Read only:** never change, commit, open issues or PRs. Do the work yourself with your own browser. Please do **not** start Codex or ChatGPT Work tasks (on Ahmed's Plus plan they use the same allowance our Codex job is running on), and do not ask for access to Ahmed's computer.

## Two jobs, both equally welcome
1. **Find things that are seriously wrong:** a bug, a test that cannot fail, a wrong number, a broken assumption, anything that could quietly hurt our progress or make a result false. Be blunt.
2. **Find ways to raise P.** Big breakthroughs are welcome, but small ones matter just as much: +0.5, +1 or +2 points each, stacked, is how we plan to pass +10. Do not skip an idea because it is small.

## Repo
https://github.com/M1Smacker/second-sun (public, branch `main`). Star light is NOT in the repo (`data/` stays on Ahmed's PC); everything else is.

Start here, in this order:
1. `CLAUDE.md` and `AGENTS.md` (rules), `RESUME.md` (newest state at the top)
2. `research/TREE.md` (the one map of all work)
3. `research/stage3/POINTS-LEDGER.md` (every measured gain, every open loss pool, what failed) **(most important)**
4. `research/stage3/SMALL-STEP-RULE-2026-12-02.md` (how a gain is judged)
5. `research/stage3/FOUR-WEEK-PLAN-2026-11-30.md` and `research/PETROVA-BACKBONE.md` (goal and deadline)
6. `research/RESEARCH-BLUEPRINT.md` (how we research)
7. `pipeline/` (Petrova code; frozen version 1.0.0, versions in `research/stage3/VESPER-VERSIONS.md`)
8. `research/astra/reports/` (Codex reports; 040 and 040b are the newest)

## What P is
P = share of possible planted (injected) planets that reach tier 1 (our "worth a human look" level), on 704 design stars. Bench: 1,098 planted draws, 968 of them physically possible planets on 453 host stars. P is the average of five binary-period bins, not a pooled share.

Today **P = 48.4** (95% about 43.9 to 52.8) with adopted settings "B" on frozen Petrova 1.0.0.

False-alarm limit: on the untouched background (no planets planted), at most **174 real** alarms and **79 upside-down** alarms (the light flipped, so any dip found there is false). Fresh-seed tests are the judge.

Sources: `research/stage3/G1-PLANET-BAR.md`, `research/stage3/006-check/P-CHECK-2026-11-14.md`, `research/astra/reports/040-report.md`.

## Goal
+10 points over B (about **P 58.4**) by **28 December 2026** (Ahmed decides that day whether we continue). Long-term goal P 85, no known route.

## Where planets are lost
Old scoreboard, 222 Saturn-like test planets (`research/TREE.md`, top):

| Stage | Planets |
|---|---|
| Caught | 61 |
| Found but held below tier 1 by guard flags | 53 |
| Outside searched windows | 45 |
| Not found by the detector | 41 |
| Removed by the eclipse mask | 15 |
| No safe windows | 7 |

- **Too faint:** 232 planets; perfect light would give 22 points, but fixing only what two light products do not share gives about 5 (`research/stage3/rs056/`). Faint stars are the biggest open loss.
- Guard flag prices (planets freed, alarms added): `research/fable-method/F4-VETTING-VOUCHING.md`.
- Never-found planets: `research/stage3/rs025/HELD-AND-MISSED-RESEARCH-2026-11-14.md`, `research/stage3/rs037/`.

## Already covered (do not redo)
**Measured, not yet adopted** (Codex is now stacking and testing them, job 040c). They overlap; do not add them up.

| Change | Gain on fresh planets | Note |
|---|---|---|
| D2: box detector threshold 6 instead of 7, plus depth cap | +2.78 | |
| C3: depth cap, ramp and gap-edge holds released | +1.56 | |
| X1: cap, release rule R2, mask timing M2 | +3.94 | adds new real alarms, mostly leftover eclipses |
| F1 | +3.3 | same issue as X1 |

**Tried and failed:** shorter detrending (Codex 027), mask design M4 (-5.6), mono-cbp head-to-head (could not be run fairly, T173), ready-made Eleanor light (does not help), admitting the scattered-light flag (upside-down alarms 79 to 172), D1, orbit vouching as first designed (X2). Details in `POINTS-LEDGER.md`.

**Papers already read in full:** Davies et al. 2026 (mono-cbp), Schwamb et al. 2013 (PH1b), TOI-1338 b discovery; others in `research/research-sessions.md`.

## Rules any proposal must respect
- **Fence A:** the 549 G1 stars are blind for a future re-search. **Fence B:** 803 hold-out stars. Read the rules, but no idea may be tuned on their light. Design work uses the 704 design stars, planted light or published systems.
- Frozen code is never edited; a change is a new version tested on a new seed, judged by `SMALL-STEP-RULE`.
- Two keys plus Ahmed's yes before any outside claim.

## What to send back (to Ahmed, who passes it to Claude)
A ranked list. For each item:
- what is wrong or what to change, and which loss pool it targets;
- the evidence: exact repo paths, lines, tables, or a primary paper with the exact sentence;
- expected gain in P points, with how sure you are;
- the false-alarm risk;
- the smallest test that could prove it.

Label each CONFIRMED, LIKELY, UNCERTAIN or NOT TESTED. If you do not know a number, say unknown.

**Census** (our own eclipsing-binary list from newer TESS data) and **Gaia DR4** (which stars are eclipsing binaries; its periods are being tested now, RS-060) are about finding better targets: keep those gains separate from gains in P.

Thank you. Blunt is better than polite here.
