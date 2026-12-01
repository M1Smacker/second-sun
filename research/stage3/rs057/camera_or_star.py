r"""RS-057 (Claude, 1 Dec 2026): do the slow wiggles on our too-faint stars come from the CAMERA or from each STAR? Committed before any light was opened for it.
WHY: RS-056 said NARROW (about 95% of faint-star noise is in both QLP and SPOC). Its rule says to test this before we build our own extraction.
SAMPLE: targets = the T 12 to 14 star-sectors of too-faint choosing planets (as in RS-056), in 40 sectors picked by a fixed hash.
Comparison stars = every design star with light in those sectors. No G1, no hold-out. T175 example stars are left out without being named.
LIGHT: frozen loader, safe windows, eclipse mask, smoothing and the 10-hour box. For each star-sector, the product with the lowest 10-hour noise.
TEST 1 (shared with neighbours on the same chip). Box means go on a 1-hour grid. Similarity of two stars = robust correlation squared
 (from the scatter of their sum and difference; at least 100 shared hours). For each target: the mean over stars on the SAME camera and chip
 (at least 2) minus the mean over stars on OTHER cameras in the same sector (at least 5), which shows chance. E = its mean: one value per star, then over stars.
 4,000 whole-star bootstraps (seed 2026120157).
POSITIVE CONTROL: mix made-up camera trends into every series (three shared by each chip, random mix and sign for each star, smooth over about 5 hours)
 so that they make 55.6% of its variance. Removing that much would make the signal 1.5 times stronger, step B's own mark.
 The same steps give E_pc, the middle of 20 draws; its 'low' is the 2.5% bootstrap value of that middle draw. If E_pc low is not above 0.03, the test cannot see
 such a problem, and the verdict is NOT TESTED. Real shared wiggles stay underneath, so the control is slightly generous.
TEST 2 (does the noise follow the star from sector to sector?) Uses RS-056's saved rows: T 12 to 14 targets, log(lowest 10 h noise / physical limit). For stars
 with 2 or more sectors, ICC = the share of the variation that stays with the star (one-way, unequal groups), with 4,000 whole-star bootstraps. Crowding and a wrong magnitude also stay with the star.
DECISION (at least 30 target stars in test 1 and in test 2, otherwise NOT TESTED):
 E low >= E_pc                           -> CAMERA: chip-wide wiggles are big enough; build step B.
 E high < E_pc low AND ICC >= 0.5        -> NOT MAINLY A CHIP-WIDE CAMERA PROBLEM: no pixel extraction is built just to remove it. The main work moves
                                            to wiggles that belong to the star or its closest neighbours, in this order: tell them apart first, then choose a method.
 otherwise                               -> UNCLEAR: not shown to come from the camera; step B stays on hold.
CANNOT SEE: camera effects on only one star, or nearby stars whose light mixes with the target (a pixel model could still help there).
EXPLORATORY, decides nothing: noise ratio against crowding (CROWDSAP, where the file has it), and E for targets whose best product is QLP only.
Run: .venv\Scripts\python.exe -I -B research\stage3\rs057\camera_or_star.py selftest | measure g2 | measure g3 | report"""
import collections, csv, glob, hashlib, json, math, pathlib, sys
import numpy as np

ROOT = "D:/second-sun"
OUT = pathlib.Path(f"{ROOT}/data/camera-or-star-2026-12-01")
sys.path.insert(0, f"{ROOT}/research/stage3/rs056")
sys.path.insert(0, f"{ROOT}/research/stage3/t176")
import light_ceiling as L
from step_a import mad

NSEC, FC, SEED = 40, 1 - 1 / 1.5 ** 2, 2026120157


