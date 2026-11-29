r"""RS-040 A15 summary (Claude, 30 Nov 2026; written before any A15 GLS number was read). Rules: a15_gls.py docstring.
1. Identity: the frozen and notch crossing scores and shared-threshold alarms must reproduce A12's for every star-sector in this file, or
   it stops (--identity prints only this and also works on the smoke files).
2. Equal alarms on the 0.1 grid, against frozen at 7 (both arms). Crossings are kept once, with the best product per crossing (highest
   score for each statistic separately, as in A8c); unscored = missed. Clean = that product's upside-down copy within 0.25 D is below the
   threshold. Whole-star bootstrap.
3. The rule, then exploratory splits (crossing length, frozen-score band, product), labelled exploratory.
Run: .venv\Scripts\python.exe -I -B research\stage3\rs040\a15_summary.py [--identity [--smoke]]"""
import collections, json, math, os, sys
import numpy as np

D = "D:/second-sun/data"
THR = [round(4.5 + 0.1 * i, 1) for i in range(76)]
A12_THR = ("4.5", "5", "5.5", "6", "6.5", "7", "7.5", "8", "9", "10", "12")
ST = ("frozen", "notch", "gls")
smoke = "--smoke" in sys.argv
rows, bg, stars, notes = [], [], set(), collections.Counter()
a12rows, a12bg = {}, {}
for c in ("g2", "g3"):
    p = f"{D}/rs040/a15-{c}{'-smoke' if smoke else ''}.jsonl"
    if not os.path.exists(p):
        notes[f"no file {c}"] += 1
        continue
    for l in open(p, encoding="utf-8"):
        if not l.strip():
            continue
        r = json.loads(l)
        assert (c, r["star"]) not in stars, "star twice in the file"
        stars.add((c, r["star"]))
        notes["errors"] += len(r["errors"]); notes["no model"] += r["no_model"]; notes["gls skipped sectors"] += r["gls_skipped"]
        rows += [dict(x, star=(c, r["star"])) for x in r["rows"]]
        bg += [dict(b, star=(c, r["star"])) for b in r["bg"]]
    for l in open(f"{D}/rs039/a12-{c}.jsonl", encoding="utf-8"):
        if l.strip():
            r = json.loads(l)
            for x in r["rows"]:
                a12rows[(c, r["star"], x["trial"], x["c"], x["prod"], x["sec"])] = x
            for b in r["bg"]:
                a12bg[(c, r["star"], b["prod"], b["sec"])] = b
print(f"stars {len(stars)}, crossing rows {len(rows)}, untouched star-sectors {len(bg)}, days {sum(b['days'] for b in bg):.0f}; notes {dict(notes)}")

# 1. identity with A12
bad = miss = 0
for x in rows:
    o = a12rows.get((*x["star"], x["trial"], x["c"], x["prod"], x["sec"]))
    if o is None:
        miss += 1
        continue
    for s in ("frozen", "notch"):
        for k in (s, s + "_mirror_box"):
            a, b = x[k], o[k]
            bad += (a is None) != (b is None) or (a is not None and not (a == b or (math.isnan(a) and math.isnan(b)) or abs(a - b) <= 1e-6 * max(1, abs(b))))
bad_bg = 0
for b in bg:
    o = a12bg.get((*b["star"], b["prod"], b["sec"]))
    if o is None:
        miss += 1
        continue
    for s in ("frozen", "notch"):
        for a in "ru":
            for t in A12_THR:
                # A12 counts rounded scores no finer than stored here; a tie at 4 decimals is the only possible difference
                bad_bg += sum(v >= float(t) for v in b[f"{s}_{a}"]) != o[f"{s}_{a}"][t]
have = sum((c, s) in stars for (c, s) in {(k[0], k[1]) for k in a12rows})
expected = [k for k in a12rows if (k[0], k[1]) in stars]
print(f"identity with A12: rows without an A12 partner {miss}, A12 rows of these stars {len(expected)} against {len(rows)}, "
      f"different scores {bad}, different alarm counts {bad_bg}")
