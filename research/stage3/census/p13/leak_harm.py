"""Harm of the repeat rule (Claude, 17 Dec 2026): put a fake planet-like depth at random times in the same stars' real light (no injection: the
question is only whether the OTHER orbits already dip there), with depths drawn from the T156 bench plant depths. Flag rate = random-time harm."""
import sys, glob, json, numpy as np, pandas as pd
sys.path.insert(0, "research/stage3/census/p13"); import importlib.util
spec = importlib.util.spec_from_file_location("L", "research/stage3/census/p13/leak_study.py")
src = open("research/stage3/census/p13/leak_study.py", encoding="utf-8").read().split("R = []")[0]; ns = {}; exec(src, ns)
D = []
for c in ("g2", "g3"):
    D += [r["depth_ppm"] for r in json.load(open(f"D:/second-sun-astra/data/astra/059p12/scored/T156_new-{c}-B.json"))["rows"] if r["real_found"]]
D = np.array(D); rng = np.random.default_rng(17); H = []
for tic in ns["T"].tic.unique():
    k = ns["C"].get(int(tic)); t, y = ns["load_all"](int(tic))
    if k is None or len(t) < 200: continue
    P = float(k.P)
    for c in rng.choice(t, 20):
        dep = rng.choice(D); hit = "none"
        for lab, PP in (("P", P), ("2P", 2 * P)) + tuple((f"P/{n}", P / n) for n in range(2, 7)):
            f = ns["repeat"](t, y, c, PP, 0.4 * 4 / 24, dep)
            if f == f and f >= 0.3: hit = lab; break
        H.append((tic, dep, hit))
H = pd.DataFrame(H, columns=["tic", "depth", "hit"])
print("random times", len(H), "stars", H.tic.nunique())
print("flag at P only:", f"{100*(H.hit=='P').mean():.2f}%", "| any period:", f"{100*(H.hit!='none').mean():.2f}%")
for lo, hi in ((0, 2000), (2000, 5000), (5000, 10000)):
    s = H[(H.depth >= lo) & (H.depth < hi)]; print(f"plant depth {lo}-{hi}: n {len(s)}, flag P {100*(s.hit=='P').mean():.1f}%, any {100*(s.hit!='none').mean():.1f}%")
