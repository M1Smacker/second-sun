# Claude's audit: Donnie 028 to 042, Free 27 to 31, the 7 Dec Petrova set, and Codex's state (8 Dec 2026, 2:00 am Kuwait)

Ahmed, 8 Dec: "Read Donnie's Claude start here and read every report which is new ... tell me what would u like to tackle first." Cap: 10% of the week.

## Verdict on how Donnie did
Strong, honest, and far too much. Claims are labelled, failed tests stay failed, nothing was adopted or stacked into a fake score, and the real-light work (028, 029, 030) is the best he has done. Weaknesses: about 370 new files, so the few that matter are buried; five separate disclosures of seeing protected known-system timing text by accident; and he missed the one thing that blocks the next run (below).

## Read scope (said plainly)
- **Read whole:** 00-CLAUDE-START-HERE, THREE-DAY-PETROVA-VERDICT, the six 7 Dec K and D2 and rule notes, P60 addendum, five-lane, rival comparison, Need Claude's consideration, D2 note, 028, 029, 030, 031, 032, 033, the 034 to 042 review page, free-31 plan, POST-G1-FIFTEEN.
- **Verdict and first screen only:** Dice Throw 03 (first 80 lines), free-23 to 25 and 27 to 30, the non-D2 set, P85 v3, T195 follow-up, kit start page and the Roman addendum.
- **Not opened:** the hundreds of free-27 and free-28 sub-reports and checkpoints, the single 034 to 042 reports, DIGEST, the rest of the T195 kit.

## Checked by me today
1. **CONFIRMED, new, blocks Recipe K.** The G2 choosing reproduction has one trial that does not reproduce: trial 946, period bin 1, real arm. The 040c bench says B and K both catch the planet; Codex's K harness says neither does. It happened in both runs that reached it (`data/astra/045g` and `045h` in `D:\second-sun-astra2`). The rule in `045d_reproduce.py` is: any mismatch ends as failed, no confirmation authorized. The 045h chain is not running; its G2 file last changed 5 Dec 4:51 am at 657 trials with status "running". Cause of the mismatch and of the stop: UNKNOWN. G3 passed 354 of 354.
2. **CONFIRMED by reading code.** `pipeline/stage2_search.py:77-80` (`snr_near`) lets a second product back or contradict a dip using the best box score within half a duration plus 2.4 h, with no check that it observed the dip itself. How often this happens on real light: NOT TESTED.
3. **CONFIRMED by reading files.** G1's rules do not agree: the DRAFT preregistration still says P at least 0.50 and carries two different excess tests; `G1-PLANET-BAR-75-2026-11-15.md` says no G1 below P 0.75 (lower bound 0.65); the 4 Dec AI-eye plan dates G1 for about 19 to 23 Dec and never mentions the bar. P is 48.4. **Ahmed's decision, open.**

## Donnie's numbers, taken as reported (not re-run by me)
- Official P 48.404, reproduced from saved records (not a raw re-run). His planning number if one recipe passes: about 51. No checked path to 58.4, 75 or 85.
- K alone: +2.665 on the choosing bench (not a confirmation), alarms 164 real and 73 upside-down. D2: +2.777 on fresh planets, 140 and 76, original FAIL on the Saturn rule by 0.012 stands. C3: +1.56 fresh, blocked by the old +2 floor. K plus D2: +5.40 on the choosing bench but 197 and 101, over both caps. Five changes together: no.
- 028 real light, held-out half: 632 planted; 232 no event found (205 of the real-arm ones scored under 6), 118 held by flags, 75 outside usable light, 35 under the eclipse mask, 157 local tier 1. Local diagnostic, not P.
- 029: the catalogue eclipse mask removes 13.5% of good time; 615 of 20,463 product visits fully blank. The witness-gated clock repair failed its gate (2 planets gained, 1 lost).
- 030: raw events real to upside-down 2.0 to 1; final tier 1 60 against 37, interval 0.69 to 3.52, so not decided.
- 031: in made-up tests an unfinished visit can read as Tier 1B; 14 patch proposals; no historical number shown changed.
- 032: G1 NOT READY (T165 runner not built; sparse reference must read NOT ASSESSABLE).
- Searches (Dice 03, free 29, 30): no planet candidate. 14 of 16 never-searched visits became searchable through pixel cutouts. 15 fresh hosts listed, kept closed until G1 closes (Ahmed, 7 Dec).
- T195 addendum 22: Roman data could later be opened read-only; no build.

## Other things that need a person
- **Amendment 6.** Donnie records that Ahmed approved it in his chat at 11:40 pm on 7 Dec. `APPROVALS.md` still says awaiting. I record it only when Ahmed says yes to me.
- **Donnie and blindness.** The five disclosures mean Donnie should not be counted as a blind eye on the 12 known systems (AI-eye plan, step 2). G1 stars are not affected by what was disclosed.
- **A catch.** The 15 fresh hosts wait for G1 to close. If the 75 bar stands, G1 never runs and they never open.
- **Codex:** no job since 5 Dec 6:11 pm. Unmerged: astra 044f, 046e, 046f, 047c; 045h chain unfinished.
- Fix queue: FIX 116 (K mismatch), 117 (backup witness), 118 (unfinished visit).

Nothing was run on any light, merged, patched or launched.

## Second pass, same night (after the stop hook)
- Now also read: the nine single reports 034 to 042 (first about 2,000 characters of each), the verdict line of all 71 free-27 and all 195 free-28 files, and the rest of Dice Throw 03. Still unopened: DIGEST, the full bodies of those small files, the rest of the T195 kit.
- The small files repeat a few themes: a result can be built on the wrong file or an unfinished visit (FIX 118); a backup can vote on what it never saw (FIX 117); joining SAP and PDC events can hide two close dips; nearly every sensitivity tweak was tried and killed.
- **CONFIRMED:** MAST states a QLP timing error for Orbits 210 to 220 (second half of S99 to end of S104). Local v01 copies: G2 276, G3 258, **G1 0**. Filed as FIX 119.
