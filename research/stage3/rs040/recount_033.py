r"""Claude's independent recount of Codex 033 (D2), first key. Written 30 Nov 2026, 3:38 am, BEFORE any D2 ladder count, choice or
planet score existed (the bench was still in its threshold-7 identity step). No Codex import. It reads only saved files:
  data/astra/033/scored/choosing-{c}-{thr}-background.json   alarms per threshold: options[0] = no cap, options[1] = with the cap
  data/astra/033/chosen.json                                 the saved choice and its time
  data/astra/033/records/{phase}-{c}.json, scored/{phase}-{c}-{B|D2}.json   planets: real[0] and flip[0]. For D2 these already include
                                                             the cap (read from 033_planet_score.py: D2 saves its cap answer first).
Checks (each can fail): the threshold-7 row without the cap is 174 / 79, and with it 124 / 53 (FIX 96's filed result); the choice is the
lowest ladder value with at most 174 real and 79 upside-down, recomputed here, else 7; the choice was saved before any planet score;
the fixed planet sets have 1,098 and 968 planets and 2,000 old T156 draws; B and D2 have the same trials in each file.
Rules recounted: (a) fresh_new D2 - B >= +2.0 with the 95% whole-star interval above 0; (b) alarms; (c) D2's own dip rate minus its bump rate in
each bin, 99% whole-star interval holds 0 (as in brief 031 and Codex's code; fixed at 3:39 am, before any score existed); (e) new real - 2.3 x new upside-down <= 5 (same star, sector and arm, centres within 0.25 d;
Codex uses a slightly different window, so a difference is reported); (f) T156_new reference R(D2) >= R(B). (d) and (g) are Codex's.
Bootstrap seed 2026113005, 4,000 draws. Run: .venv\Scripts\python.exe -I -B research\stage3\rs040\recount_033.py   (--selftest: no data)"""
import collections, csv, json, math, os, pathlib, sys
import numpy as np

A = pathlib.Path("D:/second-sun/data/astra/033")
LADDER = (7.0, 6.75, 6.5, 6.25, 6.0)


def choose(counts):
    """counts: {threshold: (real, flip)}."""
    ok = [t for t in LADDER if counts[t][0] <= 174 and counts[t][1] <= 79]
    return min(ok) if ok else 7.0


def same(a, b):
    return all(a[k] == b[k] for k in ("tic", "sector", "kind")) and abs(a["center"] - b["center"]) <= 0.25


def P(hit, bins, w=None):
    """Equal-weight mean over the bins present; w = whole-star weights per row."""
    w = np.ones(len(hit)) if w is None else w
    out = []
    for b in range(5):
        m = bins == b
        if w[m].sum() > 0:
            out.append((hit[m] * w[m]).sum() / w[m].sum())
    return 100 * np.mean(out)


def selftest():
    t = {7.0: (124, 53), 6.75: (150, 70), 6.5: (174, 79), 6.25: (170, 80), 6.0: (175, 60)}
    assert choose(t) == 6.5
    assert choose({k: (175, 10) for k in LADDER}) == 7.0
    assert choose({k: (174, 79) for k in LADDER}) == 6.0
    e = dict(tic=1, sector=2, kind="real", center=10.0)
    assert same(e, dict(e, center=10.25)) and not same(e, dict(e, center=10.26)) and not same(e, dict(e, kind="flip"))
    hit, bins = np.array([1, 0, 1, 1.0]), np.array([0, 0, 1, 1])
    assert abs(P(hit, bins) - 75) < 1e-9 and abs(P(hit, bins, np.array([1, 0, 1, 0.0])) - 100) < 1e-9
    print("SELF-TEST PASSED")


if "--selftest" in sys.argv:
    selftest()
    sys.exit()
selftest()
load = lambda p: json.load(open(p, encoding="utf-8"))
bad = []


def check(ok, text):
    print(("ok   " if ok else "FAIL ") + text)
    if not ok:
        bad.append(text)


bg = {t: [dict(e, campaign=c) for c in ("g2", "g3") for e in load(A / "scored" / f"choosing-{c}-{t:g}-background.json")["background"]] for t in LADDER}
cnt = lambda t, col: tuple(sum(e["kind"] == k and bool(e["options"][col]) for e in bg[t]) for k in ("real", "flip"))
print("Ladder (real / upside-down): without the cap", {t: cnt(t, 0) for t in LADDER}, "| with the cap", {t: cnt(t, 1) for t in LADDER})
check(cnt(7.0, 0) == (174, 79), f"threshold 7 without the cap is 174 / 79 (got {cnt(7.0, 0)})")
check(cnt(7.0, 1) == (124, 53), f"threshold 7 with the cap is 124 / 53, as FIX 96 says (got {cnt(7.0, 1)})")
mine = choose({t: cnt(t, 1) for t in LADDER})
ch = load(A / "chosen.json")
check(abs(ch["threshold"] - mine) < 1e-9, f"chosen threshold {ch['threshold']:g}, recomputed here {mine:g}")
planet_files = [p for p in (A / "scored").glob("*-D2.json")] + [p for p in (A / "scored").glob("*_new-*-B.json")]
first = min((p.stat().st_mtime for p in planet_files), default=None)
check(first is not None and (A / "chosen.json").stat().st_mtime < first, "the choice was saved before every planet score file")

