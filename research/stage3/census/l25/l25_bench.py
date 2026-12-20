"""L25 harm on the T156 bench (Claude, 20 Dec 2026, 6:51 am). Same frame as l22_bench.py (059p12 found plants, the star's ORIGINAL light,
deep dips from the study's deep_times on gap-defined segments). A plant is LOST if the L25 offset rule (see l25_offset.py) flags it at the
plant's time and depth."""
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
                s = np.concatenate([[0], np.cumsum(np.diff(t) > 5)]); T, dmax = deep_times(t, y, s)
                cache[k] = (t, y, np.array(T), 1.4826 * np.median(np.abs(y - np.median(y))))
        if cache[k] is None: continue
        t, y, T, sd = cache[k]; lost = False; c0 = R["time"]
        if len(T) >= 2:
            j = int(np.argmin(np.abs(T - c0)))
            if 0.3 < abs(T[j] - c0) <= 60:
                off = c0 - T[j]; hw = 4.0 / 2 / 24; far = np.abs(t - c0) > 1.0; vals = []
                for i, Ti in enumerate(T):
                    if i == j: continue
                    m = far & (np.abs(t - (Ti + off)) < 0.8 * hw)
                    if m.sum() >= 3: vals.append((np.median(y[m]), m.sum()))
                if len(vals) >= 2:
                    d = 1 - np.mean([v for v, _ in vals]); err = sd * 1.25 * np.sqrt(sum(1.0 / k2 for _, k2 in vals)) / len(vals)   # FIX 147
                    lost = bool(d / (R["depth_ppm"] / 1e6) >= 0.5 and err > 0 and d / err >= 3)
        out.append((r["trial"], bool(r["real"][0]), lost))
n = len(out); top = [o for o in out if o[1]]
print(f"L25 bench: lost {sum(o[2] for o in out)} of {n} found plants; top-tier lost {sum(o[2] for o in top)} of {len(top)}")
print("lost trials:", [o[0] for o in out if o[2]][:30])
json.dump(out, open("data/census/l25_bench_PRIVATE.json", "w"))
