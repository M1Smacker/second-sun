"""How many 'too faint' planets could T16 (sectors 1 to 13) reach at most? Reads filed RS-039 inputs only, writes nothing.
Upper bounds: every Cycle 1 crossing is assumed to have a T16 light curve, and the same SNR factor is given to every one of them."""
import collections, json, sys
import numpy as np

H = "D:/second-sun/data/fable"
pc = {(p["camp"], p["trial"]): p for p in json.load(open(f"{H}/f2/planet-census.json"))}
cls = {(r["campaign"], r["trial"]): r for r in json.load(open(f"{H}/f1/f1_trial_classes.json"))}
rows = collections.defaultdict(list)
for camp in ("g2", "g3"):
    for l in open(f"{H}/f2/x4-{camp}.jsonl", encoding="utf-8"):
        if l.strip():
            for x in json.loads(l)["rows"]:
                if x["snr"] is not None:
                    rows[(camp, x["trial"])].append(x)
keys = [k for k, p in pc.items() if p["inP"] and cls[k]["cat"] != "above"]
nb = np.bincount([pc[k]["bin"] for k in keys], minlength=5)


def pts(ks):
    v = np.bincount([pc[k]["bin"] for k in ks], minlength=5) if len(ks) else np.zeros(5)
    return 100 * float(np.mean(v / nb))


best = {k: max(x["snr"] for x in rows[k]) for k in keys if rows.get(k)}
faint = [k for k in keys if not pc[k]["found"] and k in best and best[k] < 7]
held = [k for k in keys if not pc[k]["found"] and k in best and best[k] >= 7]
found = [k for k in keys if pc[k]["found"]]
print(f"check: n {len(keys)}; found {pts(found):.1f}, too faint {pts(faint):.1f} ({len(faint)} planets), held {pts(held):.1f}")
if (round(pts(found), 1), round(pts(faint), 1), round(pts(held), 1)) != (48.4, 23.4, 16.7):
    sys.exit("check failed: the filed loss table does not come out again")

c1 = lambda x: int(x["sec"]) <= 13
in_c1 = [k for k in faint if any(c1(x) for x in rows[k])]
print(f"too faint WITH a scored crossing in sectors 1 to 13: {len(in_c1)} planets = {pts(in_c1):.1f} points (per bin n "
      f"{np.bincount([pc[k]['bin'] for k in in_c1], minlength=5).tolist()})")
# one crossing = (sector, centre); which products scored it in Cycle 1?
def cross(k):
    d = collections.defaultdict(list)
    for x in rows[k]:
        d[(int(x["sec"]), round(float(x["c"]), 2))].append(x)
    return d


qlp_only = [k for k in in_c1 if any(s <= 13 and all(x["prod"].upper().startswith("QLP") for x in xs) for (s, _), xs in cross(k).items())]
print(f"  of them with a Cycle 1 crossing scored ONLY in QLP (no SPOC-type light scored it): {len(qlp_only)} = {pts(qlp_only):.1f} points")
print("  products on those Cycle 1 rows:", dict(collections.Counter(x["prod"] for k in in_c1 for x in rows[k] if c1(x))))
print("SNR factor: too-faint planets lifted to SNR 7 or more, in points. Detected, NOT tier 1:")
for f in (1.1, 1.2, 1.3, 1.5, 2.0):
    a = [k for k in faint if max(x["snr"] * (f if c1(x) else 1) for x in rows[k]) >= 7]
    q = []
    for k in faint:
        for (s, _), xs in cross(k).items():
            if s <= 13 and all(x["prod"].upper().startswith("QLP") for x in xs) and max(x["snr"] for x in xs) * f >= 7:
                q.append(k)
                break
    e = [k for k in faint if best[k] * f >= 7]
    print(f"  x{f}: every Cycle 1 crossing {pts(a):.1f} | only its QLP-only crossings {pts(q):.1f} | (for scale, every crossing in every sector {pts(e):.1f})")
print("If today's 75% of detections survive, multiply each by 48.4 / 65.1 =", round(48.4 / 65.1, 2))
