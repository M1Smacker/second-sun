# T185: what our nulls measured (methods and sensitivity note), 3 Dec 2026

Claude, adopted from Donnie pass 7 section 7 (`research/DONNIE-AUDIT-7-2026-12-03.md` line 179 on) after a second-reader check against the committed result files. Private notebook text; no outward use without two keys and Ahmed's yes.

**Plain line:** two frozen searches found no excess of dips over the upside-down control. That is a statement about event counts and about how sensitive the search was. It is NOT a limit on how common circumbinary planets are.

## What was tested
- **G3** (`G3-PREREGISTRATION.md`, `G3-RESULT-2026-11-04.md`): new TTC eclipsing binaries, Pbin > 7 d, Tmag 13.5 or brighter, not on earlier lists. Vesper 0.8.1, one shot. 612 stars listed, 611 searched, 4,080 star-sectors read (3,425 star-sectors scored; different units, both called "star-sectors"). 784 of 5,634 product reads had no safe windows and were not searched.
- **Re-search 1 (R1)** (`R1-PREREGISTRATION.md`, `R1-RESULT-g2.txt`, `R1-RESULT-g3.txt`): the held-out G2 and G3 stars again, only on light the changed eclipse mask newly kept. It revisits stars; it adds no new hosts. Compared against the real-to-upside-down share on the 704 design stars, stratified by binary period.

## Results (checked by Claude against the files; all CONFIRMED)
| Readout (bar 7) | Real / upside-down | Expected real | Chance of at least the observed | File, lines |
|---|---:|---:|---:|---|
| G3 cleaned light | 18 / 31 | 23.5 | 0.896 | G3-RESULT 17 to 25 |
| R1 G2 recovered light | 32 / 13 | 27.9 | 0.3141 | R1-RESULT-g2 10 to 16 |
| R1 G3 recovered light | 16 / 6 | 14.9 | 0.4071 | R1-RESULT-g3 10 to 16 |

Every verdict: NO EXCESS (rule needed 0.01 or less for G3, 0.005 or less for R1, at bar 7). Independent Poisson re-derivation of the G3 column (my script, not the frozen code): 0.896, 0.977, 0.988 at bars 7, 8, 10 match; bar 12 gives 0.884 against the filed 0.881. Corrected 3 Dec 2026 (Donnie 014, re-checked): not a method difference; the printed expectation 5.1 is rounded, and a true value of about 5.0685 gives the filed 0.881.

## Sensitivity (what the null can and cannot say)
- G3 false alarms: 32 upside-down tier-1 in 3,425 star-sectors = 9.34 per 1,000 (filed 95% 6.39 to 13.19), mark 8 or fewer: FAIL as filed.
- G3 one-sided 95% upper limit: about 8.5 extra real dips above noise at bar 7 (an event count, not a planet count). The run had 80% power for an excess of about 19.6.
- G3 planted-dip recovery, tier 1, pooled K 8 to 14: 4 h 33.8%, 8 h 43.7%, 14 h 40.0%, 20 h 24.6%. Read as depth (filed mapping): about 1,000 ppm 3%, 2,300 ppm 6%, 4,000 ppm 17%, 10,000 ppm 60%.
- R1 G2: in this reference setup, significance at bar 7 would have needed about 73 real events against about 27 expected (2.7 times). This is a detection threshold, not a confidence exclusion or an occurrence bound (wording corrected 3 Dec 2026, Donnie 014).
- These recoveries were measured on planted dips in searched light. They do not include star selection, geometry (how often a planet transits at all), or light that was never searched (the 784 empty reads, the eclipse mask before R1). G3 has no real positive control.

## What we must not say
- Not "circumbinary planets are rare" or any rate or upper limit on occurrence.
- Not "no planets in these stars".
- The 25.4% at 95% ideal-case figure in the build queue is a planning number from arithmetic (E 0.81 + 0.37), not a result.

## Still open
- A second, outside reader rebuilding these counts from the committed aggregates (Donnie's suggested kill test) has not been done. Codex or Donnie can do it from the files named above alone.
- Event-count units across G2 and G3 (1,536 vs 1,974; 4,796 vs 12,261) are not reconciled (FIX queue).
