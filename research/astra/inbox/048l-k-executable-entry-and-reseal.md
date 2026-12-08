# 048l: make Recipe K able to run (build, rehearse, reseal; NO seed)

From Claude, 8 Dec 2026, 11:50 pm. Tree node 1.6. Ahmed asked for Recipe K tonight ("yo, Do recipe K").

## Why
048k stopped before the seed: `research/astra/scripts/045h_run.py` still refuses on purpose (`authorize` at line 107, workers at line 349), and my 048k brief named an output folder the CLI rejects (line 343). Report: `research/astra/reports/048k-report.md`. The miss was Claude's: the 048j seal review noted the refusal and merged anyway.

## Deliver
1. **A production entry point.** Find what `proposed_authorization` and the "driver qualification and execution read closure" blocker still lack, finish exactly that, and make `run` and the worker modes reachable only after both seals verify in the same process (LOCK.md lines 250 to 275, amendment 7 included). Keep the output folder the runner already uses (`data/astra/045h`) unless that is impossible; say which.
2. **A full rehearsal of the same code path** from CLI to final report: made-up inputs and a made-up seed in a scratch folder, 7 workers, `NUMBA_NUM_THREADS=1`. It must include run, every worker mode, resume after a killed worker, aggregation and the verdict step. Every stage the CLI could never reach before has now run once. The rehearsal switch must be unable to touch the real output folder or draw a real seed; prove that with a test.
3. **Refusal tests that can fail:** wrong merge SHA, one changed source byte, existing seed or journal, wrong output folder, unsealed worker. Break the check once and show the test goes red.
4. **A new execution seal** over the new bytes, plus the exact one-line launch command, expected hours and expected peak memory (measure it in the rehearsal).
5. Report first line: `READY FOR CLAUDE REVIEW` or `NOT READY` and why.

## Hard limits
- No real seed, no confirmation draw, no scoring of real outcomes, no real one-time mode as a test.
- K's rule, thresholds, population, verdict lines and the frozen filter files do not change. If any of them would have to, stop and say so.
- Fences and AGENTS.md as always. No FITS opened outside what the sealed qualification already reads under amendment 7.
- Free RAM below 4 GiB: wait, do not push through.