if miss or bad or bad_bg or len(expected) != len(rows):
    sys.exit("check failed: A15 does not reproduce A12's frozen and notch numbers")
print("identity PASSED")
if "--identity" in sys.argv:
    sys.exit()
if len(stars) != 160:
    sys.exit(f"check failed: expected 160 stars, got {len(stars)}")

# 2. equal alarms
alarms = {s: {a: np.sort(np.concatenate([b[f"{s}_{a}"] for b in bg])) for a in "ru"} for s in ST}
cnt = lambda s, a, t: int(len(alarms[s][a]) - np.searchsorted(alarms[s][a], t, "left"))
ref = (cnt("frozen", "r", 7.0), cnt("frozen", "u", 7.0))
pick = {}
for s in ST:
    ok = [t for t in THR if cnt(s, "r", t) <= ref[0] and cnt(s, "u", t) <= ref[1]]
    pick[s] = ok[0] if ok else None
    print(f"{s}: alarms real/upside-down", " ".join(f"{t}:{cnt(s, 'r', t)}/{cnt(s, 'u', t)}" for t in (5.0, 6.0, 7.0, 8.0)), "| equal-alarm threshold", pick[s],
          (cnt(s, "r", pick[s]), cnt(s, "u", pick[s])) if pick[s] else None)
by = collections.defaultdict(list)
for x in rows:
    by[(x["star"], x["trial"], x["c"])].append(x)
cross = []
for (star, trial, c), xs in by.items():
    e = dict(star=star, d_h=24 * xs[0]["d"], prod="/".join(sorted({x["prod"] for x in xs})))
    for s in ST:
        top = max(xs, key=lambda x: -np.inf if x[s] is None else x[s])
        e[s + "_snr"] = top[s]
        t = pick[s]
        e[s] = bool(t is not None and top[s] is not None and top[s] >= t and (top[s + "_mirror_box"] is None or top[s + "_mirror_box"] < t))
    cross.append(e)
print(f"crossings {len(cross)}; unscored", {s: sum(e[s + '_snr'] is None for e in cross) for s in ST})
share = {s: 100 * np.mean([e[s] for e in cross]) for s in ST}
print("detected and clean, all crossings:", {s: round(v, 1) for s, v in share.items()})
grp = collections.defaultdict(list)
for i, e in enumerate(cross):
    grp[e["star"]].append(i)
hit = {s: np.array([e[s] for e in cross], float) for s in ST}
keys = list(grp); n = np.array([len(grp[k]) for k in keys], float)
tot = {s: np.array([hit[s][grp[k]].sum() for k in keys]) for s in ST}
rng = np.random.default_rng(2026113001)
w = rng.multinomial(len(keys), np.full(len(keys), 1 / len(keys)), size=4000)
for s in ("frozen", "notch"):
    d = 100 * ((w @ tot["gls"]) - (w @ tot[s])) / (w @ n)
    print(f"gls minus {s}: {share['gls'] - share[s]:+.1f} points (95% {np.quantile(d, .025):+.1f} to {np.quantile(d, .975):+.1f})")
gain = share["gls"] - share["notch"]
print("RULE:", "at least +5.0: a realistic version is worth building (not a P gain)" if gain >= 5 else "under +5.0: STOP, no more linear detectors")
print("\nExploratory splits (no rule):")
for name, f in (("length", lambda e: "3 to 6 h" if e["d_h"] < 6 else "6 to 9 h" if e["d_h"] < 9 else "9 h plus"),
                ("frozen score", lambda e: "none" if e["frozen_snr"] is None else "under 4" if e["frozen_snr"] < 4 else "4 to 7" if e["frozen_snr"] < 7 else "7 plus"),
                ("products", lambda e: e["prod"])):
    g = collections.defaultdict(list)
    for e in cross:
        g[f(e)].append(e)
    for k in sorted(g):
        print(f"  {name} {k}: n {len(g[k])} " + " ".join(f"{s} {100 * np.mean([e[s] for e in g[k]]):.1f}" for s in ST))
