# Petrova 1.1: what is on the table (Claude, 14 Dec 2026, 6:16 pm). Decision is Ahmed's; nothing is frozen.

Baseline Petrova 1.0 (frozen, bcd29c7aabb0): T156 planted planets found 888 of 1,986 (44.7%); saved-bench real alarms 174, upside-down 79.

| Piece | Planets found (same 1,986 plants) | Real alarms | Upside-down | Status |
|---|---|---|---|---|
| A. Builder clock windows (rebuilt clocks, FIX 126 loader) | 883 (-5, -0.6%) raw-light run | 148 (-15%) | 79 | MEASURED |
| B. A + T197 secondary windows | not run on raw light | 136 | 79 | saved-bench only; P expected 46.99 vs 47.75 for A: worse, not recommended |
| C. FIX 127 repeat lane on 30-min light | running (data/astra/059f) | to score | to score | STUDY RUNNING |
| D. T204 phase seed (builder v1b) | not run on raw light (P expected 47.72 vs 47.75 saved bench) | 145 | 79 | MEASURED on saved bench: neutral |

Tree rule: a Petrova change counts only if T156 shows more planets caught without more upside-down alarms. A fails the first half (883 < 888): it is a vetting-load trade, not a gain.
Claude's lean: use A as a Census vetting aid (fewer alarms to check by eye), keep 1.0 as the counted filter until C and D are measured; freeze 1.1 only if C or D adds planets.

## Option C measured (7:02 pm): FIX 127 study arm (059f, patch confirmed in the copy: bin = max(wp/3, 0.5 h, 3 x cadence))
T156: 888 -> 887 (g2 789 -> 788, g3 99 -> 99; lost 1, gained 0; the lost plant is an 11 h, 8,489 ppm single crossing on TIC 233120979, trial 475). No gain: the dead repeat lane is real but the bench planets do not sit where it matters. Under the Tree rule (more planets, not more alarms) C is NOT adopted for 1.1; FIX 127 stays open as a correctness fix to fold into any later version that changes petrova_mask anyway. Option D (v1b) was also neutral; FIX 123 arm running (059g).

## FIX 123 measured (7:33 pm; 059g arm, Donnie's finite-score-first patch in detect_v2 and stage2_search)
T156: 888 -> 888 (g2 789, g3 99; lost 0, gained 0). Identical: no bench planet's box score was infinite. Correctness fix with no measured effect; not a 1.1 reason on its own; keep for the next version.

## FIX 114 arm launched (7:33 pm; 059h, true secondary phase in c5 and eclipse overlap)
Reason: the census-runner control showed the frozen c5 flagging TIC 172900988 b's best transit (phase 0.509, true secondary 0.605); 194 of 537 design clocks have the c5 zone on empty orbit. Patch unit-checked (0 changes on 4,000 points where the secondary is at 0.5).

## FIX 114 measured (8:18 pm; 059h vs 059g, same plants)
T156 plant level: 888 -> 888 (lost 0, gained 0). Event level (11,411 events): c5 changed on 510. Planted-transit events (recovered): real light 65 up to 1A / 5 to 1B, 6 down, 3 to tier 3 (net +61 promoted); upside-down light 16 up, 8 down (+8). Background events (not planted): real +1 up / 1 down, upside-down +1 up / 2 down: alarm-neutral. Why no plant gain: every plant whose transit was promoted was already found by another transit or still fails the plant-level holds. Verdict: correct physics, alarm-neutral, more planted transits at top tier, no measured plant gain on T156. Keep for the next version (with FIX 123); not a 1.1 reason on its own. Matters most for single-transit Census stars, where one transit is the whole planet (TIC 172900988 b control). Table: research/stage3/fix114_tier_changes_2026-12-14.txt.

## Arm A run 3 (8:34 pm; clock mask with v1c clocks)
T156 887 (frozen 888; run 2 with v1 clocks 883). v1c wins back 4 of run 2's 5 lost plants, loses none. Mask cost now about 1 plant. research/stage3/clocks/ARM-A-RUN3-2026-12-14.md
