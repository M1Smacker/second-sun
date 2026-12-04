# AI eye first, then Petrova: plan for the AI eye test, the bigger known-planet check and G1 (Claude, 4 Dec 2026, 5:05 pm)

**Ahmed, 4 Dec 2026, 4:59 pm:** break cancelled, weekly cap 90%. "Plan the bigger known planet check, who gonna do it? Petrova and who? I'm gonna do the same with G1 Full when we get to it. Have Petrova do it but first an AI eye will do it. Probably Donnie AFTER Donnie passes the AI eye test with its own fresh set of items and its own rules written."

The order for every big check from now on: **AI eye first (answers sealed), then Petrova (frozen), then both are unsealed and compared.** Neither may be tuned on the other.

## Step 1. AI eye test (nickname "AI eye test", T194): can Donnie's eye be trusted?
- **Deck:** a fresh blind deck from the 696 clean design stars only (never Fence A, Fence B, quarantine, and never an item from Ahmed's T174 deck). Same idea as T174 so the scores compare: planted planets and known fakes, both shown upside-down so "which way up" gives no hint; plus a smaller real-light part (planted planets in real light vs Petrova's held real events) reported separately.
- **Rules written and committed before the draw:** item counts, the pass mark, and what Donnie may see. Proposed pass mark (Ahmed to approve): keeps at least 70% of planted planets while passing at most 20% of fakes, AND keeps more planets than Petrova at the same fake rate on the same items. Otherwise Donnie's eye is a reviewer, not a key.
- **Who:** Claude writes the rules; Codex builds the deck with the T174 tools and a sealed key (Claude never opens it; only a yes/no check script, like `public_check_scored.py`); Donnie sorts it and commits a hash of his answers before scoring; a script scores it.
- **Cost:** Claude about 1 point; Codex about 3; Donnie free.

## Step 2. Bigger known-planet check (T109, larger): does Petrova 1.1 find real planets?
- **Targets:** the 12 transiting circumbinary systems with TESS light in `research/stage3/cbp-census-2026-11-14.md` (Kepler-16, 34, 35, 38, 47, 413, 453, 1647, 1661, PH1, TOI-1338, TIC 172900988), none in Fence A or B. Downloads are Second Sun downloads (told and logged).
- **Truth list written first:** every published transit time that falls inside TESS data (from the discovery and follow-up papers, read in full), plus an equal number of decoy windows on the same stars with no transit, frozen before anyone looks.
- **AI eye first:** the deck shows each window with the star's identity hidden (no name, time shifted, flux normalised), mixed with planted planets and fakes on design stars. Donnie's answers are hashed and committed.
- **Blindness limit (stated now, not hidden):** Donnie has studied TOI-1338 b (free-01) and Kepler-47 d (019) timings, and any AI may recognise a famous system from its eclipse pattern. Those two systems are reported separately as "not blind for this eye". Option: use a fresh Codex session with no project memory as a second, cleaner AI eye on the known systems.
- **Then Petrova 1.1** (frozen) runs on the same stars and sectors; its events stay sealed until the eye's hash is committed. Score: transits caught by eye only, Petrova only, both, neither; decoys called planet by each.
- **Who:** Claude (truth list, rules, downloads, final audit); Codex (deck builder, Petrova run, scoring script); Donnie (eye); Ahmed (yes on rules, may look at the pictures after unsealing).
- **Cost:** Claude about 2 points; Codex about 4; machine time a few hours.

## Step 3. G1 (2.2, one shot): same order
- After Petrova 1.1 is frozen, Step 1 passed and Step 2 done: the qualified AI eye sorts the G1 deck first (answers hashed and committed), then frozen Petrova 1.1 runs G1 once, then both are unsealed.
- **This changes Fence A and needs Ahmed's yes on the exact words before anything is drawn.** Draft: "After Petrova 1.1 is frozen and an AI eye has passed T194, G1 light may be shown once to that eye in the blind deck format. Its answers are hashed and committed before Petrova runs on G1. Neither is tuned on the other. The sealed clues S1 and S2 then get their full check (SEALED-CLUES rule 2)."
- Search window prepared first (SEARCH-WINDOW-BLUEPRINT).

## Order and rough dates (weekly cap 90%; reset Tue 8 Dec, 1:00 am)
| When | What | Who |
|---|---|---|
| Now to 8 Dec | Donnie 020 audited; 044e replay running (restarted 5:01 pm); K confirmation brief (Codex 045) with Donnie's design; AI eye test rules and deck brief | Claude, Codex |
| 8 to 11 Dec | K confirmation runs; Donnie takes the AI eye test; 044e scored | Codex, Donnie |
| about 12 Dec | Petrova 1.1 frozen (only what passed; two keys and Ahmed's yes) | Claude |
| 13 to 17 Dec | Bigger known-planet check, AI eye first, then Petrova 1.1 | all |
| about 19 to 23 Dec | G1, AI eye first, then Petrova 1.1, one shot | all |
| 28 Dec | review | Ahmed |

Dates slip if a step fails; a failed step is filed, never re-tuned.

## Ahmed's decisions, 4 Dec 2026, 5:04 pm (question round)
1. **Fence A wording APPROVED exactly as drafted in Step 3.** It takes effect only after Petrova 1.1 is frozen and an AI eye has passed T194; until then Fence A is unchanged.
2. **AI eye pass mark:** "he needs to beat Petrova by a margin, big or small doesn't really matter. But he needs to absolutely try his best to increase that margin gap." Rule: on the same scored items, Donnie keeps more planted planets than Petrova at the same (or lower) fake rate, and the paired whole-star 95% interval of that difference is above zero (a real margin, not luck). No fixed 70% / 20% numbers. Donnie is told to push the margin as wide as he can, using only a separate practice deck; the scored deck is answered once.
3. **K fairness: protect the weak spots.** In the fresh confirmation each of the five period bins and Tmag 12 and fainter may not lose more than 3 points of planted-planet recovery (95% whole-star lower bound above -3), and no era (before 56, 56 to 93, 94 on) or product (SPOC, TESS-SPOC, QLP, SAP versions separate) may get more upside-down alarms than B.
