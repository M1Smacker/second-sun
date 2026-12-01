r"""RS-056 (Claude, 1 Dec 2026): how much could BETTER LIGHT ever add to P? Rules and decision committed before any light was opened for it.
WHY: Ahmed wants our own version of Eleanor to fix faint stars. X4 (16 Nov) found that slow wiggles, more than photon noise, hide most too-faint
planets. Better light can remove wiggles made by the camera or by the cleaning. It cannot remove wiggles made by the star.
SAMPLE: the scored crossings of every choosing planet that is 'too faint' today (232 planets, 23.4 points, same buckets as RS-039 and T175).
Design stars only. T175 example stars are left out without being named; their crossings get the group's middle factor.
MEASURE, per star-sector, with the frozen loader, safe windows, eclipse mask, smoothing and boxes:
 N  = today's box noise (scatter of all box means), for the crossing's own box length.
 L1 = THE PHYSICAL LIMIT: pure random noise at the same times, through the same code (middle of 3 draws). Size per cadence: perfect weighting
      of pixels under starlight + sky + read noise. Star rate 10^(0.4*(20.44-T)) e-/s. Sky per pixel = the middle of SAP_BKG / aperture pixels,
      or the sample's middle if the star-sector has none. Read noise 10 e- per 1.98 s frame. 80% of frames kept. The star's image is a
      sharp, centred Gaussian (sigma 0.475 pixel, half the light in one pixel). No crowding, no jitter, no star wiggles: deliberately too good.
 L2 = THE PROCESSING LIMIT, where QLP and SPOC-type light share times: the noise BOTH products have, from their box means at the
      same times: shared variance = (scatter(a+b)^2 - scatter(a-b)^2) / 4, and never less than L1 squared. QLP and SPOC use the same images
      but clean them differently, so what they do not share can be removed. It also keeps camera noise that both share (which
      a better method might remove) and star wiggles (which it cannot).
 A crossing's factor = N / L1 (or N / L2), at least 1. A star-sector with no pair gets the middle L2 factor of its product.
REPORT: points of the whole mix whose best (old SNR x factor) reaches 7; also halfway (square root of the factor), and T 12 to 14 alone.
 These are detections BEFORE the checks. 'After checks' = times 0.74, today's pass rate in the whole mix (it was lower on faint stars).
DECISION, on 'after checks' points of the whole mix, every sector:
 L1 under 10               -> NO ROOM: even perfect light cannot reach the +10 mark alone. Step B stops as a main route.
 L1 10 or more, L2 under 10 -> NARROW: cleaning differences are not enough alone. Before any extraction is built, test whether the shared
                              wiggles come from the camera or from the star. Build only if enough of them come from the camera.
 L2 10 or more             -> ROOM: build step B, with its slow-wiggle cleaning as the main job.
NOT TESTED if SPOC-type PDCSAP light differs from the predicted star rate by more than 15% in the middle, or if fewer than 40 star-sectors
have a pair. It is a ceiling, never a P gain. It cannot see crossings that were never scored, or any extra alarms.
Run: .venv\Scripts\python.exe -I -B research\stage3\rs056\light_ceiling.py selftest | measure g2 | measure g3 | report"""
import collections, csv, glob, json, math, os, pathlib, sys
import numpy as np

ROOT = "D:/second-sun"
OUT = pathlib.Path(f"{ROOT}/data/light-ceiling-2026-12-01")
H = f"{ROOT}/data/fable"
for d in ("t176", "rs054"):
    sys.path.insert(0, f"{ROOT}/research/stage3/{d}")
PASS = 0.74


def rate(T):
    return 10 ** (0.4 * (20.44 - T))


def prf(sig=0.475, half=5):
    e = np.array([0.5 * (1 + math.erf((k - 0.5) / (sig * math.sqrt(2)))) for k in range(-half, half + 2)])
    p = np.diff(e)
    return np.outer(p, p)


