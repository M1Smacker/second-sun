r"""RS-053 (Claude, 1 Dec 2026): how many 'too faint' choosing planets could ready-made Eleanor light (sectors 1 to 26) reach at most?
Same method as rs048/t16_reach.py and the same saved inputs and buckets as t175/split_losses.py. Opens no light and makes no new run.
OPTIMISTIC: it assumes an Eleanor file exists for every crossing already scored in sectors 1 to 26 (existence and quality NOT checked),
keeps the old score if higher, and gives every such crossing the same made-up SNR factor. The factors are 'what if' values, NOT measured.
It cannot see crossings that were never scored. Reaching 7 is detection, NOT tier 1, so these are not P gains.
Run: .venv\Scripts\python.exe -I -B research\stage3\rs053\eleanor_reach.py"""
import collections, csv, json
import numpy as np

H = "D:/second-sun/data/fable"
pc = {(p["camp"], int(p["trial"])): p for p in json.load(open(f"{H}/f2/planet-census.json"))}
cls = {(r["campaign"], int(r["trial"])): r for r in json.load(open(f"{H}/f1/f1_trial_classes.json"))}
rows = collections.defaultdict(list)
for camp in ("g2", "g3"):
    for l in open(f"{H}/f2/x4-{camp}.jsonl", encoding="utf-8"):
        if l.strip():
            for x in json.loads(l)["rows"]:
                if x["snr"] is not None:
                    rows[camp, int(x["trial"])].append((int(x["sec"]), float(x["snr"])))
mag = {}
with open("D:/second-sun/targets/r1_targets.csv", encoding="utf-8-sig") as f:
    for r in csv.DictReader(l for l in f if not l.startswith("#")):
        if r["list"] in ("g2", "g3") and r["design_seen"] == "1":
            mag[r["list"], int(r["tic"])] = float(r["tmag"])

keys = [k for k, p in pc.items() if p["inP"] and cls[k]["cat"] != "above"]
m = {k: mag[k[0], int(cls[k]["star"])] for k in keys}      # a star outside the design list stops the script here
best = {k: max(s for _, s in rows[k]) for k in keys if rows.get(k)}
faint = [k for k in keys if not pc[k]["found"] and k in best and best[k] < 7]
reach = [k for k in faint if any(s <= 26 for s, _ in rows[k])]


def pts(ks, base):
    """points of P inside the group 'base': the mean over the five bins, like P"""
    n = np.bincount([pc[k]["bin"] for k in base], minlength=5)
    v = np.bincount([pc[k]["bin"] for k in ks], minlength=5) if ks else np.zeros(5)
    return 100 * float(np.mean(v / n))


dim = [k for k in keys if 12 <= m[k] < 14]
fd = [k for k in faint if 12 <= m[k] < 14]
assert len(keys) == 968 and round(pts(faint, keys), 1) == 23.4, (len(keys), pts(faint, keys))
assert len(dim) == 315 and round(pts(fd, dim), 1) == 46.6, (len(dim), pts(fd, dim))
print("CHECK ok: 968 planets and 23.4 (RS-039); 315 faint-star planets and 46.6 (T175)")
rd = [k for k in reach if 12 <= m[k] < 14]
print(f"too faint: {len(faint)} planets; with a scored crossing in sectors 1 to 26: {len(reach)} = {pts(reach, keys):.1f} points of the whole mix")
print(f"on magnitude 12 to 14: {len(fd)} too faint; in sectors 1 to 26: {len(rd)} = {pts(rd, dim):.1f} points inside this group, {pts(rd, keys):.1f} of the whole mix")
for era, a, b in (("1 to 13", 1, 13), ("14 to 26", 14, 26), ("27 or later", 27, 999)):
    print(f"  faint-star too-faint planets with a scored crossing in sectors {era}: {sum(any(a <= s <= b for s, _ in rows[k]) for k in fd)} (a planet can be in more than one row)")
print("'What if' factor: too-faint planets lifted to 7 or more (detected, NOT tier 1). Last column: any sector, as own extraction might reach")
print("factor | whole mix, sectors 1 to 26 | magnitude 12 to 14 alone, sectors 1 to 26 | whole mix, every sector")
for f in (1.1, 1.2, 1.3, 1.5, 2.0):
    a = [k for k in faint if max(s * (f if sec <= 26 else 1) for sec, s in rows[k]) >= 7]
    e = [k for k in faint if best[k] * f >= 7]
    print(f"x{f} | {pts(a, keys):.1f} | {pts([k for k in a if 12 <= m[k] < 14], dim):.1f} | {pts(e, keys):.1f}")
