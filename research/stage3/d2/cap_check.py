r"""Why D2's cap holds 57 real alarms at threshold 7 when FIX 96 filed 50, and what the cap did on D2's planet sets. Claude, 30 Nov 2026,
written AFTER D2's result was read: an explanation only. It cannot change the verdict and chooses nothing. No Codex import, no light, counts only.
Run: .venv\Scripts\python.exe -I -B research\stage3\d2\cap_check.py"""
import collections, csv, json, math, pathlib
A = pathlib.Path("D:/second-sun/data/astra/033"); X = pathlib.Path("D:/second-sun/data/fix96_radii_2026-11-15")
load = lambda p: json.load(open(p, encoding="utf-8"))
K = 2 * 69911 / 695700


def num(v):
    try:
        x = float(v)
        return x if math.isfinite(x) and x > 0 else None
    except (TypeError, ValueError):
        return None


cap = lambda r: None if r is None else 1e6 * min(1, (K / r) ** 2)
head = {}
for r in csv.DictReader(open("D:/second-sun/targets/host_radii_g2_g3.csv", encoding="utf-8-sig")):
    if num(r["radius_rsun"]):
        head[r["set"], int(r["tic"])] = num(r["radius_rsun"])
extra_rows = {int(r["ID"]): num(r["rad"]) for r in csv.DictReader(open(X / "tic82.csv", encoding="utf-8-sig"))}
print("stars in the extra radius download:", len(extra_rows), "| with a TIC 8.2 radius:", sum(v is not None for v in extra_rows.values()))

# 1. The alarms at threshold 7
t = collections.Counter()
for c in ("g2", "g3"):
    for e in load(A / "scored" / f"choosing-{c}-7-background.json")["background"]:
        if not e["options"][0]:
            continue
        h = head.get((c, e["tic"]))
        by_head = h is not None and e["depth_ppm"] > cap(h)
        held = not e["options"][1]
        t[e["kind"], "held by D2" if held else "kept by D2", "header radius holds it" if by_head else ("header radius keeps it" if h else "no header radius"),
          "in extra download" if e["tic"] in extra_rows else "not in it"] += 1
print("ALARMS AT 7")
for k, v in sorted(t.items()):
    print("  ", k, v)

# 1b. The ladder if only the header radii are used, as in FIX 96 (124 / 53 at 7)
print("LADDER WITH HEADER RADII ONLY (real, upside-down)")
for thr in (7, 6.75, 6.5, 6.25, 6):
    n = collections.Counter()
    for c in ("g2", "g3"):
        for e in load(A / "scored" / f"choosing-{c}-{thr}-background.json")["background"]:
            h = head.get((c, e["tic"]))
            n[e["kind"]] += bool(e["options"][0]) and (h is None or e["depth_ppm"] <= cap(h))
    print("  ", thr, (n["real"], n["flip"]), "fits the budget" if n["real"] <= 174 and n["flip"] <= 79 else "over the budget")

# 2. The planet sets
for phase in ("fresh_new", "T156_new"):
    q, hosts, hosts_x = collections.Counter(), set(), set()
    for c in ("g2", "g3"):
        rec = {r["trial"]: r for r in load(A / "records" / f"{phase}-{c}.json")}
        B, D = ({r["trial"]: r for r in load(A / "scored" / f"{phase}-{c}-{v}.json")["rows"]} for v in ("B", "D2"))
        assert B.keys() == D.keys() and B.keys() <= rec.keys()
        assert all(rec[k]["observed"] == [] for k in rec.keys() - B.keys()), "an unscored planet did cross in our data"
        for k in B:
            r = rec[k]
            poss = (c, r["star"]) not in head or r["depth_ppm"] <= 1e6 * min(1, (0.2009 / head[c, r["star"]]) ** 2)
            ref = 3000 <= r["depth_ppm"] <= 6000 and 6 <= r.get("duration_h", 0) <= 12
            if phase == "T156_new" and not ref:
                continue
            hosts.add((c, r["star"]))
            if r["star"] in extra_rows:
                hosts_x.add((c, r["star"]))
            b, d, nocap = B[k]["real"][0], D[k]["real"][0], D[k]["real"][1]
            name = "possible" if poss else "TOO DEEP for a planet on its star"
            q[name, "all"] += 1
            q[name, "B caught"] += b
            q[name, "D2 caught"] += d
            q[name, "D2 without its cap"] += nocap
            q[name, "gained"] += d and not b
            q[name, "lost"] += b and not d
            q[name, "lost, and the cap alone explains it"] += b and not d and nocap
            q[name, "cap-only loss, host not in the extra download"] += (nocap and not d and r["star"] not in extra_rows)
    print(phase, "(Saturn-like only)" if phase == "T156_new" else "", "| hosts", len(hosts), "| hosts in the extra download", len(hosts_x))
    for k, v in sorted(q.items()):
        print("  ", k, v)