def sample():
    """targets {(tic, sec)}, magnitudes, sectors, design stars {tic: campaign} without the T175 example stars"""
    hidden = {int(json.load(open(p))["star"]) for p in glob.glob(f"{ROOT}/data/t175/truth-*.json")}      # never printed
    _, _, star, m, faint, rows = L.buckets()
    tg = {(star[k], int(x["sec"])) for k in faint if m[k] >= 12 and star[k] not in hidden for x in rows[k]}
    mag = {star[k]: m[k] for k in faint}
    secs = sorted({s for _, s in tg}, key=lambda s: hashlib.sha256(f"RS057|{s}".encode()).hexdigest())[:NSEC]
    des = {}
    with open(f"{ROOT}/targets/r1_targets.csv", encoding="utf-8-sig") as f:
        for r in csv.DictReader(l for l in f if not l.startswith("#")):
            if r["list"] in ("g2", "g3") and r["design_seen"] == "1" and int(r["tic"]) not in hidden:
                des.setdefault(int(r["tic"]), r["list"])
    return {x for x in tg if x[1] in set(secs)}, mag, set(secs), des


def grid(c, m):
    """box means on a 1-hour grid; empty where no box centre is within 1 hour"""
    k = np.isfinite(m) & np.isfinite(c)
    c, m = np.asarray(c)[k], np.asarray(m)[k]
    h = np.arange(math.floor(c[0] * 24), math.ceil(c[-1] * 24) + 1)
    j = np.searchsorted(c, h / 24).clip(1, len(c) - 1)
    j = np.where(np.abs(c[j - 1] - h / 24) < np.abs(c[j] - h / 24), j - 1, j)
    y = np.where(np.abs(c[j] - h / 24) < 1 / 24, m[j], np.nan)
    return int(h[0]), y


def init(camp, secs):
    from step_a import frozen
    global G
    G = frozen(camp)
    G.update(camp=camp, secs=secs)


def job(tic):
    from astropy.io import fits
    S2, A, PM = G["S2"], G["A"], G["PM"]
    best, why = {}, collections.Counter()
    for p in sorted(glob.glob(f"{ROOT}/data/{G['camp']}/{tic}/*.fits")):
        try:
            h0 = fits.getheader(p, 0)
            sec, cam, ccd = h0.get("SECTOR"), h0.get("CAMERA"), h0.get("CCD")
            if sec not in G["secs"]:
                continue
            t, f, _, info = S2.load(p, info=True)
            if info["needs_windows"]:
                nbw, nn = A.neighbour_windows(sec, cam, ccd, tic)
                own = next(iter(glob.glob(f"{ROOT}/data/{G['camp']}/{tic}/tess*-s{sec:04d}-{tic:016d}-*_lc.fits")), None)
                k = S2.in_windows(t, S2.good_windows(own)) if own else (S2.in_windows(t, nbw) if nn >= 2 else np.zeros(len(t), bool))
                t, f = t[k], f[k]
            if len(t) < 200:
                why["too little light"] += 1
                continue
            o = np.argsort(t)
            t, f = PM.mask_runs(t[o], f[o], A.PER.get(tic, []), tic)[:2]
            if len(t) < 200:
                why["too little light"] += 1
                continue
            c, _, m = S2.Prod(t, f).scores(10)
            m = np.asarray(m, float)
            s = mad(m)
            if np.isfinite(m).sum() < 100 or not s > 0:
                why["too few boxes"] += 1
                continue
            crowd = fits.getheader(p, 1).get("CROWDSAP")
            if sec not in best or s < best[sec]["s"]:
                h, y = grid(c, m)
                best[sec] = dict(tic=tic, sec=sec, cam=cam, ccd=ccd, s=float(s), prod=info["product"], h=h,
                                 crowd=crowd if crowd is not None else best.get(sec, {}).get("crowd"),
                                 y=[None if not np.isfinite(v) else round(float((v - np.nanmedian(m)) / s), 4) for v in y])
            elif crowd is not None and best[sec]["crowd"] is None:
                best[sec]["crowd"] = crowd
        except Exception as e:
            why[f"error {type(e).__name__}"] += 1
    return list(best.values()), why


