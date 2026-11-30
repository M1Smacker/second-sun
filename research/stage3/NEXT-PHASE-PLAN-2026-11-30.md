# Next phase after the 30 Nov night: what P can reach, and what each result leads to (Claude, 30 Nov 2026, 4:14 am; D2 and T167 not read)

**Plain verdict: we have no believable route to P 75. Without T167 and any gain from pixel light, I estimate that P reaches about 48 to 52 (UNCERTAIN). Only T167 (pixels, held planets) could open a big pool tonight, and I predict it fails. Pixel light for too-faint planets is NOT TESTED (T169 stopped). The next big choice is Ahmed's (last section).**

P is the share of possible planted planets that reach tier 1. The comparison is B, today's adopted filter. It scores **48.4** on the choosing planets and **47.2** on D1's new planets. Those are different draws, so 48.4 to 47.2 is not a real drop.

## Where the lost planets are (RS-039 A3, choosing planets, points of P)
| Pool | Points | What we know now |
|---|---|---|
| Too faint (no scored crossing at 7 or more) | 23.4 | D1's notch mix failed on new planets (+1.1). Test A stopped linear filters. Short-binary light subtraction failed (024, 0 of 2). Stacking crossings adds under 1. D2 lowers the threshold: NO RESULT YET |
| Detected, but held below tier 1 | 16.7 | At most 15.9 on new planets if every blocking check is released (test C), and 64 of 149 held planets need two or more released. One learned score gave about nothing (S0). Releasing holds adds more alarms than the limits allow. Wobble, pointing and sky background failed or gave nothing to use. T167's pixels: UNCLEAR, counted as a FAIL (7:22 am) |
| Never scored: the eclipse mask | 5.3 | FIX 101's M4 design lost 5.6 points. M2 is one of the hold releases blocked by alarms |
| Never scored: no safe windows | 4.1 | Majority rule: NO (A14). One-neighbour rule: about 0.1 to 0.6, and the QLP alarm rule LIKELY blocks it |
| Never scored: other (usable but not scored 1.4, too little data 0.8) | 2.2 | about 10.2 of the 11.6 never-scored points have no usable data in any crossing (RS-039 A1) |

A perfect detector on this light reached about 84 at most, and only with white noise, full depth and no vetting losses. Fixing one pool is not enough. For 75 we would need more than 20 extra points, spread over several of these pools.

