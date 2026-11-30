r"""T172 planning only (Claude, 30 Nov 2026, AFTER D2's result): how likely would one repeat of the same D2 be to meet rule a (at least +2.0
points, 95% whole-star interval above 0) and rule f on possible planets only (change not below 0)? It reads D2's saved scores only. It
draws no new planets, changes no verdict and chooses no setting.
Method: the forecast is centred on D2's result. Whole stars are redrawn to get the standard error (SE). A repeat is then drawn as
normal(result, SE x sqrt 2), because both the first result and the repeat are noisy. A second column halves the effect, to show what
happens if D2's result was partly luck. The repeat uses the same star pool, so star-to-star noise is LIKELY overstated, not new.
Run: .venv\Scripts\python.exe -I -B research\stage3\d2\t172_power.py"""
import csv, json, math, pathlib
import numpy as np
A = pathlib.Path("D:/second-sun/data/astra/033")
load = lambda p: json.load(open(p, encoding="utf-8"))
rad = {}
for r in csv.DictReader(open("D:/second-sun/targets/host_radii_g2_g3.csv", encoding="utf-8-sig")):
    try:
        x = float(r["radius_rsun"])
    except ValueError:
        continue
    if math.isfinite(x) and x > 0:
        rad[r["set"], int(r["tic"])] = x
rng = np.random.default_rng(2026113099)
phi = lambda z: 0.5 * (1 + math.erf(z / math.sqrt(2)))
est = {}
for phase in ("fresh_new", "T156_new"):
    rows = []
    for c in ("g2", "g3"):
        rec = {r["trial"]: r for r in load(A / "records" / f"{phase}-{c}.json")}
        B, D = ({r["trial"]: r for r in load(A / "scored" / f"{phase}-{c}-{v}.json")["rows"]} for v in ("B", "D2"))
        for k in B:
            r = rec[k]
            poss = (c, r["star"]) not in rad or r["depth_ppm"] <= 1e6 * min(1, (0.2009 / rad[c, r["star"]]) ** 2)
            if poss and (phase == "fresh_new" or (3000 <= r["depth_ppm"] <= 6000 and 6 <= r["duration_h"] <= 12)):
                rows.append(((c, r["star"]), r["bin"], int(D[k]["real"][0]) - int(B[k]["real"][0])))
    stars = sorted({r[0] for r in rows}); ix = {s: i for i, s in enumerate(stars)}
    who, b, d = np.array([ix[r[0]] for r in rows]), np.array([r[1] for r in rows]), np.array([r[2] for r in rows], float)

    def change(w):
        return 100 * np.mean([(d * w)[b == k].sum() / w[b == k].sum() for k in range(5)])
    point = change(np.ones(len(d)))
    boot = [change(w[who].astype(float)) for w in rng.multinomial(len(stars), np.full(len(stars), 1 / len(stars)), size=4000)
            if all(w[who][b == k].sum() > 0 for k in range(5))]
    se = float(np.std(boot))
    est[phase] = (point, se)
    print(f"{phase}: {len(d)} possible planets, change {point:+.2f}, SE {se:.2f}")
for name, f in (("centred on D2's result", 1.0), ("centred on half of D2's effect", 0.5)):
    (a, sa), (t, st) = est["fresh_new"], est["T156_new"]
    need_a = max(2.0, 1.96 * sa)
    pa = phi((a * f - need_a) / (sa * math.sqrt(2)))
    pf = phi((t * f - 0.0) / (st * math.sqrt(2)))
    print(f"{name}: rule a {100 * pa:.0f}%, rule f {100 * pf:.0f}%, both if independent {100 * pa * pf:.0f}% (the other rules are not included)")