def measure(camp):
    res = OUT / f"series-{camp}.json"
    if res.exists():
        sys.exit("already measured")
    _, _, secs, des = sample()
    import multiprocessing as mp
    todo = sorted(t for t, c in des.items() if c == camp)
    rows, why = [], collections.Counter()
    with mp.Pool(3, initializer=init, initargs=(camp, secs)) as pool:
        for i, (r, w) in enumerate(pool.imap_unordered(job, todo)):
            rows += r
            why += w
            if i % 50 == 0:
                print(camp, i + 1, "of", len(todo), flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    res.write_text(json.dumps(dict(rows=rows, why=why)), encoding="utf-8")
    print(camp, "measured; no result is printed here", flush=True)


def r2(a, b):
    """robust correlation squared of two series (start hour, values)"""
    lo, hi = max(a[0], b[0]), min(a[0] + len(a[1]), b[0] + len(b[1]))
    if hi - lo < 100:
        return None
    x, y = a[1][lo - a[0]:hi - a[0]], b[1][lo - b[0]:hi - b[0]]
    k = np.isfinite(x) & np.isfinite(y)
    if k.sum() < 100:
        return None
    x, y = x[k], y[k]
    sx, sy = mad(x), mad(y)
    if not (sx > 0 and sy > 0):
        return None
    p, q = mad(x / sx + y / sy) ** 2, mad(x / sx - y / sy) ** 2
    return ((p - q) / (p + q)) ** 2 if p + q > 0 else None


def excess(S, targets):
    """one value per target star: same chip minus other cameras, averaged over its sectors"""
    by, per = collections.defaultdict(list), collections.defaultdict(list)
    for s in S:
        by[s["sec"]].append(s)
    for s in S:
        if (s["tic"], s["sec"]) not in targets:
            continue
        same, other = [], []
        for o in by[s["sec"]]:
            if o["tic"] == s["tic"]:
                continue
            chip = (o["cam"], o["ccd"]) == (s["cam"], s["ccd"])
            if chip or o["cam"] != s["cam"]:
                v = r2((s["h"], s["z"]), (o["h"], o["z"]))
                if v is not None:
                    (same if chip else other).append(v)
        if len(same) >= 2 and len(other) >= 5:
            per[s["tic"]].append((np.mean(same) - np.mean(other), np.mean(same), np.mean(other)))
    return {t: np.mean(v, axis=0) for t, v in per.items()}


def boot(v, f=np.mean):
    v, r = np.asarray(v), np.random.default_rng(SEED)
    b = [f(v[r.integers(0, len(v), len(v))]) for _ in range(4000)]
    return float(f(v)), float(np.quantile(b, .025)), float(np.quantile(b, .975))


def control(S, seed, fc=FC, k=3):
    """mix k made-up chip trends into every series so they make fc of its variance"""
    r, T, out = np.random.default_rng([SEED, seed]), {}, []
    kern = np.exp(-0.5 * (np.arange(-20, 21) / 5) ** 2)
    span = {}
    for s in S:
        key = s["sec"], s["cam"], s["ccd"]
        a, b = span.get(key, (s["h"], s["h"]))
        span[key] = min(a, s["h"]), max(b, s["h"] + len(s["z"]))
    for key in sorted(span):
        a, b = span[key]
        w = [np.convolve(r.normal(0, 1, b - a + 40), kern, "valid") for _ in range(k)]
        T[key] = a, [x / np.std(x) for x in w]
    for s in S:
        a, w = T[s["sec"], s["cam"], s["ccd"]]
        c = r.normal(0, 1, k)
        c /= np.sqrt((c ** 2).sum())
        i = s["h"] - a
        out.append({**s, "z": math.sqrt(1 - fc) * s["z"] + math.sqrt(fc) * sum(x * y[i:i + len(s["z"])] for x, y in zip(c, w))})
    return out


def icc(groups):
    g = [np.asarray(v) for v in groups if len(v) >= 2]
    n = np.array([len(v) for v in g])
    N, K = n.sum(), len(g)
    mean = np.concatenate(g).mean()
    msb = sum(len(v) * (v.mean() - mean) ** 2 for v in g) / (K - 1)
    msw = sum(((v - v.mean()) ** 2).sum() for v in g) / (N - K)
    n0 = (N - (n ** 2).sum() / N) / (K - 1)
    return (msb - msw) / (msb + (n0 - 1) * msw)


def decide(E, pc, I, n1, n2):
    if n1 < 30 or n2 < 30 or not pc[1] > 0.03:
        return "NOT TESTED"
    if E[1] >= pc[0]:
        return "CAMERA"
    if E[2] < pc[1] and I >= 0.5:
        return "NOT MAINLY A CHIP-WIDE CAMERA PROBLEM"
    return "UNCLEAR"


def report():
    targets, mag, secs, des = sample()
    S, why = [], collections.Counter()
    for c in ("g2", "g3"):
        j = json.loads((OUT / f"series-{c}.json").read_text(encoding="utf-8"))
        S += j["rows"]
        why += collections.Counter(j["why"])
    for s in S:
        s["z"] = np.array([np.nan if v is None else v for v in s.pop("y")], float)
    print(f"sectors {len(secs)}; star-sectors with a series {len(S)}; wanted target star-sectors {len(targets)}; left out: {dict(why) or 'none'}")
    ex = excess(S, targets)
    v = np.array(list(ex.values()))
    E = boot(v[:, 0])
    print(f"TEST 1: {len(v)} target stars; similarity squared, same chip {v[:, 1].mean():.4f}, other cameras {v[:, 2].mean():.4f}; E = {E[0]:.4f} ({E[1]:.4f} to {E[2]:.4f})")
    pcs = sorted((boot([x[0] for x in excess(control(S, k), targets).values()]) for k in range(20)), key=lambda x: x[0])
    pc = pcs[len(pcs) // 2]
    print(f"positive control (camera trends = {100 * FC:.1f}% of the variance, worth 1.5 times): E_pc = {pc[0]:.4f}, low {pc[1]:.4f}; 20 draws {pcs[0][0]:.4f} to {pcs[-1][0]:.4f}")
    for f in (0.1, 0.2, 0.36):
        x = [np.mean([y[0] for y in excess(control(S, k, fc=f), targets).values()]) for k in range(5)]
        print(f"  for scale, made-up camera trends of {100 * f:.0f}% of the variance ({1 / math.sqrt(1 - f):.2f} times): E = {np.median(x):.4f} (5 draws, on top of the real light)")
    q = collections.defaultdict(list)
    crowd = collections.defaultdict(list)
    cr = {(s["tic"], s["sec"]): s["crowd"] for s in S}
    for c in ("g2", "g3"):
        for x in json.loads((L.OUT / f"rows-{c}.json").read_text(encoding="utf-8"))["rows"]:
            if mag.get(x["tic"], 0) < 12:
                continue
            y = [d["n"]["10"] / d["lim"]["10"] for d in x.get("L1", {}).values() if np.isfinite(d["n"]["10"]) and d["n"]["10"] > 0 and d["lim"]["10"] > 0]
            if y:
                q[x["tic"]].append(math.log(min(y)))
                if cr.get((x["tic"], x["sec"])) is not None:
                    crowd[x["tic"]].append((math.log(min(y)), cr[x["tic"], x["sec"]]))
    g = [v for v in q.values() if len(v) >= 2]
    I = icc(g)
    r = np.random.default_rng(SEED)
    b = [icc([g[i] for i in r.integers(0, len(g), len(g))]) for _ in range(4000)]
    print(f"TEST 2: {len(g)} stars with 2 or more sectors ({sum(map(len, g))} star-sectors); share of the variation that stays with the star: {I:.2f} ({np.quantile(b, .025):.2f} to {np.quantile(b, .975):.2f})")
    print("DECISION:", decide(E, pc, I, len(v), len(g)))
    from scipy.stats import spearmanr
    c = np.array([np.mean(x, axis=0) for x in crowd.values()])
    if len(c) >= 15:
        print(f"exploratory: noise ratio against target's share of the light (CROWDSAP), one value per star: Spearman {spearmanr(c[:, 0], c[:, 1])[0]:.2f} ({len(c)} stars; negative = more crowding, more noise)")
    best = {(s["tic"], s["sec"]): s["prod"] for s in S}
    e2 = excess(S, {x for x in targets if best.get(x) == "QLP"})
    if len(e2) >= 15:
        z = boot([x[0] for x in e2.values()])
        print(f"exploratory: targets whose best product is QLP: E = {z[0]:.4f} ({z[1]:.4f} to {z[2]:.4f}); {len(e2)} stars")


def selftest():
    r = np.random.default_rng(3)
    kern = np.exp(-0.5 * (np.arange(-20, 21) / 5) ** 2)

    def world(fc, seed):
        rr, S, tg = np.random.default_rng(seed), [], set()
        for sec in range(6):
            for i in range(112):
                z = np.convolve(rr.normal(0, 1, 640), kern, "valid")
                z = z / np.std(z)
                z[250:280] = np.nan
                s = dict(tic=1000 * sec + i, sec=sec, cam=1 + i % 4, ccd=1 + (i // 4) % 4, h=0, z=z)
                S.append(s)
                if i < 16:
                    tg.add((s["tic"], sec))
        return (control(S, seed, fc=fc) if fc else S), tg
    z0 = boot([x[0] for x in excess(*world(0, 1)).values()])
    z1 = boot([x[0] for x in excess(*world(FC, 2)).values()])
    z2 = boot([x[0] for x in excess(*world(0.2, 3)).values()])
    S, tg = world(0, 4)
    p0 = boot([x[0] for x in excess(control(S, 9), tg).values()])
    a = r.normal(0, 1, 4000)
    x, y = (0, a + r.normal(0, 1, 4000)), (0, a + r.normal(0, 1, 4000))
    h, gy = grid(np.array([10.0, 10.05, 10.1, 10.5]), np.array([1., 2., 3., 4.]))
    per = [r.normal(m, .5, 3) for m in r.normal(0, 1, 2000)]
    neg = [r.normal(0, 1, 3) for _ in range(2000)]
    chk = [("no camera trend gives about zero", z0[1] < 0 < z0[2], z0[0]), ("a 1.5 times camera trend is seen", z1[1] > 0.03, z1[0]),
           ("a weaker trend gives a smaller value", z2[0] < z1[0], z2[0]), ("the control finds its own trend", abs(p0[0] - z1[0]) < 0.03, p0[0]),
           ("known correlation of 0.5 (squared 0.25)", abs(r2(x, y) - 0.25) < 0.04, r2(x, y)), ("its sign does not matter", abs(r2(x, (0, -y[1])) - 0.25) < 0.04, 0),
           ("too short gives no value", r2((0, a[:150]), (100, a[:150])) is None, 0), ("gaps stay empty", np.isnan(gy).any() and np.isfinite(gy).any() and h == 240, 0),
           ("noise that stays with the star (truth 0.8)", abs(icc(per) - 0.8) < 0.05, icc(per)), ("noise that does not (truth 0)", abs(icc(neg)) < 0.05, icc(neg)),
           ("decisions", [decide((.3, .2, .4), (.15, .1), .1, 40, 40), decide((.01, 0, .02), (.15, .1), .6, 40, 40), decide((.01, 0, .02), (.15, .1), .4, 40, 40),
                          decide((.01, 0, .02), (.15, .03), .6, 40, 40), decide((.01, 0, .02), (.15, .1), .6, 29, 40)] ==
            ["CAMERA", "NOT MAINLY A CHIP-WIDE CAMERA PROBLEM", "UNCLEAR", "NOT TESTED", "NOT TESTED"], 0)]
    for n, ok, v in chk:
        print("pass" if ok else "FAIL", "|", n, "|", round(float(v), 4))
    sys.exit(0 if all(c[1] for c in chk) else 1)


if __name__ == "__main__":
    {"selftest": selftest, "measure": lambda: measure(sys.argv[2]), "report": report}[sys.argv[1]]()
