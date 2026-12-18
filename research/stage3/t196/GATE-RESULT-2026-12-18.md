# Neural network (T196 v1) on the T156 bench, 18 Dec 2026, 3:40 pm
Windows: every plant Petrova 1.4 found (886; 519 top tier), cut from the bench files with the plant's own sector T0 (gate_windows.py). Scored by gate_score.py: model trained on one fold of set_v1, threshold = score keeping 95% of that model's held-out plants.

| Model | Found plants rejected | Top-tier plants rejected |
|---|---|---|
| trained on fold 0 | 87 of 886 (9.8%) | 18 of 519 (3.5%) |
| trained on fold 1 | 117 of 886 (13.2%) | 36 of 519 (6.9%) |

Dev (train_v1_result.json, for comparison): real tier-1 rejected 80 of 144 and 161 of 216; upside-down tier-1 rejected 3 of 24 and 7 of 36.
Reading: bench plants lose 3.5 to 6.9% at top tier (dev promised 5%), so the threshold carries over to the bench. Cost: 18 to 36 top-tier plants. Gain: 56 to 75% of real tier-1 alarms removed, but 12 to 19% of upside-down tier-1 also removed, so part of the cut is not separation.
Not adopted. Under the plant-loss rule (17 Dec) both numbers go to Ahmed. Also lost 2 hours: the waiter loop matched its own command line ("[g]ate_windows" inside the log path); fixed by running the score directly.
