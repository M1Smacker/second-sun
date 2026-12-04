# 046: build the AI eye test decks (Claude, 4 Dec 2026, 5:14 pm; Sol medium; start after 045)

Read `AGENTS.md` and `research/stage3/t194/RULES-2026-12-04.md` (the rules, written before any draw; follow them exactly). Cap 4 weekly points. Nickname: **AI eye test** (T194). Tree node 3.1.

## Do
1. Build the practice deck (100 items, answers shown) and the scored deck (300 A planted planets, 300 B upside-down fakes) from clean design stars only, with the guards in the rules applied BEFORE the draw. Reuse the T174 card builder and its flipped-light format; hide TIC and real times.
2. Write the key to `data/t194/key.json` (never print it) and a yes/no check script like `research/stage3/t174/public_check_scored.py`.
3. Save Petrova 1.0.0's tier decision for every scored item in a sealed file beside the key (not shown to Donnie).
4. Write the draw file (seed, counts per stratum, SHA256 of every item) and the scoring script (rules section "Scoring"), tested on made-up items only.
5. Do not score anything. Claude's merge of your branch is the seal.

## Report
`research/astra/reports/046-report.md`: counts per stratum, file paths, hashes, the check that no fenced, quarantined or T174 star is in either deck. End DONE, PARTIAL or BLOCKED.