def sigma_cad(T, sky, cad_min, sig=0.475):
    """relative noise of one cadence for perfectly weighted pixels"""
    F, P = rate(T), prf(sig)
    info = ((F * P) ** 2 / (F * P + sky + 100 / 1.98)).sum()              # per second of kept light
    return 1 / math.sqrt(info * cad_min * 60 * 0.8 * 0.99)


def shared(a, b):
    from step_a import mad
    k = np.isfinite(a) & np.isfinite(b)
    if k.sum() < 20:
        return np.nan
    v = (mad(a[k] + b[k]) ** 2 - mad(a[k] - b[k]) ** 2) / 4
    return math.sqrt(max(v, 0))


def decide(p1, p2):
    return "NO ROOM" if p1 < 10 else "NARROW" if p2 < 10 else "ROOM"


def buckets():
    pc = {(p["camp"], int(p["trial"])): p for p in json.load(open(f"{H}/f2/planet-census.json"))}
    cls = {(r["campaign"], int(r["trial"])): r for r in json.load(open(f"{H}/f1/f1_trial_classes.json"))}
    rows = collections.defaultdict(list)
    for camp in ("g2", "g3"):
        for l in open(f"{H}/f2/x4-{camp}.jsonl", encoding="utf-8"):
            if l.strip():
                for x in json.loads(l)["rows"]:
                    if x["snr"] is not None:
                        rows[camp, int(x["trial"])].append(x)
    mag = {}
    with open(f"{ROOT}/targets/r1_targets.csv", encoding="utf-8-sig") as f:
        for r in csv.DictReader(l for l in f if not l.startswith("#")):
            if r["list"] in ("g2", "g3") and r["design_seen"] == "1":
                mag[r["list"], int(r["tic"])] = float(r["tmag"])
    keys = [k for k, p in pc.items() if p["inP"] and cls[k]["cat"] != "above"]
    star = {k: int(cls[k]["star"]) for k in keys}
    m = {k: mag[k[0], star[k]] for k in keys}                              # a star outside the design list stops the script
    faint = [k for k in keys if not pc[k]["found"] and rows.get(k) and max(x["snr"] for x in rows[k]) < 7]
    return pc, keys, star, m, faint, rows


def noise(S2, t, f, boxes):
    from step_a import mad
    pr = S2.Prod(t, f)
    return {h: mad(np.asarray(pr.scores(h)[2], float)) for h in boxes}, {h: np.asarray(pr.scores(h)[2], float) for h in boxes}


def floor(S2, t, T, sky, boxes, seed):
    cad = float(np.median(np.diff(t))) * 1440
    s = sigma_cad(T, sky, cad)
    r = np.random.default_rng(seed)
    d = [noise(S2, t, 1 + r.normal(0, s, len(t)), boxes)[0] for _ in range(3)]
    return {h: float(np.median([x[h] for x in d])) for h in boxes}


def init(camp):
    from step_a import frozen
    global G
    G = frozen(camp)
    G["camp"] = camp


