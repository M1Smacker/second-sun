r"""Test D (Claude, 30 Nov 2026, committed 3:19 am; rules fixed before any background number was read): can the sky background in our own files
tell held fake dips from held planets? Node 1.6, the free step before any pixel download (T167). No download; counts only.

Idea: scattered light or a passing asteroid changes the background near the star. A planet does not. If held fakes sit at moments when
the background jumps much more often than planets do, a hold could be released when the background is calm. Every file has SAP_BKG.
Events: frozen B's held candidates on the choosing bench (design stars, untouched light, SNR 7 or more, with step, dump, gap_edge, ramp or
dominated), both arms. Planets: crossings at SNR 7 or more (RS-039's x4 rows, same bench) of the possible planets that are detected but held.
A planted dip does not change the background, so the true background at its time is what a real planet there would see.
Statistic, the same code for events and planets: SAP_BKG of that product's file, every cadence with a finite time and background (flagged
ones too), in 30-minute bins. B = mean in the box (event length) minus mean of the two flanks (1.5 lengths each, 0.25 length away from the
box; at least 60% of the box and 50% of one flank needed). z = |B - median| / (1.4826 MAD) over centres every 0.25 d in the same file and
length. No z = not judged; those are counted and never released.
Cut: the z that 10% of judged G2 held-planet crossings exceed. Fixed on G2 and checked on G3.
PASS (all needed on G3, for at least one hold group: step, dump, gap_edge, ramp or dominated among the event's flags):
  planet loss at most 15% of judged held crossings (at least 20 judged), and at least 70% of judged held dips AND at least 70% of judged
  held bumps above the cut (at least 30 judged in each arm).
  Why 70%: with the depth cap, releasing step adds about 155 dips and 113 bumps; the budget has room for about 50 and 26.
  There are 5 groups, so one group at the limit can pass by luck. A pass only means: price a small pixel trial or a bench.
FAIL = the sky background does not pay for a release at this level; no background rule.
Check that can fail: adding a 10-sigma step to the background at one planted time must raise its z above the cut.
Prediction (LIKELY): fakes are above the cut 15 to 35% of the time, far below 70%.
Run: .venv\Scripts\python.exe -I -B research\stage3\t167\testd_background.py"""
import collections, csv, glob, json, math, os, re, sys, warnings
import numpy as np
from astropy.io import fits
warnings.filterwarnings("ignore")

D = "D:/second-sun/data"
A = D + "/astra/031"
TYPES = ("step", "dump", "gap_edge", "ramp", "dominated")
rad = {}
for r in csv.DictReader(open("D:/second-sun/targets/host_radii_g2_g3.csv", encoding="utf-8-sig")):
    try:
        x = float(r["radius_rsun"])
        if math.isfinite(x) and x > 0:
            rad[(r["set"], int(r["tic"]))] = x
    except ValueError:
        pass
load = lambda p: json.load(open(p, encoding="utf-8"))
files = {}


def path_of(c, star, prod, sec):
    k = (c, star)
    if k not in files:
        files[k] = {}
        for p in glob.glob(f"{D}/{c}/{star}/*.fits"):
            n = os.path.basename(p).lower()
            pr = "QLP" if "qlp" in n else "TESS-SPOC" if "tess-spoc" in n else "SPOC"
            m = re.search(r"-s(\d{4})(?:-|_)|_s(\d{4})-", n) or re.search(r"s(\d{4})", n)
            s = next(int(g) for g in m.groups() if g)
            files[k][pr, s] = p
    return files[k].get((prod, sec))


grids = {}


def series(p):
    if p not in grids:
        with fits.open(p) as h:
            t, b = np.asarray(h[1].data["TIME"], float), np.asarray(h[1].data["SAP_BKG"], float)
        ok = np.isfinite(t) & np.isfinite(b)
        t, b = t[ok], b[ok]
        if len(t) < 200:
            grids[p] = None
        else:
            i = np.floor((t - t.min()) * 48).astype(int)
            n = i.max() + 1
            cnt = np.bincount(i, minlength=n).astype(float)
            s = np.bincount(i, weights=b, minlength=n)
            grids[p] = (t.min(), n, np.concatenate([[0.0], np.cumsum(cnt)]), np.concatenate([[0.0], np.cumsum(s)]), cnt > 0)
    return grids[p]


def stat(g, c, d):
    """Box minus flanks at centre c (days) for length d (days); None when there is not enough data."""
    t0, n, C, S, has = g
    H = np.concatenate([[0], np.cumsum(has)])

    def mean(a, b):
        i, j = (int(np.clip(round((x - t0) * 48), 0, n)) for x in (a, b))
        if j <= i or C[j] == C[i]:
            return None, 0.0
        return (S[j] - S[i]) / (C[j] - C[i]), (H[j] - H[i]) / max(1, round((b - a) * 48))
    box, cb = mean(c - d / 2, c + d / 2)
    l, cl = mean(c - 2.25 * d, c - 0.75 * d)
    r, cr = mean(c + 0.75 * d, c + 2.25 * d)
    fl = [v for v, q in ((l, cl), (r, cr)) if v is not None and q >= 0.5]
    if box is None or cb < 0.6 or not fl:
        return None
    return box - np.mean(fl)


