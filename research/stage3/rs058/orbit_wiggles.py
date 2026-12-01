r"""RS-058 (Claude, 1 Dec 2026): can a star's OTHER sectors predict its slow wiggles, through the binary's orbit? Committed before any light was opened for it.
WHY: RS-056 and RS-057: the noise that hides our too-faint planets is in both products and is not mainly chip-wide. Some of it may be the pair's own repeating
light (stretched stars, reflected light). Old test 024 learned that shape from the SAME sector and needed 3 cycles, so it changed nothing for pairs of 14 days
or longer. Here every sector is predicted ONLY from other sectors, so a dip in the searched sector cannot train its own cleaning (T170's lesson).
SAMPLE: the design stars of all 232 too-faint choosing planets. T175 example stars are left out, not named, and get no gain. No G1 and no hold-out.
LIGHT: frozen loader, safe windows, eclipse mask, smoothing and bins. In each sector, the product with the lowest 10-hour noise. One scored sector is tested at a time.
MODEL: fold by the catalogue period the frozen mask uses (otherwise the target list's). From the 8 nearest OTHER sectors, take the middle value of each sector in 2-hour bins, then
the middle of the sectors. A bin needs 2 or more sectors; join bins in a straight line. At least 3 other sectors are needed. Multiply by beta (0 to 1), found only
in the training sectors: the slope of each on the model made from the others. So beta is near 0 if nothing repeats.
TEST: use only times the model covers (at least half of the sector's bins), both before and after subtracting beta x model.
 Gain = noise before / noise after for each of the crossing's box lengths; below 1 is kept. Too little data or coverage: gain 1.
CONTROLS on the same light:
 wrong period (3.7% longer and 3.7% shorter; the mean of the two gains): each star's middle gain, then the middle of the stars, must be 0.97 to 1.03;
 planted orbit wiggle (same shape in every sector, added after the mask and before smoothing; its size aims for 1.5 times the 10-hour noise): of the
 possible gain on a log scale, the model must win back at least 0.5 in the middle of the stars. Its period is exact, so this control is generous.
 If either control fails, or fewer than 40 stars give a gain, the verdict is NOT TESTED.
REPORT AND DECISION: points of the whole mix that reach 7 when each crossing's old SNR is multiplied by its own gain (gain 1 if not measured), times 0.74 after checks.
 10 or more: WORTH A FULL DESIGN. 5 to under 10: ONLY AS PART OF ONE COMMITTED DESIGN. Under 5: STOP, orbit-repeating wiggles are not the route.
LIMITS: detection before checks, and a star that loses from this is not counted against planets found today. Catalogue period errors blur old sectors. No alarm is
counted. A planet crossing at the same phase in other sectors could enter the model (rare; the middle value of the sectors protects it).
Spots that change between sectors cannot be predicted this way. P does not change.
Run: .venv\Scripts\python.exe -I -B research\stage3\rs058\orbit_wiggles.py selftest | measure g2 | measure g3 | report"""
import collections, csv, glob, json, math, pathlib, sys
import numpy as np

ROOT = "D:/second-sun"
OUT = pathlib.Path(f"{ROOT}/data/orbit-wiggles-2026-12-01")
sys.path.insert(0, f"{ROOT}/research/stage3/rs056")
sys.path.insert(0, f"{ROOT}/research/stage3/t176")
import light_ceiling as L
from step_a import mad

PASS, NEAR, STEP_H = 0.74, 8, 2.0


def nbins(P):
    return max(int(round(P * 24 / STEP_H)), 8)


def shape(bt, bf, P):
    """middle value per orbit bin for one sector (NaN where there is no light)"""
    n, k = nbins(P), np.isfinite(bf)
    b = np.minimum((((bt[k] % P) / P) * n).astype(int), n - 1)
    y, out = bf[k], np.full(n, np.nan)
    o = np.argsort(b, kind="stable")
    b, y = b[o], y[o]
    for i, j, v in zip(*[np.unique(b, return_index=True)[1], np.append(np.unique(b, return_index=True)[1][1:], len(b)), np.unique(b)]):
        out[v] = np.median(y[i:j])
    return out