**My estimate (UNCERTAIN, a sum of judgements and not a forecast):** one-neighbour windows 0.1 to 0.6, stacking under 1, D2 about 0 to 3 (a guess: D1's lower threshold with the notch gave +1.1 on new planets). The total is P about 48 to 52. D1 is no longer in this sum. This replaces the 22 Nov estimate of 51 to 55 (`rs041/P75-REESTIMATE-2026-11-22.md`), which still counted D1.

## What each result leads to (written before either result)
1. **D2.** It must pass all its rules (a to g) on new planets. The second program must agree, and Codex's 033b review must find no fault.
   - Pass: D2 becomes the next version's proposal. It needs two keys and Ahmed's yes before it is adopted or frozen. The new base is D2 on its own draws. No second change is added until its effect is known.
   - Fail: B stays. No more threshold variants on the same idea (that would be choosing by results).
2. **T167.** A pass needs all four pass rules on G3, in one scoring.
   - Pass: write a full bench first. It needs fresh planets, pixel files for every held event (priced first; the trial's 410 cutouts were 7.75 GB), the normal limits (174 real, 79 upside-down), and fixed rules. The pass alone changes nothing.
   - Fail or UNCLEAR: close the pixel route for these hold checks. Then no tested separator is left for the held pool. T34 (the step check) stays closed, because F4 already has its price and T167 was its better separator.
3. **If both D2 and T167 fail:** the known ideas are used up. Do not build another version of a failed idea. Continue only with a new idea that passes a small written test first.

## What could still be new (not started; each needs a small test first)
- **Non-linear search.** Test A does not cover it. ExoVeil (learned, quiet Kepler stars) shows no gain at our depths. A fair small test on our stars would match false alarms and use planted planets. Nothing we read supports a gain, so this is UNCERTAIN and not the first choice.
- **Our own pixel light (T169, added 4:18 am, rules written before its download).** Better light could add at most about 3 to 8 points of P (upper bound; ignores alarms). It is a small test on 30 and 10 minute light, and I expected it to fail. **Update 4:28 am: T169 STOPPED before any real pixel (its made-up check missed its limit), so pixel light is NOT TESTED.** Only D2 and T167 are running results now. Better light stays the biggest untested idea. It needs T170 (Codex finds the 1.6% bias) and new rules first.
- **Other light, not other filters.** Sector 94 on of QLP looks quieter (T1, LIKELY). Older sectors have no better light in the versions we tested (TGLC, T16). Wake up when QLP reprocesses them.
- **A second meter for dip-only alarms.** The cross-star version did not work (W0). It would need a new idea first.
- **More stars** (the Census): not a gain in P. P and the number of stars multiply, so a better star list can matter as much as P. It is paused, because P 75 is the target (Ahmed, 23 and 30 Nov).

## The rule we wrote on 18 Nov
RS-039: *"if after Phases 0 and 1 the fresh-bench P is under 52, the cheap levers are spent; stop building and decide with Ahmed whether to run Census with the tool as it is."* D1's new planets gave about 48.3 (B 47.2 plus 1.1), so **the rule's condition is met**. Ahmed has since set P 75 as the only target, and D2 and T167 were already in tonight's plan he approved, so both finish under their fixed rules. I will not change the target or restart Census on my own.

**The decision for Ahmed, after D2 and T167:** (a) keep P 75 as the only target, with new ideas tested small first, or (b) set a lower written bar, freeze the best filter that passes, and use the time on more stars. **My view today is (b) if both D2 and T167 fail, unless T170 gives a sound pixel-light test first**, because the evidence says P 75 needs something we have not found. A pass in either could change that.

## Update, 30 Nov 2026, 7:22 am: T167 is UNCLEAR, which counts as a FAIL
- The plan's "Fail or UNCLEAR" branch applies: the pixel route for these hold checks is closed, no tested separator is left for the held pool, and T34 stays closed. T157's veto price (7:10 am) also closed all three of its options.
- D2 has not been read. If it fails too, step 3 of the plan applies: the known ideas are used up, and the decision in the last section is Ahmed's.
- T170 (Codex 039) can only explain T169's made-up bias. It does not test real pixels.

## Update, 30 Nov 2026, 8:07 am: T170 found T169's error
- The cause is the measurement's reference days (CONFIRMED on made-up pixels; Claude's arithmetic agrees on the main part). It has a fix on made-up pixels. **T169 stays stopped, and pixel light is still NOT TESTED on real stars.**
- **There is no sound pixel-light test yet.** Codex lists 10 issues that must be settled first. T171 is the new task, and only its rules come next. So T170 has not led to the sound test that the last section asks for. Work on T171 waits for Ahmed's decision.

## Correction, 30 Nov 2026, 2:53 pm, before D2 was read: "more stars" is not ready to start
- **CONFIRMED (`census_union/ready_pool_periods.py`, catalogue periods only):** all 495 stars in the "could be ready" Census pool are **5 to 7 day** binaries (5.0001 to 6.999, median 5.94). **None is over 7 days.** Nobody had put this fact next to the choice.
- **Why it matters:** RS-011 (4 Nov) gives binaries under 7 days a planet chance near zero, because Kepler found no transiting circumbinary planet around a binary faster than 7 days (Hamers et al. 2016; only the abstract was confirmed, in RS-010, and it was not re-read today). That does not prove that none exist.
- **The old estimate of 3,000 to 5,000 stars needs our period finder, which failed on 30 Nov** (23 of 73 scored stars right; 85% was needed). That estimate is not a working route now. The CALNet and Gaia pools may still hold slow binaries, but we can't name or search them without good periods.
- **The 59% to 76% chance at 3,000 stars is for a pool we don't have.** At its planet rate, 495 stars would give 14% to 21%. That rate does not fit 5 to 7 day binaries, so it is not a forecast. It is LIKELY too high for them.
- **So option (b) is now: (1)** write a lower bar first and freeze the best filter that passes. **(2)** Use it for the planned G1 re-search (549 stars, still blind), after its preparation and Ahmed's go. G1 was searched before, so these are not new stars. **(3)** Find a source of periods for slow binaries. Gaia DR4 is due on 2 Dec, but DR3's periods were unreliable in our check (10 of 37 agreed). DR4's must pass a test written first. Whether DR4 helps is NOT TESTED.
- **My view, replacing the one above:** if D2 fails, I still lean towards (b) over chasing P 75 with no route. But (b) is a G1 re-search and a period problem. It is not thousands of stars that we can search now. This correction does not change D2's rules, and the choice is Ahmed's. No Census work was started.

## Update, 30 Nov 2026, 3:02 pm: D2 was read, and it FAILS (rule f, by 0.01 points)
- The "Fail" branch applies: B stays, and there are no more threshold variants chosen from these results. T167 counts as a fail too, so step 3 applies. The choice is Ahmed's.
- D2 still gained +2.78 points on new possible planets, with alarms inside the limits. Rule f counted 14 Saturn-like draws that are too deep to be planets on their stars, and the cap holds those on purpose. That explains the fail but does not change it. **T172** is the only follow-up filed: one repeat of the unchanged D2 under new rules written first, on his yes.
- **My recommendation:** stop using P 75 as the only target. Set a lower bar that counts realistic planets only, and write it before any new result. Allow T172 once under those new rules. If D2 passes, it becomes the proposal for the next version (two keys and his yes). If it fails, freeze B if B meets the new bar. Then prepare the G1 re-search, which needs its own go, and look for good periods for slow pairs.
