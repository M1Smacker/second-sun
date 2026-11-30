r"""Test C (Claude, 30 Nov 2026, committed 3:04 am): which checks hold detected planets below tier 1, alone and together. COUNTS ONLY.
No check is loosened and nothing here is a recipe. The table only shows where held planets are. Any use needs its own preregistered test on new planets.
Data: frozen B's saved rows from D1's bench (data/astra/031/scored). Planets: choosing (968 possible, the old set) and fresh_new (956
possible, new draws; compare the two). The choosing files' untouched candidates are used only to find which flags block.
Blocking flag (from the data, not a list): a hold flag that no tier-1 candidate in either arm ever carries, and that at least 20
candidates carry. A held crossing's blocking set is every such flag it has. A planet is freed by a set S if any of its held crossings has
a non-empty blocking set inside S. A held candidate with no blocking flag is counted as 'unexplained', never as freed.
Check that can fail: see the F4 block below (the first version's alarm check failed, and why is written there).
Run: .venv\Scripts\python.exe -I -B research\stage3\rs040\testc_holds.py"""
import collections, csv, itertools, json, math, sys
import numpy as np

A = "D:/second-sun/data/astra/031"
rad = {}
for r in csv.DictReader(open("D:/second-sun/targets/host_radii_g2_g3.csv", encoding="utf-8-sig")):
    try:
        x = float(r["radius_rsun"])
        if math.isfinite(x) and x > 0:
            rad[(r["set"], int(r["tic"]))] = x
    except ValueError:
        pass
load = lambda p: json.load(open(p, encoding="utf-8"))
true = lambda h: {k for k, v in h.items() if v is True}

cand = []
for c in ("g2", "g3"):
    for e in load(f"{A}/scored/choosing-{c}-B.json")["candidates"]:
        cand.append(dict(kind=e["kind"], t1=bool(e["options"][0]), flags=true(e["holds"][0]), snr=e["snr"]))
n_flag = collections.Counter(f for e in cand for f in e["flags"])
t1_flag = collections.Counter(f for e in cand if e["t1"] for f in e["flags"])
block = {f for f, n in n_flag.items() if n >= 20 and t1_flag[f] == 0}
print("candidates", len(cand), "tier 1", {k: sum(e["t1"] and e["kind"] == k for e in cand) for k in ("real", "flip")})
print("flag: candidates with it, of those tier 1:", {f: (n, t1_flag[f]) for f, n in n_flag.most_common()})
print("blocking:", sorted(block))
held = [e for e in cand if not e["t1"]]
print("held candidates without any blocking flag (unexplained):", {k: sum(e["kind"] == k and not (e["flags"] & block) for e in held) for k in ("real", "flip")})


def planets(phase):
    out = []
    for c in ("g2", "g3"):
        rec = {r["trial"]: r for r in load(f"{A}/records/{phase}-{c}.json")}
        for r in load(f"{A}/scored/{phase}-{c}-B.json")["rows"]:
            d = rec[r["trial"]]["depth_ppm"]; R = rad.get((c, r["star"]))
            if R is None or d <= 1e6 * min(1.0, (0.2009 / R) ** 2):
                out.append(dict(bin=r["bin"], found=bool(r["real"][0]), seen=bool(r["real_found"]),
                                sets=[true(h) & block for h in r["real_holds"]]))
    return out


def points(ps, sel):
    return 100 * np.mean([np.sum([s for s, p in zip(sel, ps) if p["bin"] == b]) / sum(p["bin"] == b for p in ps) for b in range(5)])


ps = {ph: planets(ph) for ph in ("choosing", "fresh_new")}
for ph, p in ps.items():
    print(f"{ph}: {len(p)} possible, P {points(p, [x['found'] for x in p]):.2f}, detected but held "
          f"{sum(x['seen'] and not x['found'] for x in p)} ({points(p, [x['seen'] and not x['found'] for x in p]):.1f} points), "
          f"held with no blocking flag on any held crossing {sum(x['seen'] and not x['found'] and not any(x['sets']) for x in p)}")


def release(S):
    S = set(S)
    row = [sum(bool(e["kind"] == k and e["flags"] & block and (e["flags"] & block) <= S) for e in held) for k in ("real", "flip")]
    for ph in ("choosing", "fresh_new"):
        sel = [bool(x["seen"] and not x["found"] and any(s and s <= S for s in x["sets"])) for x in ps[ph]]
        row += [sum(sel), round(points(ps[ph], sel), 1)]
    return row


# 30 Nov 2026, committed 3:04 am: the first version checked its ALARM counts against F4 (step alone +155 real and +113 upside-down) and FAILED
# (+323 and +193). LIKELY cause (not tested): F4's counts include the depth cap, and these saved rows do not hold the second-product check (c8) that sends an
# event to tier 3, so a flag release here also counts events that would still not be tier 1. Alarm prices therefore come ONLY from F4
# (research/fable-method/F4-VETTING-VOUCHING.md, exact re-tiering). This script now reports planets only. Its check: the six single-flag
# planet counts that F4 also lists must match F4 within 3 planets each on the choosing bench (F4 used the cap, so small differences stay).
F4 = {"step": 23, "dump": 19, "dominated": 15, "ramp": 13, "gap_edge": 8, "ecl_overlap": 3}
got = {f: release({f})[2] for f in F4}
print("check, planets freed by one flag, here against F4:", {f: (got[f], F4[f]) for f in F4})
if any(abs(got[f] - F4[f]) > 3 for f in F4):
    sys.exit("check failed: planet counts do not match F4")
print("\nReleased set | choosing planets, points | new planets, points   (upper bounds: the second-product check is not applied)")
rows = [(k, S, release(S)) for k in (1, 2, 3) for S in itertools.combinations(sorted(block), k)]
for k in (1, 2, 3):
    for _, S, r in sorted([x for x in rows if x[0] == k and x[2][4] >= 3], key=lambda x: -x[2][4])[:8]:
        print(f"{' + '.join(S)} | {r[2]}, {r[3]} | {r[4]}, {r[5]}")
print("\nEvery blocking flag released (choosing planets, points, new planets, points):", release(block)[2:])
for ph in ("choosing", "fresh_new"):
    cnt = collections.Counter(min((tuple(sorted(s)) for s in x["sets"] if s), key=len) for x in ps[ph] if x["seen"] and not x["found"] and any(x["sets"]))
    print(f"{ph}: smallest blocking set per held planet:", {" + ".join(k): v for k, v in cnt.most_common(8)}, "| by size", dict(collections.Counter(len(k) for k in cnt.elements())))