def model(shapes):
    a = np.array(shapes)
    n = np.isfinite(a).sum(0)
    out = np.full(a.shape[1], np.nan)
    if (n >= 2).any():
        out[n >= 2] = np.nanmedian(a[:, n >= 2], axis=0)
    return out


def at(m, bt, P):
    """the model at the given times: straight lines between bin middles; NaN unless both neighbours exist"""
    n = len(m)
    x = (bt % P) / P * n - 0.5
    i = np.floor(x).astype(int)
    w = x - i
    return (1 - w) * m[i % n] + w * m[(i + 1) % n]


def slope(bt, bf, m, P):
    p = at(m, bt, P)
    k = np.isfinite(p) & np.isfinite(bf)
    if k.sum() < 50:
        return None
    x, y = p[k] - p[k].mean(), bf[k] - np.median(bf[k])
    y = np.clip(y, -5 * mad(y), 5 * mad(y))
    return (x * y).sum(), (x * x).sum()


def predict(test, train, P):
    """beta x model at the test sector's bins, made only from the training sectors; None if there are too few"""
    if len(train) < 3:
        return None, None
    sh = [shape(*s, P) for s in train]
    num = den = 0.0
    for i, s in enumerate(train):
        r = slope(*s, model(sh[:i] + sh[i + 1:]), P)
        if r:
            num, den = num + r[0], den + r[1]
    beta = min(max(num / den, 0), 1) if den > 0 else 0.0
    return beta * at(model(sh), test[0], P), beta


def box_noise(S2, bt, bf, bd, hours):
    return {h: mad(np.asarray(S2.box_scores(bt, bf, h, bin_d=bd)[2], float)) for h in hours}


def gain(S2, test, bd, train, P, hours):
    p, beta = predict(test, train, P)
    if p is None:
        return None
    bt, bf = test
    k = np.isfinite(p) & np.isfinite(bf)
    if k.sum() < 0.5 * np.isfinite(bf).sum():
        return None
    a, b = np.where(k, bf, np.nan), np.where(k, bf - p, np.nan)
    na, nb = box_noise(S2, bt, a, bd, hours), box_noise(S2, bt, b, bd, hours)
    g = {str(h): na[h] / nb[h] for h in hours if np.isfinite(na[h]) and np.isfinite(nb[h]) and nb[h] > 0}
    return dict(g=g, beta=round(float(beta), 3), before={str(h): na[h] for h in hours}, after={str(h): nb[h] for h in hours}) if g else None


def planted(t, P, size):
    n1, n2 = max(round(P / 1.0), 1), max(round(P / 1.5), 1)
    return size / 0.81 * (np.sin(2 * np.pi * n1 * t / P + 0.4) + np.sin(2 * np.pi * n2 * t / P + 1.9))


def evaluate(S2, D, want, P):
    """D = {sector: (t, f, 10-hour noise)} after the mask; want = {sector: box lengths}"""
    out, real, inj = [], {}, {}
    size = 1.118 * float(np.median([v[2] for v in D.values()]))
    for s, (t, f, _) in D.items():
        for store, ff in ((real, f), (inj, f + planted(t, P, size))):
            pr = S2.Prod(t, ff)
            store[s] = (np.asarray(pr.bt), np.asarray(pr.bf) - np.nanmedian(pr.bf), pr.bd)
    for s, hours in want.items():
        if s not in D:
            continue
        near = sorted((x for x in D if x != s), key=lambda x: (abs(x - s), x))[:NEAR]
        tr, ti = [real[x][:2] for x in near], [inj[x][:2] for x in near]
        r = dict(sec=s, train=len(near), main=gain(S2, real[s][:2], real[s][2], tr, P, hours))
        w = [gain(S2, real[s][:2], real[s][2], tr, P * k, [10]) for k in (1.037, 0.963)]
        r["wrong"] = [x["g"]["10"] for x in w if x and "10" in x["g"]]
        j = gain(S2, inj[s][:2], inj[s][2], ti, P, [10])
        if j and r["main"] and "10" in j["g"] and "10" in r["main"]["g"]:
            p0, p1 = predict(real[s][:2], tr, P)[0], predict(inj[s][:2], ti, P)[0]
            k = np.isfinite(p0) & np.isfinite(p1) & np.isfinite(real[s][1]) if len(real[s][1]) == len(inj[s][1]) else None
            if k is not None:
                clean = box_noise(S2, real[s][0], np.where(k, real[s][1], np.nan), real[s][2], [10])[10]
                r["planted"] = dict(possible=j["before"]["10"] / clean if clean > 0 else None, after=j["g"]["10"])
        out.append(r)
    return out


