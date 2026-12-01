# T173 trial of the machinery: our side works, the mono-cbp bump check FAILED (Claude, 1 Dec 2026, 4:46 pm; trial run 4:38 pm)

**The real test is ON HOLD. No real light has been given to mono-cbp, no tool has been scored, and the final rules are not committed.** Ahmed stopped the diagnosis by 4:42 pm. Nothing is running (checked at 4:45 pm). Resume only when Ahmed says so.

- `compare.py selftest`: 15 of 15.
- `smoke.py petrova` (6 design stars outside the sample, no score printed): our light is identical to `x4_faint.prep` in 70 of 70 cases. The made-up planet changed the light in 25 of 35 files; I did not check why the other 10 did not change. One star's result saves properly.
- `smoke.py mono` (made-up light, 3 workers, written limit: at most 2 of 10 bumps found, with **no cuts and no strength limit**): no errors, and the folder was removed. The error rule gave 0.981 to 1.002 of the true noise.

| Light | Clear dips | Bumps | Noise events after the cuts (SNR 5 or more) | |
|---|---|---|---|---|
| 30 min | 10 of 10 | **6 of 10** | 0 | FAIL |
| 10 min | 10 of 10 | 1 of 10 | 0 | pass |
| 200 s | 10 of 10 | **3 of 10** | 0 | FAIL |
| 2 min | 10 of 10 | 1 of 10 | 0 | pass |

The trial output was printed on the screen, not saved to a file. These numbers are copied from it.

**Partial diagnosis (`bump_why.py`, stopped; 2 of 8 lines in `bump_why.partial-stopped.out.txt`):** for a sharp 10,000 ppm bump in 30-minute light, there was an event near it in 12 of 20, and none passed the length and dependence cuts. All were 6 to 7 hours from its middle (its edge is at 5 hours), with strengths of 0.98 to 2.86. The same noise without the bump gave 0 of 20. At 3,000 ppm, it was 0 of 20. **A LIKELY cause is the smoothing making a small dip beside a big bump, but that is NOT SHOWN.** The sloped and 10-minute cases did not run.

**When resumed:** finish that diagnosis. Do not loosen the written smoke limit to make it pass. Decide from its cause whether a new check, written before its run, should use the same cuts and strength limit as the real comparison. Then finish the rules and commit them with the script before any real score. The stopped run left its temporary folder, `data/t173-why-3536`.
Sample counts (no scores): 160 stars (32 in each of the five period bins), 415 planets (136 on T 12 to 14 stars), 6,135 files, 3,304 planted light curves, and 18,878 runs for each tool. The time estimate of 2 to 3 hours is a guess.