norm = {}


def z(p, c, d, bump=0.0):
    g = series(p)
    if g is None:
        return None
    d = max(d, 2 / 24)
    key = (p, round(d * 24, 1))
    if key not in norm:
        v = [x for x in (stat(g, q, d) for q in np.arange(g[0], g[0] + g[1] / 48, 0.25)) if x is not None]
        norm[key] = (np.median(v), 1.4826 * np.median(np.abs(v - np.median(v)))) if len(v) >= 20 else None
    if norm[key] is None or norm[key][1] <= 0:
        return None
    b = stat(g, c, d)
    return None if b is None else abs(b + bump * norm[key][1] - norm[key][0]) / norm[key][1]


events, planets = collections.defaultdict(list), collections.defaultdict(list)
miss = collections.Counter()
for c in ("g2", "g3"):
    for e in load(f"{A}/scored/choosing-{c}-B.json")["candidates"]:
        fl = {k for k, v in e["holds"][0].items() if v is True}
        if not e["options"][0] and e["snr"] >= 7 and fl & set(TYPES):
            p = path_of(c, int(e["tic"]), e["product"].removesuffix("-SAP"), int(e["sector"]))   # SAP light is in the same file
            if p is None:
                miss["event file"] += 1
                continue
            events[c, e["kind"]].append((z(p, e["center"], e["dur_h"] / 24), fl))
    rec = {r["trial"]: r for r in load(f"{A}/records/choosing-{c}.json")}
    held = {}
    for r in load(f"{A}/scored/choosing-{c}-B.json")["rows"]:
        dep, R = rec[r["trial"]]["depth_ppm"], rad.get((c, r["star"]))
        if r["real_found"] and not r["real"][0] and (R is None or dep <= 1e6 * min(1.0, (0.2009 / R) ** 2)):
            held[r["trial"]] = r["star"]
    best = {}
    for l in open(f"{D}/fable/f2/x4-{c}.jsonl", encoding="utf-8"):
        if l.strip():
            j = json.loads(l)
            for x in j["rows"]:
                if x["trial"] in held and x["snr"] is not None and x["snr"] >= 7:
                    k = (x["trial"], x["sec"], round(x["c"], 2))
                    if k not in best or x["snr"] > best[k][0]:
                        best[k] = (x["snr"], j["star"], x["prod"], x["sec"], x["c"], x["d"])
    for snr, star, prod, sec, t, d in best.values():
        p = path_of(c, star, prod.removesuffix("-SAP"), sec)
        if p is None:
            miss["planet file"] += 1
            continue
        planets[c].append((z(p, t, d), p, t, d))
    print(f"{c}: held possible planets {len(held)}, their crossings at SNR 7+ {len(planets[c])} "
          f"(judged {sum(x[0] is not None for x in planets[c])}); held dips {len(events[c, 'real'])}, bumps {len(events[c, 'flip'])} "
          f"(judged {sum(x[0] is not None for x in events[c, 'real'])}, {sum(x[0] is not None for x in events[c, 'flip'])})", flush=True)
print("missing files:", dict(miss))
if sum(miss.values()):
    sys.exit("check failed: some light files were not found")
zp = np.array([x[0] for x in planets["g2"] if x[0] is not None])
if len(zp) < 20:
    sys.exit("UNCLEAR: under 20 judged G2 planet crossings")
cut = float(np.quantile(zp, 0.9))
print(f"cut fixed on G2 held-planet crossings: z {cut:.2f} (median z {np.median(zp):.2f})")
# check that can fail
tests = [x for x in planets["g2"] if x[0] is not None and x[0] < cut / 2][:20]
up = [z(x[1], x[2], x[3], bump=2 * cut + 10) for x in tests]
print(f"check: {sum(u > cut for u in up)} of {len(up)} quiet planet moments go above the cut when a background jump is added")
if not tests or not all(u > cut for u in up):
    sys.exit("check failed: the statistic does not see an added background jump")
out = {}
for c in ("g2", "g3"):
    q = [x[0] for x in planets[c] if x[0] is not None]
    out[c, "loss"] = (np.mean([x > cut for x in q]) if q else float("nan"), len(q))
    print(f"{c}: held-planet crossings above the cut {100 * out[c, 'loss'][0]:.0f}% of {len(q)}")
    for t in TYPES:
        for arm in ("real", "flip"):
            v = [x for x, f in events[c, arm] if x is not None and t in f]
            out[c, t, arm] = (np.mean([x > cut for x in v]) if v else float("nan"), len(v))
        print(f"   {t:9s} dips above the cut {100 * out[c, t, 'real'][0]:.0f}% of {out[c, t, 'real'][1]}, bumps {100 * out[c, t, 'flip'][0]:.0f}% of {out[c, t, 'flip'][1]}")
loss, n = out["g3", "loss"]
win = [t for t in TYPES if n >= 20 and loss <= 0.15 and all(out["g3", t, a][1] >= 30 and out["g3", t, a][0] >= 0.7 for a in ("real", "flip"))]
print("RULE:", f"PASS for {win}: price a small pixel trial or a bench" if win else
      ("UNCLEAR: under 20 judged G3 planet crossings" if n < 20 else "FAIL: the sky background does not pay for a release"))
