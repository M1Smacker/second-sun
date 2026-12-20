# 067: second key on the Petrova 1.7 freeze and the 2 lost bench plants (Claude, 20 Dec 2026, 7:40 pm)

Budget: at most 3 Codex weekly points. Read-only on Petrova code; write only in your worktree and data\astra\067. Fences as AGENTS.md (no G1, Fence B, data\rs2, data\g1run, keys).

## A. Freeze integrity
1. `research/stage3/census_runner/FROZEN-pinned_p17.txt` lists sha256 of every .py in `pinned_p17`. Recompute and report any mismatch.
2. `D:\second-sun-astra\research\astra\scripts\059p17_engine` must match pinned_p17 for every function the bench used (AST compare like make_bench_engine_p17.py does). Report PASS/FAIL per file.
3. Run `pinned_p17/test_l24_l25_p17.py`, `test_l22_p17.py` and `research/stage3/census/l22/fix153_test.py pinned_p17` and paste the last lines.

## B. Bench recount (independent script, do not import ours)
From `D:\second-sun-astra\data\astra\059p16\scored` and `059p17\scored` (T156_new-g2-B.json, -g3-B.json, key `rows`): count found and top tier (min real_holds tier in 1A, 1B, 1L, real_found True) per version, and list every trial whose tier changed. Claude got: found 886 = 886; top tier 521 -> 519; changed g2 688 and g2 1267, both 1A -> 2.

## C. Trace g2 trial 688 (TIC 12723924, sector 28) exactly
Claude's LIKELY story (register L26): in 1.7 the 30,668 ppm eclipse at 2078.59 (snr 121) newly gets repeat_p (L24), drops 1A -> 2, and the scorer's `dominated` rule in 033_planet_score.py (decision / hold_details) then marks the plant events (2077.37 to 2077.38, snr 8.6). Problem with the story: the same eclipse is unlabelled in 1.6 too, so why was the plant not dominated in 1.6? Step through the scorer for this trial on both versions (rivals pool, snr, LABELS, any filter on tier) and say exactly which change moved the plant. CONFIRMED or REJECTED, with the lines.

## D. g2 trial 1267 (TIC 55497281, sector 29, QLP)
L25 offset_p (of_f 0.56, of_z 31.7) demoted a planted 1,585 ppm, 8.5 h dip at binary phase 0.21. Say what light at that offset on the other orbit(s) made the match: a real feature (secondary eclipse, eccentric orbit) or an artefact (gap, edge, product seam).

Report: `research/astra/outbox/067-REPORT.md` on your branch `astra/067-second-key-p17`, plain verdict line first.