def job(args):
    tic, sec, T, boxes, stage, sky_default = args
    from astropy.io import fits
    from qlp_depth import at_times
    from step_a import mad
    S2, A, PM = G["S2"], G["A"], G["PM"]
    out = dict(tic=tic, sec=sec, why=None)
    try:
        by = {}
        for p in sorted(glob.glob(f"{ROOT}/data/{G['camp']}/{tic}/*.fits")):
            if fits.getheader(p, 0).get("SECTOR") == sec:
                n = p.lower()
                by["QLP" if "qlp" in n else "TESS-SPOC" if "tess-spoc" in n else "SPOC"] = p
        ref = by.get("SPOC") or by.get("TESS-SPOC")
        sky = None
        if ref:
            with fits.open(ref, memmap=False) as h:
                d, npix = h[1].data, int((h[2].data & 2 > 0).sum())
                q = np.asarray(d["QUALITY"]) == 0
                sky = float(np.nanmedian(np.asarray(d["SAP_BKG"], float)[q])) / npix
                out["ratio"] = float(np.nanmedian(np.asarray(d["PDCSAP_FLUX"], float)[q])) / rate(T)
                out["sky"] = sky
        if stage == "sky":
            return out
        sky = max(sky, 0) if sky is not None and np.isfinite(sky) else sky_default
        seed = [2026120156, tic, sec]
        L = {}
        for name, p in by.items():
            t, f, _, info = S2.load(p, info=True)
            if info["needs_windows"]:
                _, cam, ccd = A.head(pathlib.Path(p))
                nbw, nn = A.neighbour_windows(sec, cam, ccd, tic)
                own = next(iter(glob.glob(f"{ROOT}/data/{G['camp']}/{tic}/tess*-s{sec:04d}-{tic:016d}-*_lc.fits")), None)
                k = S2.in_windows(t, S2.good_windows(own)) if own else (S2.in_windows(t, nbw) if nn >= 2 else np.zeros(len(t), bool))
                t, f = t[k], f[k]
            if len(t) < 200:
                continue
            o = np.argsort(t)
            t, f = t[o], f[o]
            L[name] = (t, f, info["cadence_min"])
            tm, fm = PM.mask_runs(t, f, A.PER.get(tic, []), tic)[:2]
            if len(tm) < 200:
                continue
            out.setdefault("L1", {})[name] = dict(n={str(h): v for h, v in noise(S2, tm, fm, boxes)[0].items()},
                                                  lim={str(h): v for h, v in floor(S2, tm, T, sky, boxes, seed).items()})
        r = "SPOC" if "SPOC" in L else "TESS-SPOC" if "TESS-SPOC" in L else None
        if "QLP" in L and r:
            t, f, cq = L["QLP"]
            s = at_times(t, L[r][0], L[r][1], cq, L[r][2])
            k = np.isfinite(s)
            if k.sum() >= 200:
                t, f, s = t[k], f[k] / np.median(f[k]), s[k] / np.median(s[k])
                keep = np.isin(t, PM.mask_runs(t, s, A.PER.get(tic, []), tic)[0])
                if keep.sum() >= 200:
                    t, f, s = t[keep], f[keep], s[keep]
                    nq, mq = noise(S2, t, f, boxes)
                    nr, mr = noise(S2, t, s, boxes)
                    lim = floor(S2, t, T, sky, boxes, seed)
                    out["L2"] = {str(h): dict(QLP=nq[h], ref=nr[h], sh=shared(mq[h], mr[h]) if len(mq[h]) == len(mr[h]) else None, lim=lim[h]) for h in boxes}
                    out["refname"] = r
    except Exception as e:
        out["why"] = f"error {type(e).__name__}: {str(e)[:60]}"
    return out