rad = {}
for r in csv.DictReader(open("D:/second-sun/targets/host_radii_g2_g3.csv", encoding="utf-8-sig")):
    try:
        x = float(r["radius_rsun"])
        if math.isfinite(x) and x > 0:
            rad[(r["set"], int(r["tic"]))] = x
    except ValueError:
        pass
possible = lambda c, s, d: (c, s) not in rad or d <= 1e6 * min(1.0, (0.2009 / rad[c, s]) ** 2)
rng = np.random.default_rng(2026113005)
res = {}
for phase in ("choosing", "fresh_old", "fresh_new", "T156_old", "T156_new"):
    rows, n_all = [], 0
    for c in ("g2", "g3"):
        paths = [A / "records" / f"{phase}-{c}.json"] + [A / "scored" / f"{phase}-{c}-{v}.json" for v in ("B", "D2")]
        if not all(p.is_file() for p in paths):
            rows = None
            break
        rec = {r["trial"]: r for r in load(paths[0])}
        b, d = ({r["trial"]: r for r in load(p)["rows"]} for p in paths[1:])
        check(b.keys() == d.keys(), f"{phase} {c}: B and D2 have the same {len(b)} trials")
        for k in b.keys() & d.keys():
            r = rec[k]
            assert b[k]["star"] == d[k]["star"] == r["star"] and b[k]["bin"] == d[k]["bin"] == r["bin"]
            n_all += 1
            rows.append(dict(star=(c, r["star"]), bin=r["bin"], poss=possible(c, r["star"], r["depth_ppm"]), dep=r["depth_ppm"],
                             dur=r.get("duration_h"), B=(b[k]["real"][0], b[k]["flip"][0]), D=(d[k]["real"][0], d[k]["flip"][0])))
    if rows is None:
        print(phase, "files not there (D2 may not score this set)")
        continue
    if phase == "choosing":
        check((n_all, sum(r["poss"] for r in rows)) == (1098, 968), f"choosing has 1,098 planets, 968 possible (got {n_all}, {sum(r['poss'] for r in rows)})")
    if phase == "T156_old":
        check(n_all == 2000, f"old T156 has 2,000 draws (got {n_all})")
    sel = [r for r in rows if (3000 <= r["dep"] <= 6000 and 6 <= r["dur"] <= 12 if phase.startswith("T156") else r["poss"])]
    bins = np.array([r["bin"] for r in sel])
    hit = {k: np.array([r[v][a] for r in sel], float) for k, v, a in (("Bd", "B", 0), ("Bu", "B", 1), ("Dd", "D", 0), ("Du", "D", 1))}
    stars = sorted({r["star"] for r in sel}); ix = {s: i for i, s in enumerate(stars)}
    who = np.array([ix[r["star"]] for r in sel])
    W = rng.multinomial(len(stars), np.full(len(stars), 1 / len(stars)), size=4000)
    gain, ctrl = [], []
    for w in W:
        ww = w[who].astype(float)
        if all(ww[bins == b].sum() > 0 for b in range(5)):
            gain.append(P(hit["Dd"], bins, ww) - P(hit["Bd"], bins, ww))
            ctrl.append([100 * (hit["Dd"] - hit["Du"])[bins == b] @ ww[bins == b] / ww[bins == b].sum() for b in range(5)])
    g = P(hit["Dd"], bins) - P(hit["Bd"], bins)
    lo, hi = np.quantile(gain, [.025, .975])
    cl, cu = np.quantile(np.array(ctrl), [.005, .995], axis=0)
    res[phase] = (P(hit["Bd"], bins), P(hit["Dd"], bins), g, lo, hi, [(a <= 0 <= z) for a, z in zip(cl, cu)])
    print(f"{phase}: {len(sel)} of {n_all} {'reference draws' if phase.startswith('T156') else 'possible'}; B {res[phase][0]:.3f}, D2 {res[phase][1]:.3f}, "
          f"change {g:+.2f} (95% {lo:+.2f} to {hi:+.2f}); dip against bump holds 0 per bin {res[phase][5]}")
t = ch["threshold"]
d2 = [e for e in bg[t] if e["options"][1]]
b0 = [e for e in bg[7.0] if e["options"][0]]
new = [e for e in d2 if not any(same(e, o) and e["campaign"] == o["campaign"] for o in b0)]
nr, nf = (sum(e["kind"] == k for e in new) for k in ("real", "flip"))
print(f"(b) D2 alarms real / upside-down {cnt(t, 1)}; (e) new {nr} / {nf}: {nr - 2.3 * nf:+.1f} (limit 5)")
if "fresh_new" in res and "T156_new" in res:
    f, R = res["fresh_new"], res["T156_new"]
    print("RULES (Claude):", dict(a=f[2] >= 2 and f[3] > 0, b=cnt(t, 1)[0] <= 174 and cnt(t, 1)[1] <= 79, c=all(f[5]), e=nr - 2.3 * nf <= 5, f=R[1] >= R[0]))
else:
    print("RULES: not complete (missing planet files)")
print("CHECKS:", "all passed" if not bad else f"{len(bad)} FAILED: {bad}")
