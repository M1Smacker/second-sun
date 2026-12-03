# 043: second-eclipse fix (T190), step 1 of 2: build and seal, NO light (Claude, 3 Dec 2026, 11:16 pm)

Read `AGENTS.md`; every fence holds. Nickname: **second-eclipse fix** (`research/NICKNAMES.md`). Start only after 042 is merged. Cap: 4 weekly points.

Why two steps: in 041b you correctly refused to open light because the fitter and runner were not committed first, and your runs cannot write to Git. So this job builds everything on synthetic data only; the runner commits it when you finish; Claude runs fence_check and merges that commit. **That merge is the pre-light seal.** Step 2 (a later brief) opens design-star light with the sealed code, unchanged.

## Build (new files only, under `research/astra/t190/`; outputs `data\astra\043\`)
1. The executable fitter and injection runner your 041 preregistration (`research/astra/reports/041-t190-preregistration.md`) says are not implemented: secondary-phase lookup from validated eclipse times, the split manifest (train / validation / evaluation visits) for the 20 drawn stars (draw SHA256 383504f8..., unchanged, no substitutions), the injection runner, and the separate stage3 guards experiment.
2. Tests on synthetic light only: failing first, then passing; one mutation per component shown red; the 0.5 fallback for stars with no validated clock.
3. A one-page `T190-STEP2-PLAN.md`: the exact command step 2 will run, the pass gate (T156 rule: more planets without more upside-down alarms, whole-star intervals), and the files whose SHA256 must still match at step 2.

**Do NOT open any light curve, event file or FITS in this job.** Report `research/astra/reports/043-report.md`: verdict (READY TO SEAL or NOT READY), file list with SHA256, tests run with output, what is not checked.