def init(camp, per, want):
    from step_a import frozen
    global G
    G = frozen(camp)
    G.update(camp=camp, per=per, want=want)


def job(tic):
    from astropy.io import fits
    S2, A, PM = G["S2"], G["A"], G["PM"]
    D, why = {}, collections.Counter()
    try:
        c = PM.cat().get(int(tic))
        P = float(c["P"]) if c is not None and np.isfinite(c.get("P", np.nan)) else G["per"][tic]
        for p in sorted(glob.glob(f"{ROOT}/data/{G['camp']}/{tic}/*.fits")):
            sec, cam, ccd = A.head(pathlib.Path(p))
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
            s = mad(np.asarray(S2.Prod(t, f).scores(10)[2], float))
            if np.isfinite(s) and s > 0 and (sec not in D or s < D[sec][2]):
                D[sec] = t, f, float(s)
        return dict(tic=tic, P=P, nsec=len(D), rows=evaluate(S2, D, G["want"][tic], P) if len(D) >= 4 else []), why
    except Exception as e:
        why[f"error {type(e).__name__}: {str(e)[:60]}"] += 1
        return dict(tic=tic, P=None, nsec=len(D), rows=[]), why


def measure(camp):
    res = OUT / f"rows-{camp}.json"
    if res.exists():
        sys.exit("already measured")
    hidden = {int(json.load(open(p))["star"]) for p in glob.glob(f"{ROOT}/data/t175/truth-*.json")}      # never printed
    _, _, star, _, faint, rows = L.buckets()
    want, per = collections.defaultdict(lambda: collections.defaultdict(set)), {}
    for k in faint:
        if k[0] == camp and star[k] not in hidden:
            for x in rows[k]:
                want[star[k]][int(x["sec"])] |= {x["box"], 10}
    with open(f"{ROOT}/targets/r1_targets.csv", encoding="utf-8-sig") as f:
        for r in csv.DictReader(l for l in f if not l.startswith("#")):
            if r["list"] == camp and r["design_seen"] == "1":
                per[int(r["tic"])] = float(r["p_bin_d"])
    want = {t: {s: sorted(h) for s, h in d.items()} for t, d in want.items()}
    got, why = [], collections.Counter()
    import multiprocessing as mp
    with mp.Pool(4, initializer=init, initargs=(camp, per, want)) as pool:
        for i, (r, w) in enumerate(pool.imap_unordered(job, sorted(want))):
            got.append(r)
            why += w
            print(camp, i + 1, "of", len(want), flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    res.write_text(json.dumps(dict(rows=got, why=why)), encoding="utf-8")
    print(camp, "measured; no result is printed here", flush=True)


def decide(pts_after, wrong, won, n):
    if n < 40 or not 0.97 <= wrong <= 1.03 or not won >= 0.5:
        return "NOT TESTED"
    return "WORTH A FULL DESIGN" if pts_after >= 10 else "ONLY AS PART OF ONE COMMITTED DESIGN" if pts_after >= 5 else "STOP"


def report():
    pc, keys, star, m, faint, rows = L.buckets()
    F, per, why = {}, {}, collections.Counter()
    main, wrong, won, possible, betas = (collections.defaultdict(list) for _ in range(5))
    for c in ("g2", "g3"):
        j = json.loads((OUT / f"rows-{c}.json").read_text(encoding="utf-8"))
        why += collections.Counter(j["why"])
        for s in j["rows"]:
            for r in s["rows"]:
                if not r["main"]:
                    continue
                per[s["tic"]] = s["P"]
                for h, g in r["main"]["g"].items():
                    F[c, s["tic"], r["sec"], h] = g
                betas[s["tic"]].append(r["main"]["beta"])
                if "10" in r["main"]["g"]:
                    main[s["tic"]].append(r["main"]["g"]["10"])
                if len(r["wrong"]) == 2:
                    wrong[s["tic"]].append(np.mean(r["wrong"]))
                q = r.get("planted")
                if q and q["possible"] and q["possible"] > 1.1:
                    won[s["tic"]].append(math.log(max(q["after"], 1e-3)) / math.log(q["possible"]))
                    possible[s["tic"]].append(q["possible"])
    mid = lambda d: np.array([np.median(v) for v in d.values()])
    mag = {star[k]: m[k] for k in faint}
    rg = np.random.default_rng(2026120158)
    v = mid(main)
    b = np.median(v[rg.integers(0, len(v), (4000, len(v)))], axis=1)
    print("left out:", dict(why) or "none")
    print(f"stars with a gain: {len(v)}; star-sectors: {sum(map(len, main.values()))}; middle beta {np.median(mid(betas)):.2f}")
    print(f"10 h gain from other sectors: middle of the stars {np.median(v):.3f} ({np.quantile(b, .025):.3f} to {np.quantile(b, .975):.3f}); half between {np.quantile(v, .25):.2f} and {np.quantile(v, .75):.2f}; "
          f"stars with 1.5 or more: {(v >= 1.5).sum()}; below 0.95: {(v < 0.95).sum()}")
    for lab, f in (("T under 12", lambda t: mag[t] < 12), ("T 12 to 14", lambda t: mag[t] >= 12), ("binary under 10 d", lambda t: per[t] < 10),
                   ("binary 10 to 20 d", lambda t: 10 <= per[t] < 20), ("binary 20 d or more", lambda t: per[t] >= 20)):
        x = np.array([np.median(g) for t, g in main.items() if f(t)])
        if len(x) >= 10:
            print(f"  {lab}: middle gain {np.median(x):.3f}; stars with 1.5 or more: {(x >= 1.5).sum()} of {len(x)}")
    w, z = float(np.median(mid(wrong))), float(np.median(mid(won))) if won else float("nan")
    print(f"wrong-period control: middle gain {w:.3f} ({len(wrong)} stars; must be 0.97 to 1.03)")
    print(f"planted orbit wiggle: possible gain {np.median(mid(possible)) if possible else float('nan'):.2f}; share of it won back on a log scale {z:.2f} ({len(won)} stars; must be at least 0.5)")

    def pts(ks):
        n = np.bincount([pc[k]["bin"] for k in keys], minlength=5)
        a = np.bincount([pc[k]["bin"] for k in ks], minlength=5) if ks else np.zeros(5)
        return 100 * float(np.mean(a / n))
    own = total = 0
    hit = []
    for k in faint:
        best = 0
        for x in rows[k]:
            q = k[0], star[k], int(x["sec"]), str(x["box"])
            total, own = total + 1, own + (q in F)
            best = max(best, x["snr"] * F.get(q, 1.0))
        if best >= 7:
            hit.append(k)
    p = pts(hit)
    print(f"points reaching 7: {p:.1f} ({PASS * p:.1f} after checks); on T 12 to 14 stars {pts([k for k in hit if m[k] >= 12]):.1f}; {own} of {total} crossing rows used their own gain, the rest 1")
    print("DECISION:", decide(PASS * p, w, z, len(v)))


def selftest():
    from step_a import frozen
    S2 = frozen("g2")["S2"]
    r = np.random.default_rng(11)
    P = 17.3

    def star(amp, repeat=True, nsec=7, sd=1e-3):
        D = {}
        for i in range(nsec):
            t = np.concatenate([np.arange(0, 12, 1 / 48), np.arange(13, 25, 1 / 48)]) + 27.4 * (3 * i)
            ph = 0 if repeat else r.uniform(0, 2 * np.pi)
            w = amp * (np.sin(2 * np.pi * 17 * t / P + ph) + np.sin(2 * np.pi * 12 * t / P + 2 * ph))
            D[3 * i] = t, 1 + w + r.normal(0, sd, len(t))
        return {s: (t, f, mad(np.asarray(S2.Prod(t, f).scores(10)[2], float))) for s, (t, f) in D.items()}

    def run(*a, **k):
        x = [evaluate(S2, D, {9: [10]}, P)[0] for D in (star(*a, **k) for _ in range(12))]
        x = [y for y in x if y["main"]]
        return x, np.median([y["main"]["g"]["10"] for y in x]), np.median([y["main"]["beta"] for y in x])
    a, ga, ba = run(1e-3)
    _, gb, bb = run(1e-3, repeat=False)
    c, gc, bc = run(0)
    wa = np.median([np.mean(y["wrong"]) for y in a if len(y["wrong"]) == 2])
    won = np.median([math.log(y["planted"]["after"]) / math.log(y["planted"]["possible"]) for y in c if y.get("planted")])
    poss = np.median([y["planted"]["possible"] for y in c if y.get("planted")])
    D = star(1e-3)
    few = evaluate(S2, {s: D[s] for s in list(D)[:4]}, {9: [10]}, P)
    none = evaluate(S2, {s: D[s] for s in list(D)[1:4]}, {9: [10]}, P)
    # a dip in the searched sector must keep its depth: the model is the same with and without it
    pr = {s: S2.Prod(t, f) for s, (t, f, _) in D.items()}
    tr = [(pr[s].bt, pr[s].bf - np.nanmedian(pr[s].bf)) for s in D if s != 9]
    y0 = pr[9].bf - np.nanmedian(pr[9].bf)
    dip = np.where(np.abs(pr[9].bt - (D[9][0][0] + 5)) < 0.2, 0.004, 0)
    same = np.nanmax(np.abs(predict((pr[9].bt, y0), tr, P)[0] - predict((pr[9].bt, y0 - dip), tr, P)[0]))
    up = predict((pr[9].bt, -y0), [(x, -y) for x, y in tr], P)
    dn = predict((pr[9].bt, y0), tr, P)
    flip = np.nanmax(np.abs(up[0] + dn[0]))
    chk = [("a repeating wiggle is removed", ga > 1.5, ga), ("its beta is near 1", ba > 0.8, ba), ("a wiggle that changes each sector gives no gain", 0.95 < gb < 1.05, gb),
           ("its beta is small", bb < 0.4, bb), ("pure noise gives no gain", 0.95 < gc < 1.03, gc), ("the wrong period gives no gain", 0.95 < wa < 1.05, wa),
           ("the planted control is about 1.5", 1.3 < poss < 1.75, poss), ("the planted control is won back", won > 0.5, won),
           ("3 training sectors are enough", bool(few and few[0]["main"]), len(few)), ("2 training sectors give no result", bool(none) and none[0]["main"] is None, len(none)),
           ("a dip cannot change its own cleaning", same == 0, same), ("upside-down light gives the mirror image", flip < 1e-12, flip),
           ("decisions", [decide(10, 1, .6, 50), decide(5, 1, .6, 50), decide(4.9, 1, .6, 50), decide(12, 1.04, .6, 50), decide(12, 1, .4, 50), decide(12, 1, .6, 39)] ==
            ["WORTH A FULL DESIGN", "ONLY AS PART OF ONE COMMITTED DESIGN", "STOP", "NOT TESTED", "NOT TESTED", "NOT TESTED"], 0)]
    for n, ok, v in chk:
        print("pass" if ok else "FAIL", "|", n, "|", round(float(v), 4))
    sys.exit(0 if all(c[1] for c in chk) else 1)


if __name__ == "__main__":
    {"selftest": selftest, "measure": lambda: measure(sys.argv[2]), "report": report}[sys.argv[1]]()
