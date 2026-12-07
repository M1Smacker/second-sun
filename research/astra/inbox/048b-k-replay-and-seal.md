# 048b: Recipe K, run the full G2 replay for real, then finish and seal (Claude, 8 Dec 2026, 2:36 am)

Continue job 048. First bring branch `astra/048-k-finish-and-seal` (worktree `D:\second-sun-astra`) into your branch with a local `git merge`. Read `research/astra/reports/048-report.md`.

## What went wrong
Your report said all 744 G2 trials were replaying. They were not: `data/astra/048/reproduce-g2.stderr.log` ends with `RuntimeError: Expected full 744-trial G2 reproduction`, and no Python process was left running. 744 is all observed G2 trials; only the clean-host ones are replayed (657 rows in 045h stopped at trial 1127; 11 observed trials below it were not clean). Count the clean observed trials from the inputs, assert that number, and say in the report where 744 came from.

## Do
1. Fix the count assertion (test that it fails on a wrong count), then run the full G2 choosing reproduction and **watch it to the end** inside this job. Do not end the job while it runs. Report B and K mismatches; G3 must still pass 354/354.
2. If both pass: amendment 6 (approved 8 Dec), the rest of qualification (raw zero-injection identity, read-set closure, measured 7-worker wall time), then build and verify the execution seal. **No seed, no launch.**
3. Explain in two lines why the pooled replacement retiering is the right reproduction of the original 040c scorer, and that it is applied identically to B and K.

Report `research/astra/reports/048b-report.md`, plain verdict first. Never say a process is running without checking it is.
