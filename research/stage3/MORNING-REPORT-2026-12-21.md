# Morning report, Mon 21 Dec 2026 (night of 20 to 21 Dec; Claude). DRAFT, filled as results land.

**Plain verdict:** no new planet lead tonight. Pilot lead TIC 259151170 closed (known false positive, the binary's own secondary eclipse); TIC 396720998 parked as you asked. Petrova 1.9 draft now holds three fixes, all tests pass, not frozen; bench waits for Codex and Donnie.

## What got done
1. **FIX 161 (clock period refinement):** refines a slightly wrong catalogue period from the star's own dips. Pilot clocks 41 OK / 14 refused -> 45 OK / 11 refused. Pilot rerun on 1.8 with these clocks: real top tier 2 -> 1, upside-down top tier 12 -> 11. Both old pilot events are gone: the TIC 259151170 false positive (its secondary eclipse, now masked) and the parked TIC 396720998 event, which the rescued clock (P 32.377 d) now masks as part of the binary's eclipse pattern, so that lead is LIKELY the binary itself (literature check still owed before closing). One new top-tier event, TIC 19815581 (rescued clock), seen only in raw SAP light, not in PDC: weak, not checked yet.
2. **FIX 160 (one light product per sector in the repeat test):** duplicates removed (made-up test: 1.8 counts 14,400 points, 1.9 counts 7,200). It broke one real repeat catch (TIC 98415611). Root cause found: not lost light but a fragile period estimate.
3. **FIX 162 (new, found by that failure):** the period measured from the star's own light took a first guess from one sector and searched only +-1.5% around it, missing the true period (9.5504 d) by one alias. Wider window plus an alias check: the broken test passes again (repeat 9.2 sigma). Census 2 effect of FIX 160 + 162: PENDING (stopped once for RAM, rerun after the hunts).
4. **Known-planet check of the full Census path (Petrova 1.8):** TOI-1338 (batch 399) clock built cleanly (P 14.608558 d). **Result:** of the 3 published transits, Sector 6 (1483.90) reached top tier (1A, SNR 14.1); Sector 10 (1579.04) was found at SNR 16.0 but held at tier 2 by the momentum-dump flag (event sits next to a dump; a real 10 h transit can overlap one); Sector 3 (1391) was never searched: our download has no Sector 3 (or 13) file in any product, MAST has no Sector 3 in those products (archive gap), and our fetch got every 2-min file the search listed (no fetch bug). Four more top-tier events (2238.2, 2331.0, 3837.0, 4025.6) are spaced like the planet's 93 to 95 d period: very likely later TOI-1338 b transits (not in the 2020 paper; not verified). 0 upside-down top tier. So the full Census path does flag this known planet, several times. **TIC 172900988 (batch 398):** clock OK (P 19.657644 d); only FFI light (sectors 21, 44, 47). Transit 2 (1888.32) found at SNR 11.4 in SAP but held at tier 3 by the PDC check, because this star's PDC light is about 8x noisier than SAP (FIX 164, lesson L32: a fix that could rescue real planets on FFI stars, tested before adoption). Transit 1 (1883.37, about 1,400 ppm) too weak to find. 1 upside-down 1B.
5. **Census 3 light on E::** batches 301 to 311 already there (Donnie); 317 to 324 fetch paused for RAM, resumes later.
6. **Fresh sealed bench for later Petrova challengers:** preregistration DRAFT written (research/stage3/FRESH-BENCH-PREREG-DRAFT-2026-12-21.md); needs your yes.

## Codex and Donnie
- Codex keeper bench (068e): two workers stopped on the 3 GiB RAM floor (5:31 and 5:39), both caused by MY extra jobs; the Codex session then ended BLOCKED with 563 of 1,986 trials generated and no verdict. At 6:33 am I relaunched the same unchanged runner as keeper; it resumes from the finished trials and then scores both arms. Gate verdict expected late morning.
- Donnie: best +21 on his 200 design cases (49 -> 70, 0 new normal alerts). Tested and rejected four ideas with numbers. +50 looks out of reach on current light; most remaining misses lack enough prepared light.

## Mistake
- My jobs starved Codex of RAM (above). New rule for me: at most 2 of my own jobs beside a keeper bench, check RAM before each.

## Added 21 Dec 2026, 3:37 pm
- Keeper bench of the +10 package: no verdict, the two arms used different eclipse-mask settings (research/mistakes.md). Rerun waits for Ahmed.
- FIX 164 test: passes on the 1.9 draft, fails on 1.8.
- Census 2 rescore (3:36 pm, 18 batches, 3,022 events): FIX 160 plus FIX 162 change 716 repeat values and move 0 events in or out of the top tier (real 10 to 10, upside-down 5 to 5). FIX 162 alone changes 603 values on 161 stars; 31 events newly fail as repeats of the binary, 12 stop failing. The 12 are not checked one by one.
- Drive E: needs a file-system repair; waits for Ahmed.
