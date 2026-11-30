r"""T175 part 1 (Claude, 30 Nov 2026; rules in FOUR-WEEK-PLAN-2026-11-30.md): why B misses choosing planets, split by star brightness.
Uses RS-039 A3's saved inputs and buckets unchanged, plus catalogue magnitudes of design stars. Old results only: no light, no new run.
A diagnosis, not a gain: the groups were seen before, the planets are not fresh, and brightness also goes with product and sector count.
Checks: A3's whole table (968 planets) must come back to 0.1 point, and the found rates must match 031's B by brightness.
Intervals: 4,000 whole-star bootstraps (seed 2026113017). Run: .venv\Scripts\python.exe -I -B research\stage3\t175\split_losses.py"""
import collections, csv, json, math
import numpy as np
H = "D:/second-sun/data/fable"
pc = {(p["camp"], int(p["trial"])): p for p in json.load(open(f"{H}/f2/planet-census.json"))}
cls = {(r["campaign"], int(r["trial"])): r for r in json.load(open(f"{H}/f1/f1_trial_classes.json"))}
best = {}
for camp in ("g2", "g3"):
    for l in open(f"{H}/f2/x4-{camp}.jsonl", encoding="utf-8"):
        if l.strip():
            for x in json.loads(l)["rows"]:
                if x["snr"] is not None:
                    k = camp, int(x["trial"])
                    best[k] = max(best.get(k, 0), x["snr"])
mag = {}
with open("D:/second-sun/targets/r1_targets.csv", encoding="utf-8-sig") as f:
    for r in csv.DictReader(l for l in f if not l.startswith("#")):
        if r["list"] in ("g2", "g3") and r["design_seen"] == "1":
            mag[r["list"], int(r["tic"])] = float(r["tmag"])

NAMES = ["found", "seen, then held back", "too faint (under 7)", "eclipse mask", "no safe windows", "other never scored"]


def bucket(k):
    p = pc[k]
    if p["found"]:
        return 0
    if best.get(k, 0) >= 7:
        return 1
    if k in best:
        return 2
    st = next((c for c in ("ok", "S", "M", "W", "L", "none") if p["k"].get(c, 0)), "?")
    return {"M": 3, "W": 4}.get(st, 5)


rows = []
for k, p in pc.items():
    if p["inP"] and cls[k]["cat"] != "above":
        star = (k[0], int(cls[k]["star"]))
        rows.append((star, p["bin"], bucket(k), mag[star]))        # a star outside the design list stops the script here
star = [r[0] for r in rows]
bins, buck, m = (np.array([r[i] for r in rows]) for i in (1, 2, 3))


def table(sel, w=None):
    w = np.ones(len(rows)) if w is None else w
    return np.array([100 * np.mean([(w * sel * (bins == b) * (buck == j)).sum() / (w * sel * (bins == b)).sum() for b in range(5)]) for j in range(6)])


whole = table(np.ones(len(rows)))
want = np.array([48.4, 16.7, 23.4, 5.3, 4.1, 2.2])
assert len(rows) == 968 and np.all(np.abs(whole - want) <= 0.1001), (len(rows), whole)
print("CHECK ok: RS-039 A3 comes back for all 968:", np.round(whole, 1).tolist())
groups = {"under 11": m < 11, "11 to 12": (m >= 11) & (m < 12), "12 to 14": (m >= 12) & (m < 14), "ALL BRIGHT (under 12)": m < 12}
assert sum(groups[g].sum() for g in ("under 11", "11 to 12", "12 to 14")) == 968
for g, b031 in (("under 11", 57.1), ("11 to 12", 69.5), ("12 to 14", 24.2)):
    got = table(groups[g])[0]
    assert abs(got - b031) < 0.06, (g, got, b031)
print("CHECK ok: found rates match 031's B for all three groups")
ids = {s: i for i, s in enumerate(sorted(set(star)))}
who = np.array([ids[s] for s in star])
W = np.random.default_rng(2026113017).multinomial(len(ids), np.full(len(ids), 1 / len(ids)), size=4000)
for g, sel in groups.items():
    pt = table(sel)
    bt = []
    for w in W:
        ww = w[who].astype(float)
        if all((ww * sel * (bins == b)).sum() > 0 for b in range(5)):
            bt.append(table(sel, ww))
    lo, hi = np.quantile(bt, [.025, .975], axis=0)
    n = int(sel.sum())
    print(f"\n{g}: {n} planets, {len({s for s, x in zip(star, sel) if x})} stars, per bin {[int((sel & (bins == b)).sum()) for b in range(5)]}")
    for j, name in enumerate(NAMES):
        print(f"  {name:22s} {pt[j]:5.1f}  ({lo[j]:.1f} to {hi[j]:.1f})")
    seen = pt[0] + pt[1]
    print(f"  a crossing at 7 or more, or found: {seen:.1f}; of those, kept {100 * pt[0] / seen:.0f}%")
