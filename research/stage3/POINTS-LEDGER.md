# Points ledger: every measured gain or loss of P, in one place (Claude, started 2 Dec 2026, 8:40 pm)

Ahmed, 2 Dec 2026: small real steps are the main path; nothing measured may be lost in old files again. **Every new measurement of P gets a row here the same day.** P = share of possible planted planets that reach tier 1. Baseline: **B on frozen Petrova 1.0.0, P 48.4 (968 choosing planets), alarms 174 real / 79 upside-down on the untouched background.**

Rows are copied from the files named, not re-run tonight. "Fresh" means a new planet seed the change was not chosen on. Gains from different rows overlap and **must not be added up**: only a combined run says what a stack is worth.

## A. Measured gains that were never taken

| Change | Gain (95% range) | Alarms (real / upside-down) | Why it was not taken | Source |
|---|---|---|---|---|
| D2: ordinary box detector at threshold 6 (was 7) + depth cap. **Corrected 2 Dec, 8:56 pm (Codex 040): NOT the notch** | +2.78 fresh, seed 2026112401 (+1.49 to +4.11) | 140 / 76 (Codex 040 recount CONFIRMED) | Failed rule f by 0.01 (Saturn bench must not drop) | `stage3/d2/D2-RESULT-2026-11-30.md` |
| C3: depth cap + ramp and gap-edge holds released | +2.66 choosing (Codex 040: +2.66, +1.66 to +3.76, CONFIRMED), +1.56 fresh | 173 / 73; new-real rule excess +3.0 (passes) | Under the +2.0 fresh minimum (F1 rule 2) | `fable-method/X11-SAFE-RELEASES.md` |
| X1: cap + release rule R2 + mask timing M2 | +4.08 choosing (Codex 040, CONFIRMED), +3.94 fresh (+2.18 to +6.04) | 172 / 66; new-real rule excess +27.1 (fails) | Rule 4: too many NEW real events (M2 17.1, R2 11.0); M2's new ones are mostly eclipse leftovers | `fable-method/X1-FRESH-SEED.md`, X5 |
| F1: B + cap + dump shape DS + M2 | +3.3 (+2.0 to +4.7) choosing; Saturn bench +2.9 | 156 / 59 | Rule 4 (DS 12.1, M2 17.1) | `fable-method/F1-PETROVA-1.1-VERDICT.md` |
| Notch N1 at 6.5 (Codex 030) | +2.09 fresh | inside limits | Failed rule f (Saturn bench R 34.2 to 31.7) | `stage3/rs039/RECOUNT-030-2026-11-18.md` |
| Dump hold released by shape (DS) alone | +1.89 (+1.06 to +2.79) | +19 / +3 | Rule 4 | F4 |
| Gap-edge hold released | +0.82 (+0.31 to +1.41) | +14 / +5 | Small; folded into C3 | F4 |
| Eclipse-overlap hold released | +0.32 (0.00 to +0.72) | +2 / 0 | Tiny; never filed | F4 |
| K (Codex 040c): radius cap + ramp, gap-edge and eclipse-overlap holds released, dump holds kept; detection unchanged | +2.67 choosing (+1.37 to +3.99), merged 3 Dec 3:37 pm, numbers checked against saved files by Claude; fresh confirmation NOT TESTED | 164 / 73; new 47 / 20; rule-3 excess +1.0 (passes) | Waiting for a confirmation run on unseen seeds, then a new Petrova version | `research/astra/reports/040c-candidate.md` |
| Planet veto and orbit lock off | +1.39 | +292 real | Far too many alarms | T157 |

## B. Pools of lost planets with no working fix yet

| Pool | Size | Status | Source |
|---|---|---|---|
| Step flag holds | 23 planets, 2.4 points | Release adds 113 upside-down; needs a better step test (mono-cbp's is a candidate). NOT TESTED | F4 |
| Soft-flag holds (orbit vouching) | about 5.6 points held, about 2 harvestable | X2 vouching rejected; vouching limited to soft flags NOT TESTED | F4 section 3 |
| Too faint for the detector | 22 points (perfect light), 5.0 (3.7) fixable by better light | Eleanor DOES NOT HELP; our own pixel light on hold | RS-056, T176 |
| Shorter detrending (c1a) | detection 64 to 71% | FAILED at tier level (Codex 027) | Tree 1.3 |
| Stray-light bit 4096 cadences | 269 of 404 planted crossings dropped at load | Admitting the bit FAILED (upside-down 79 to 172); under the notch about 1 point at most, NOT STARTED | Codex 025, Tree idea |
| QLP flag bit 31 after Sector 56 (FIX 84) | none | **CLOSED 15 Nov (0 of 61,289 flagged cadences survive load); ledger wrongly said open, caught by Donnie 3 Dec** | FIX-QUEUE line 19 |
| Binaries of 5 to 10 days | R 0.13 (6 of 48) | loss before detection, cause LIKELY detrending | Tree 1.5 |
| Mask in slow binaries (M4) | M4 lost 5.6 points | REJECTED | Codex 026 |

## C. Tried and closed (do not redo)
Codex 028 lever (ceiling under 1 point); D1 (failed a, b, f, g); per-box window A12 and fallback A13 (no gain over notch); M4 mask (-5.6); mono-cbp head-to-head T173 (NOT TESTED, 14% bump hits).

## Honest reading
- The rule-safe pieces are D2 (box at 6 + cap, +2.8 fresh) and C3 (+1.6 fresh); the notch N1 (030) is a separate change. They overlap partly; a stack of them is LIKELY worth +3 to +4, NOT TESTED.
- X1 and F1 are bigger (+3 to +4) but carry new real events that are mostly eclipse leftovers: real false leads, the reason rule 4 exists. Fixing the leftover eclipses (so M2 stops making them) would unlock part of that; NOT TESTED.
- Nothing here reaches +10 alone. P 85 has no known route.

## D. Outside audit leads (Donnie, 3 Dec 2026, `research/DONNIE-AUDIT-1-2026-12-03.md`)
- CONFIRMED by Claude: new-event matching can reuse one old event (040b_recount.py line 141); one-to-one diagnostic added to 040c.
- Leads, gain UNKNOWN, NOT TESTED: secondary eclipse at catalogue phase for vetting (Stage 3 uses 0.5); alternate product per duration band; joint local transit plus noise fit for faint stars; mask cap double-charging repeated phases; repeat-veto threshold depends on unrelated events; resume cache without input check; box score infinity when MAD is 0; test runner exits 0 on an unknown selector.
- Pass 2 (`research/DONNIE-AUDIT-2-2026-12-03.md`): CONFIRMED by Claude: recovery scorer `033_planet_score.py` uses a smaller "before" context than "after" (lines 283 to 284, 310); diagnostic added to 040c. Leads NOT TESTED: event-local eclipse hold to unlock X1 (needs at least 23 of its 57 new real events removed); exposure-weighted crossing support; delayed peak merging; PDC check failure treated as no evidence; rounding at the 6/7 thresholds; eclipse timing channel (not P).
