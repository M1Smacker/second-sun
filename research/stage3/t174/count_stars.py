r"""T174: how many different stars could each kind of item come from? Prints numbers only. Reads data/t174/stars-*.txt (count_reasons.py) and reasons-*.txt (count_planet_reasons.py)."""
import glob, json

ROOT = "D:/second-sun"
hidden = {int(json.load(open(p))["star"]) for p in glob.glob(f"{ROOT}/data/t175/truth-*.json")}       # never printed
pc = json.load(open(f"{ROOT}/data/fable/f2/planet-census.json"))
cls = {(r["campaign"], int(r["trial"])): r for r in json.load(open(f"{ROOT}/data/fable/f1/f1_trial_classes.json"))}
S = {"upside-down fake": set(), "real held": set(), "planet, normal light": set(), "planet, upside-down light": set()}
for camp in ("g2", "g3"):
    j = json.loads(next(l for l in open(f"{ROOT}/data/t174/stars-{camp}.txt") if l.startswith("STARS "))[6:])
    S["upside-down fake"] |= set(j.get("flip", []))
    S["real held"] |= set(j.get("real", []))
    r = json.loads(next(l for l in open(f"{ROOT}/data/t174/reasons-{camp}.txt") if l.startswith("RESULT "))[7:])
    keys = {int(p["trial"]) for p in pc if p["camp"] == camp and p["inP"] and cls[camp, int(p["trial"])]["cat"] != "above"}
    ok = {"real": {t: a for t, a, _ in r["rows"]}, "flip": {t: b for t, _, b in r["rows"]}}
    for t, arm, ev in r["events"]:
        if t in keys and not ok[arm].get(t) and any(tier not in ("1A", "1L", "1B") and len(x) == 1 for tier, x in ev):
            S["planet, normal light" if arm == "real" else "planet, upside-down light"].add(int(cls[camp, t]["star"]))
for k in S:
    S[k] -= hidden
    print("COUNT", k, len(S[k]), "stars")
a = S["upside-down fake"]
b = S["planet, upside-down light"]
print("COUNT upside-down fake or planet:", len(a | b), "stars; both:", len(a & b))
# the largest number of items per kind (main pair first) with every star used once: a simple matching
def most(sizes):
    used, match = {}, 0
    slots = [(k, i) for k, n in sizes.items() for i in range(n)]
    def put(slot, seen):
        for s in sorted(S[slot[0]]):
            if s not in seen:
                seen.add(s)
                if s not in used or put(used[s], seen):
                    used[s] = slot
                    return True
        return False
    return all(put(x, set()) for x in slots)
for n in (30, 35, 40, 45, 50):
    sizes = {"upside-down fake": n + 6, "planet, upside-down light": n + 6, "planet, normal light": n // 2 + 4, "real held": n // 2 + 4}
    print(f"COUNT scored {n} + {n} + {n // 2} + {n // 2}, plus 20 practice items (6 + 6 + 4 + 4), each star used once: {'possible' if most(sizes) else 'NOT possible'}")
