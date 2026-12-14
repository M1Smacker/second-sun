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