def measure(camp):
    res = OUT / f"rows-{camp}.json"
    if res.exists():
        sys.exit("already measured")
    hidden = {int(json.load(open(p))["star"]) for p in glob.glob(f"{ROOT}/data/t175/truth-*.json")}      # never printed
    pc, keys, star, m, faint, rows = buckets()
    todo, T = collections.defaultdict(set), {}
    for k in faint:
        if k[0] == camp and star[k] not in hidden:
            for x in rows[k]:
                todo[star[k], int(x["sec"])].add(x["box"])
                T[star[k]] = m[k]
    import multiprocessing as mp
    with mp.Pool(3, initializer=init, initargs=(camp,)) as pool:
        a = pool.map(job, [(t, s, T[t], None, "sky", None) for t, s in sorted(todo)])
        sky = float(np.median([x["sky"] for x in a if np.isfinite(x.get("sky", np.nan))]))
        got = []
        for i, x in enumerate(pool.imap_unordered(job, [(t, s, T[t], sorted(b | {10}), "all", sky) for (t, s), b in sorted(todo.items())])):
            got.append(x)
            if i % 25 == 0:
                print(camp, i + 1, "of", len(todo), flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    res.write_text(json.dumps(dict(sky=sky, rows=got)), encoding="utf-8")
    print(camp, "measured; no result is printed here", flush=True)


def report():
    pc, keys, star, m, faint, rows = buckets()

    def pts(ks, base):
        n = np.bincount([pc[k]["bin"] for k in base], minlength=5)
        v = np.bincount([pc[k]["bin"] for k in ks], minlength=5) if ks else np.zeros(5)
        return 100 * float(np.mean(v / n))

    assert len(keys) == 968 and round(pts(faint, keys), 1) == 23.4
    D, sky = {}, {}
    for c in ("g2", "g3"):
        j = json.loads((OUT / f"rows-{c}.json").read_text(encoding="utf-8"))
        sky[c] = round(j["sky"], 1)
        for x in j["rows"]:
            D[c, x["tic"], x["sec"]] = x
    tm = {(k[0], star[k]): m[k] for k in faint}
    ratio = np.array([x["ratio"] for x in D.values() if np.isfinite(x.get("ratio", np.nan))])
    pairs = [x for x in D.values() if "L2" in x]
    print("star-sectors:", len(D), "| errors:", dict(collections.Counter(x["why"] for x in D.values() if x["why"])) or "none", "| middle sky per pixel (e-/s):", sky)
    print(f"measured star light / predicted: middle {np.median(ratio):.3f} ({len(ratio)} star-sectors); star-sectors with a pair: {len(pairs)}")
    ok = abs(np.median(ratio) - 1) <= 0.15 and len(pairs) >= 40

    f1, f2 = {}, {}
    for key, x in D.items():
        for pr, v in x.get("L1", {}).items():
            for h in v["n"]:
                if np.isfinite(v["n"][h]) and v["lim"][h] > 0:
                    f1[key + (pr, h)] = max(v["n"][h] / v["lim"][h], 1)
        for h, v in x.get("L2", {}).items():
            if v["sh"] is not None and np.isfinite(v["sh"]) and np.isfinite(v["lim"]) and v["lim"] > 0:
                low = max(v["sh"], v["lim"])
                for pr, n in (("QLP", v["QLP"]), (x["refname"], v["ref"])):
                    if np.isfinite(n):
                        f2[key + (pr, h)] = max(n / low, 1)

    def band(T):
        return "T 12 to 14" if T >= 12 else "T under 12"
    for b in ("T under 12", "T 12 to 14"):
        for name, F in (("L1 physical limit", f1), ("L2 processing limit", f2)):
            for pr in ("QLP", "TESS-SPOC", "SPOC"):
                v = [x for k, x in F.items() if k[3] == pr and k[4] == "10" and band(tm[k[0], k[1]]) == b]
                if len(v) >= 10:
                    print(f"  {b}, {pr}, 10 h: today's noise is {np.median(v):.2f} times {name} (half between {np.quantile(v, .25):.2f} and {np.quantile(v, .75):.2f}; {len(v)} star-sectors)")
        w = [(v["sh"] / min(v["QLP"], v["ref"]), v["lim"] / min(v["QLP"], v["ref"])) for k, x in D.items() if "L2" in x and band(tm[k[0], k[1]]) == b
             for h, v in x["L2"].items() if h == "10" and v["sh"] is not None and np.isfinite(v["sh"]) and min(v["QLP"], v["ref"]) > 0]
        if len(w) >= 10:
            w = np.array(w)
            print(f"  {b}, 10 h, best of the pair = 1: shared part {np.median(w[:, 0]):.2f}, physical limit {np.median(w[:, 1]):.2f} ({len(w)} star-sectors)")

    def fall(F):
        g = collections.defaultdict(list)
        for k, v in F.items():
            g[k[3], band(tm[k[0], k[1]])].append(v)
            g[k[3]].append(v)
        return {k: float(np.median(v)) for k, v in g.items()}
    dim = [k for k in keys if m[k] >= 12]
    pt, used = {}, {}
    for name, F in (("L1", f1), ("L2", f2)):
        mid, direct, total = fall(F), 0, 0
        fac = {}
        for k in faint:
            for i, x in enumerate(rows[k]):
                q = k[0], star[k], int(x["sec"]), x["prod"], str(x["box"])
                total += 1
                direct += q in F
                fac[k, i] = F[q] if q in F else mid.get((x["prod"], band(m[k])), mid.get(x["prod"], 1.0))
        for lab, pw in (("full", 1), ("halfway", .5)):
            hit = [k for k in faint if max(x["snr"] * fac[k, i] ** pw for i, x in enumerate(rows[k])) >= 7]
            pt[name, lab] = pts(hit, keys)
            print(f"{name} {lab}: {pt[name, lab]:.1f} points reach 7 ({PASS * pt[name, lab]:.1f} after checks); T 12 to 14 stars: {pts([k for k in hit if m[k] >= 12], keys):.1f} of the whole mix, {pts([k for k in hit if m[k] >= 12], dim):.1f} inside their group")
        print(f"  {name}: {direct} of {total} crossing rows used their own factor; the rest used a group middle")
    print("DECISION:", decide(PASS * pt["L1", "full"], PASS * pt["L2", "full"]) if ok else "NOT TESTED")


def selftest():
    from step_a import frozen, mad
    S2 = frozen("g2")["S2"]
    P = prf()
    r = np.random.default_rng(5)
    F, sky, n = rate(13), 100.0, 1800 * 0.8 * 0.99
    var = F * P + sky + 100 / 1.98
    w = P / var
    e = [((F * P * n + r.normal(0, np.sqrt(var * n))) * w).sum() / (P * w).sum() / (F * n) for _ in range(4000)]
    a = np.std(e) / sigma_cad(13, 100, 30)
    t = np.concatenate([np.arange(0, 12.5, 1 / 48), np.arange(13.6, 26, 1 / 48)])
    c = r.normal(0, 1, (300, 400)), r.normal(0, 1, (300, 400)), r.normal(0, .5, (300, 400))
    s = np.median([shared(x + y, x + z) for x, y, z in zip(*c)])
    s0 = np.median([shared(x, y) for x, y in zip(c[0], c[1])])
    sg = sigma_cad(13, 100, 30)
    q = np.median([noise(S2, t, 1 + r.normal(0, sg, len(t)), [10])[0][10] / floor(S2, t, 13, 100, [10], [k])[10] for k in range(40)])
    common = [r.normal(0, sg, len(t)) for _ in range(40)]
    sh = []
    for k in range(40):                                                    # a wiggle in both and one in QLP only, through the whole chain
        w1 = 8e-4 * np.sin(2 * np.pi * t / 1.1 + k)
        w2 = 8e-4 * np.sin(2 * np.pi * t / 0.9 + 2 * k)
        ma = noise(S2, t, 1 + common[k] + w1 + w2, [10])[1][10]
        mb = noise(S2, t, 1 + common[k] + w1, [10])[1][10]
        sh.append(shared(ma, mb) / mad(mb))
    chk = [("perfect weighting matches brute force", 0.95 < a < 1.05, a), ("centre pixel holds half the light", 0.48 < P.max() < 0.52, P.max()),
           ("all light is counted", abs(P.sum() - 1) < 1e-4, P.sum()), ("shared part of 1 is found", 0.93 < s < 1.07, s),
           ("no shared part gives a small value", s0 < 0.2, s0), ("pure noise sits at the limit", 0.93 < q < 1.07, q),
           ("a wiggle in one product is not counted as shared", 0.9 < np.median(sh) < 1.1, np.median(sh)),
           ("brighter is quieter", sigma_cad(11, 100, 30) < sigma_cad(13, 100, 30), 0), ("more sky is noisier", sigma_cad(13, 400, 30) > sigma_cad(13, 100, 30), 0),
           ("decisions", [decide(9.9, 9), decide(10, 9.9), decide(12, 10)] == ["NO ROOM", "NARROW", "ROOM"], 0)]
    for name, good, v in chk:
        print("pass" if good else "FAIL", "|", name, "|", round(float(v), 3))
    print("limit for one hour at T 11, 12, 13, 14 with sky 100 (ppm):", [round(1e6 * sigma_cad(T, 100, 60)) for T in (11, 12, 13, 14)])
    sys.exit(0 if all(c[1] for c in chk) else 1)


if __name__ == "__main__":
    {"selftest": selftest, "measure": lambda: measure(sys.argv[2]), "report": report}[sys.argv[1]]()
