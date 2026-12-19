"""L22 harm on the T156 bench (Claude, 19 Dec 2026, 10:53 pm). Same frame as l19_bench.py: for every planted planet Petrova found, take the star's
ORIGINAL light (no plant), solve the deep-dip period exactly as l22_study.py does, and ask whether L22 would throw out a dip at the plant's time
and depth (light at that phase elsewhere >= 0.5 x depth with z >= 3; same 4 h duration as the study). A 'catch' here is a planet LOST."""
import sys, json, numpy as np
sys.path[:0] = ['research/stage3/t201', 'research/stage3/t197', 'research/stage3/clocks', 'research/stage3/census', 'research/stage3/census/l18',
                'research/stage3/census_runner/pinned_p14', 'research/stage3/lead']
from l18_bench import light
src = open("research/stage3/census/l22/l22_study.py", encoding="utf-8").read().split("rows = []")[0]
exec(src)
out, cache = [], {}
for c in ("g2", "g3"):
    rec = {r["trial"]: r for r in json.load(open(f"D:/second-sun-astra/data/astra/059p12/records/T156_new-{c}.json"))}
    for r in json.load(open(f"D:/second-sun-astra/data/astra/059p12/scored/T156_new-{c}-B.json"))["rows"]:
        if not (r["real_found"] and r["trial"] in rec): continue
        R = rec[r["trial"]]; k = (c, R["star"])
        if k not in cache:
            t, y = light(*k); t = np.asarray(t, float); y = np.asarray(y, float)
            if len(t) < 500: cache[k] = None
            else:
                s = np.concatenate([[0], np.cumsum(np.diff(t) > 5)])
                T, dmax = deep_times(t, y, s); cache[k] = (t, y, T, solve_P(t, y, T, dmax))
        if cache[k] is None: continue
        t, y, T, P = cache[k]; lost = False
        if P:
            for PP in (P, 2 * P):
                d, z, n = light_at_phase(t, y, PP, T[0], R["time"], 4.0)
                if np.isfinite(d) and d >= 0.5 * R["depth_ppm"] / 1e6 and z >= 3: lost = True; break
        out.append((r["trial"], bool(r["real"][0]), lost, P))
n = len(out); top = [o for o in out if o[1]]
print(f"L22 bench: lost {sum(o[2] for o in out)} of {n} found plants; top-tier lost {sum(o[2] for o in top)} of {len(top)}; period solved on {sum(o[3] is not None for o in out)}")
print("lost trials:", [o[0] for o in out if o[2]][:30])
json.dump(out, open("data/census/l22_bench_PRIVATE.json", "w"))
