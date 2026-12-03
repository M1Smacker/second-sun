r"""T175 follow-up (Claude, 3 Dec 2026, 8:14 pm): of the planets B misses, how many do the 023 configurations recover? Counts only.
Config order in combined-planets.json real[]: B, B+C96, B+DS, B+C96+DS, B+C96+M1, B+C96+M2, B+C96+DS+M1, B+C96+DS+M2 (023 report table)."""
import json, collections
names = ["B", "B+C96", "B+DS", "B+C96+DS", "B+C96+M1", "B+C96+M2", "B+C96+DS+M1", "B+C96+DS+M2"]
c = json.load(open("D:/second-sun-astra/data/astra/023/combined-planets.json"))
n = len(c); found = [sum(r["real"][i] for r in c) for i in range(8)]
print("planets", n, "found per config:", dict(zip(names, found)))
for i in range(1, 8):
    gain = sum(r["real"][i] and not r["real"][0] for r in c); loss = sum(r["real"][0] and not r["real"][i] for r in c)
    print(f"{names[i]:14s} vs B: +{gain} -{loss}")
print("M2 vs M1 (both on B+C96): +", sum(r["real"][5] and not r["real"][4] for r in c), " -", sum(r["real"][4] and not r["real"][5] for r in c))
print("M2 vs plain B+C96: +", sum(r["real"][5] and not r["real"][1] for r in c), " -", sum(r["real"][1] and not r["real"][5] for r in c))
