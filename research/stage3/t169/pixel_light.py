r"""T169 pixel-light trial (Claude, 30 Nov 2026). Rules: T169-PREREG-2026-11-30.md with amendment 1. Design stars only.

--test     made-up pixels only; the four checks of the rules (exit 1 if one fails). Nothing else runs until they pass.
--plan     choose the star-sectors and estimate the download (writes data/t169/plan.json; no pixel is read)
--fetch    TESScut cutouts (35 x 35) into data/t169/cutouts, hard stop at 3 GB
--tune     choose the ridge strength on the 8 tuning star-sectors (writes data/t169/chosen.json once)
--measure  measure the 28 test star-sectors once with that strength, then apply the pass rule
Run: .venv\Scripts\python.exe -I -B -u research\stage3\t169\pixel_light.py --test"""
import os
for k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[k] = "2"
import collections, glob, io, json, math, sys, time, urllib.request, warnings, zipfile
import numpy as np
from scipy.linalg import cho_factor, cho_solve
warnings.filterwarnings("ignore")

ROOT = "D:/second-sun"
OUT = ROOT + "/data/t169"
CAP = 3e9
N = 35
LAMS = (0.001, 0.01, 0.1, 1.0, 10.0)
BOXES = (5, 8, 13)
DEPTH = 0.004
PRED, GUARD, MIN_TRAIN = 256, 1.0, 300
WANT = dict(tune={"30": 5, "10": 3}, test={"30": 20, "10": 8})


# ---------------------------------------------------------------- the light
def background(flux):
    """Take away each frame's median of the 100 faintest pixels (faintest in the median image)."""
    med = np.median(flux, 0).ravel()
    idx = np.argsort(med)[:100]
    return flux - np.median(flux.reshape(len(flux), -1)[:, idx], 1)[:, None, None]


def pixel_light(t, flux, cx, cy, lam, leak=False):
    """Causal pixel model light of the 3 x 3 pixels around (cx, cy). Also returns the plain 3 x 3 light with no model. None = not judged.
    leak=True trains on every frame, target day included (only the made-up checks use it)."""
    f = background(flux)
    med = np.median(f, 0)
    days = np.floor(t - t.min()).astype(int)
    yy, xx = np.mgrid[0:f.shape[1], 0:f.shape[2]]
    out, plain = np.zeros(len(t)), np.zeros(len(t))
    for py in range(cy - 1, cy + 2):
        for px in range(cx - 1, cx + 2):
            m0 = med[py, px]
            if not m0 > 0:
                return None
            ok = (med > 0) & ~((np.abs(yy - py) <= 5) & (np.abs(xx - px) <= 5))
            if ok.sum() < PRED:
                return None
            iy, ix = np.nonzero(ok)
            near = np.argsort(np.abs(med[iy, ix] - m0), kind="stable")[:PRED]
            X = f[:, iy[near], ix[near]] / med[iy[near], ix[near]] - 1
            y = f[:, py, px] / m0 - 1
            res = np.full(len(t), np.nan)
            for d in np.unique(days):
                te = days == d
                a, b = t[te].min(), t[te].max()
                tr = np.ones(len(t), bool) if leak else (t < a - GUARD) | (t > b + GUARD)
                if tr.sum() < MIN_TRAIN:
                    return None
                mx, my = X[tr].mean(0), y[tr].mean()
                Z = X[tr] - mx
                w = cho_solve(cho_factor(Z.T @ Z + lam * np.eye(PRED)), Z.T @ (y[tr] - my))
                res[te] = y[te] - my - (X[te] - mx) @ w
            out += m0 * (1 + res)
            plain += f[:, py, px]
    return out, plain        # sums in electrons per second: planted and unplanted light must share ONE baseline (amendment 2)


def kept_share(t, a0, a1, p0, p1, c, h):
    """Share of the planted depth our pixel step keeps. Each change is measured inside the dip MINUS just outside it (0.5 to 2 d from its
    edges), because a planted dip also moves each pixel's median and so shifts the whole light by a small constant (amendment 3)."""
    far = np.abs(t - c) - h / 48
    inside, near = far <= 0, (far > 0.5) & (far <= 2.0)
    if inside.sum() < 5 or near.sum() < 20:
        return None
    d = lambda x0, x1: float((x0 - x1)[inside].mean() - (x0 - x1)[near].mean())
    plain = d(p0, p1)
    return d(a0, a1) / plain if plain != 0 else None


def trap(t, c, d):
    return np.clip((d / 2 - np.abs(t - c)) / (0.1 * d), 0, 1)


# ---------------------------------------------------------------- Petrova's own detrend and boxes
def load_petrova(camp):
    sys.path.insert(0, ROOT + "/data/fable/f2")
    import x4_faint as X
    X.init(camp)
    return X


def noise_and_depth(S2, t, f0, planted, c, h):
    """Box noise of the unplanted light, and how deep the planted dip is in the box nearest c (both after the detrend)."""
    c0, _, m0 = S2.Prod(t, f0).scores(h)
    g = np.isfinite(m0)
    if g.sum() < 50:
        return None
    sig = 1.4826 * float(np.median(np.abs(m0[g] - np.median(m0[g]))))
    c1, _, m1 = S2.Prod(t, planted).scores(h)
    if len(m1) != len(m0):
        return None
    i = int(np.argmin(np.abs(c0 - c)))
    if abs(c0[i] - c) > 0.1 or not np.isfinite(m0[i]) or not np.isfinite(m1[i]):
        return None
    return sig, float(m0[i] - m1[i])


def moments(t, cad, h, n=5):
    """Five fixed moments: evenly spread over the kept light, 1.5 d from its ends, at least 80% of their frames present."""
    lo, hi = t.min() + 1.5, t.max() - 1.5
    if hi <= lo:
        return []
    w = h / 24
    c = np.arange(lo, hi, 0.1)
    c = c[[(np.abs(t - x) <= w / 2).sum() >= 0.8 * w / cad for x in c]]
    if len(c) < n:
        return list(c)
    return list(c[np.round(np.linspace(0, len(c) - 1, n)).astype(int)])


# ---------------------------------------------------------------- made-up checks
def made_up(seed, shared, depth, c, h, leak=False, lam=0.1):
    rng = np.random.default_rng(seed)
    t = np.arange(0, 25, 1 / 48) + 1500.0
    t = t[(t < 1511.5) | (t > 1513)]                                       # a gap in the middle of the sector, like the real ones
    n = len(t)
    yy, xx = np.mgrid[0:N, 0:N]
    base = 20 + 60 * rng.random((N, N))
    for _ in range(30):
        sy, sx, a = rng.uniform(0, N), rng.uniform(0, N), 10 ** rng.uniform(2, 3.6)
        base += a * np.exp(-((yy - sy) ** 2 + (xx - sx) ** 2) / (2 * 0.9 ** 2))
    psf = np.exp(-((yy - 17) ** 2 + (xx - 17) ** 2) / (2 * 0.9 ** 2))
    psf /= psf.sum()
    star = 6000.0
    flux = (base + star * psf)[None] * np.ones((n, 1, 1))
    if shared:                                                              # slow wiggles that every pixel shares, with its own strength
        for k in range(3):
            s = np.convolve(rng.standard_normal(n + 48), np.ones(24) / np.sqrt(24), "same")[:n]
            load = 1 + 0.6 * (np.cos(k) * (xx - 17) + np.sin(k) * (yy - 17)) / 17 + 0.2 * rng.standard_normal((N, N))
            flux *= 1 + 1.5e-3 * s[:, None, None] * load[None]
    flux -= depth * star * trap(t, c, h / 24)[:, None, None] * psf[None]
    flux += rng.standard_normal(flux.shape) * np.sqrt(np.maximum(flux, 1) / 900)      # photon noise
    return t, flux


def run_test(S2):
    ok = True
    h, c = 13, 1518.0
    seeds = (1, 2, 3, 4, 5, 6)

    def light(seed, shared, depth, leak=False):
        t, fl = made_up(seed, shared, depth, c, h)
        r = pixel_light(t, fl, 17, 17, 0.1, leak)
        return t, r

    def box_noise(t, f):
        m = S2.Prod(t, f).scores(5)[2]
        g = np.isfinite(m)
        return 1.4826 * float(np.median(np.abs(m[g] - np.median(m[g]))))

    removed, worse, kept, kept_leak, kept_up = [], [], [], [], []
    for s in seeds:
        t, (on0, pl0) = light(s, True, 0.0)
        _, (off0, offp) = light(s, False, 0.0)
        raw, mod, floor = (box_noise(t, v / np.median(v)) for v in (pl0, on0, offp))
        removed.append(1 - (mod ** 2 - floor ** 2) / (raw ** 2 - floor ** 2))
        worse.append(box_noise(t, off0 / np.median(off0)) / floor)
        # kept depth: planted minus unplanted (inside minus just outside the dip), compared with the same in the plain 3 x 3 light
        for leak, sign, store in ((False, 1, kept), (True, 1, kept_leak), (False, -1, kept_up)):
            _, (on1, pl1) = light(s, True, sign * DEPTH, leak)
            b0, p0 = light(s, True, 0.0, leak)[1]
            store.append(kept_share(t, b0, on1, p0, pl1, c, h))
    a, b, k, kl, ku = (float(np.median(x)) for x in (removed, worse, kept, kept_leak, kept_up))
    print(f"check 1: shared slow noise removed {100 * a:.0f}% (needs 70), 13 h dip kept {100 * k:.0f}% (needs 90)")
    print(f"check 2: box noise with no shared noise, model over plain {b:.3f} (needs at most 1.10)")
    print(f"check 3: dip kept by the leaky version {100 * kl:.0f}% (must be below the real one's {100 * k:.0f}%)")
    print(f"check 4: dip against upside-down dip {100 * k:.1f}% and {100 * ku:.1f}% (must agree within 2%)")
    near100 = abs(k - 1) <= 0.01 and abs(ku - 1) <= 0.01
    print(f"amendment 3: dip and upside-down dip both within 1% of 100%: {near100} (otherwise T169 stops)")
    ok = a >= 0.70 and k >= 0.90 and b <= 1.10 and kl < k and abs(k - ku) <= 0.02 and near100
    print("CHECKS PASSED" if ok else "CHECKS FAILED: no real pixel may be read")
    return ok


# ---------------------------------------------------------------- the real sample
def header(c, star):
    from astropy.io import fits
    for q in sorted(glob.glob(f"{ROOT}/data/{c}/{star}/*.fits")):
        h = fits.getheader(q, 0)
        r, d, m = h.get("RA_OBJ"), h.get("DEC_OBJ"), h.get("TESSMAG")
        if all(x is not None and np.isfinite(x) for x in (r, d, m)):
            return float(r), float(d), float(m)
    return None


def design_stars():
    import csv
    rows = list(csv.DictReader(l for l in open(ROOT + "/targets/r1_targets.csv", encoding="utf-8-sig") if not l.startswith("#")))
    good = {(r["list"], int(r["tic"])) for r in rows if r["list"] in ("g2", "g3") and r["design_seen"] == "1"}
    fenced = {int(r["tic"]) for r in rows if r["list"] == "g1" or (r["list"] in ("g2", "g3") and r["design_seen"] == "0")}
    return {x for x in good if x[1] not in fenced}


def plan():
    if os.path.exists(OUT + "/plan.json"):
        sys.exit("STOP: plan.json already exists; nothing is chosen again")
    H = ROOT + "/data/fable"
    pc = {(x["camp"], x["trial"]): x for x in json.load(open(f"{H}/f2/planet-census.json"))}
    cls = {(r["campaign"], r["trial"]): r for r in json.load(open(f"{H}/f1/f1_trial_classes.json"))}
    best, star_of = {}, {}
    for c in ("g2", "g3"):
        for l in open(f"{H}/f2/x4-{c}.jsonl", encoding="utf-8"):
            if l.strip():
                d = json.loads(l)
                for x in d["rows"]:
                    k = (c, x["trial"])
                    if x["snr"] is not None and (k not in best or x["snr"] > best[k]["snr"]):
                        best[k] = x
                        star_of[k] = int(d["star"])
    faint = [k for k, x in pc.items() if x["inP"] and cls[k]["cat"] != "above" and not x["found"] and k in best and best[k]["snr"] < 7]
    if len(faint) != 232:
        sys.exit(f"STOP: {len(faint)} too-faint planets, expected 232")
    ok = design_stars()
    why, per = collections.Counter(), {}
    for k in sorted(faint):
        x, cs = best[k], (k[0], star_of[k])
        if cs not in ok:
            why["not an open design star"] += 1
            continue
        if x["snr"] < 4 or int(x["sec"]) > 55:
            why["SNR under 4 or sector 56 on"] += 1
            continue
        if cs not in per or x["snr"] > per[cs]["snr"]:
            per[cs] = x
    cand = collections.defaultdict(list)
    for cs, x in sorted(per.items()):
        hd = header(*cs)
        if hd is None or not 8 <= hd[2] <= 13.5:
            why["no position or magnitude outside 8 to 13.5 (stars)"] += 1
            continue
        sec = int(x["sec"])
        cand["30" if sec <= 26 else "10"].append(dict(c=cs[0], star=cs[1], sec=sec, ra=hd[0], dec=hd[1], tmag=hd[2]))
    rng = np.random.default_rng(2026113008)
    out = dict(tune=[], test=[])
    for cad in ("30", "10"):
        order = [cand[cad][i] for i in rng.permutation(len(cand[cad]))]
        n1, n2 = WANT["tune"][cad], WANT["test"][cad]
        out["tune"] += [dict(x, cad=cad) for x in order[:n1]]
        out["test"] += [dict(x, cad=cad) for x in order[n1:n1 + n2]]
    tune = {(x["c"], x["star"]) for x in out["tune"]}
    assert not tune & {(x["c"], x["star"]) for x in out["test"]}, "a star is in both groups"
    est = sum(30e6 if x["cad"] == "30" else 91e6 for x in out["tune"] + out["test"])
    print("left out", dict(why), "| stars to choose from", {k: len(v) for k, v in cand.items()})
    print("chosen", {g: dict(collections.Counter(x["cad"] for x in v)) for g, v in out.items()}, f"| estimate {est / 1e9:.2f} GB (limit {CAP / 1e9:.0f})")
    for g in WANT:
        for cad, n in WANT[g].items():
            if sum(x["cad"] == cad for x in out[g]) < n:
                print(f"NOTE: fewer than {n} stars for {g} at {cad} minutes")
    if est > CAP:
        sys.exit("STOP: estimate over the limit")
    json.dump(out, open(OUT + "/plan.json", "w"))


def cut_path(x):
    return f"{OUT}/cutouts/{x['star']}_{x['sec']}.zip"


def fetch():
    pl = json.load(open(OUT + "/plan.json"))
    os.makedirs(OUT + "/cutouts", exist_ok=True)
    res, t0 = collections.Counter(), time.time()
    total = sum(os.path.getsize(q) for q in glob.glob(OUT + "/cutouts/*.zip"))
    for i, x in enumerate(pl["tune"] + pl["test"]):
        q = cut_path(x)
        if os.path.exists(q):
            res["already here"] += 1
            continue
        if total >= CAP:
            res["not fetched: limit reached"] += 1
            continue
        u = f"https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra={x['ra']}&dec={x['dec']}&y={N}&x={N}&units=px&sector={x['sec']}"
        err = None
        for a in range(4):
            try:
                b = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=600).read()
                total += len(b)
                if not [n for n in zipfile.ZipFile(io.BytesIO(b)).namelist() if n.endswith(".fits")]:
                    err = "no light in this sector"
                    break
                with open(q + ".part", "wb") as f:
                    f.write(b)
                os.replace(q + ".part", q)
                err = "fetched"
                break
            except Exception as e:
                err = "failed " + type(e).__name__
                time.sleep(20 * (a + 1))
        res[err] += 1
        if i % 6 == 0:
            print(f"{i + 1} of {len(pl['tune'] + pl['test'])}, {total / 1e9:.2f} GB, {(time.time() - t0) / 60:.0f} min, {dict(res)}", flush=True)
    print(f"DONE {dict(res)}; {total / 1e9:.3f} GB on disk and transferred in all; {(time.time() - t0) / 60:.0f} min")


# ---------------------------------------------------------------- measuring
_B = None


def prf_tools():
    """T167's NASA pixel-response code, without its command line."""
    global _B
    if _B is None:
        src = open(ROOT + "/research/stage3/t167/build_items.py", encoding="utf-8").read()
        head, tail = src.split('\nif "--prf" in sys.argv:', 1)
        _B = {}
        exec(compile(head, "build_items_head", "exec"), _B)
    return _B


def stamp(x, h):
    B = prf_tools()
    px, py, cam, ccd, col, row = B["info"](x, h)
    names = B["grid_names"](x["sec"], cam, ccd)
    img = 0
    from astropy.io import fits
    for k, w in B["corners"](names, row, col):
        u, q = names[k]
        B["get_prf"](q, u)
        if q not in B["_prf"]:
            with fits.open(q) as f:
                B["_prf"][q] = np.asarray(f[0].data, float)
        img = img + w * B["_prf"][q]
    return B["sample"](img, px, py, n=N), px, py


def geo(v):
    return float(np.exp(np.mean(np.log(v))))


X = None


def start(camp):
    global X
    for k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
        os.environ[k] = "1"
    X = load_petrova(camp)


def products(x):
    from astropy.io import fits
    for q in sorted(glob.glob(f"{ROOT}/data/{x['c']}/{x['star']}/*.fits")):
        name = os.path.basename(q).lower()
        if "fast" in name or fits.getheader(q, 0).get("SECTOR") != x["sec"]:
            continue
        yield ("QLP" if "qlp" in name else "TESS-SPOC" if "tess-spoc" in name else "SPOC"), q


def one(args):
    """Measure one star-sector for a list of ridge strengths. Returns a row with a reason if it is not judged."""
    x, lams = args
    S2 = X.G["S2"]
    row = dict(c=x["c"], star=x["star"], sec=x["sec"], cad=x["cad"])
    try:
        z = zipfile.ZipFile(cut_path(x))
        from astropy.io import fits
        with fits.open(io.BytesIO(z.read([n for n in z.namelist() if n.endswith(".fits")][0]))) as h:
            t = np.asarray(h[1].data["TIME"], float)
            f = np.asarray(h[1].data["FLUX"], float)
            q = np.asarray(h[1].data["QUALITY"], int)
            img, px, py = stamp(x, h)
    except Exception as e:
        return dict(row, reason="cutout: " + type(e).__name__)
    ok = np.isfinite(t) & (q == 0) & np.isfinite(f).all((1, 2)) & (f != 0).all((1, 2))
    t, f = t[ok], f[ok]
    if len(t) < 500:
        return dict(row, reason="too few full frames")
    cx, cy = int(round(px)), int(round(py))
    cad = float(np.median(np.diff(t)))
    star = 15000 * 10 ** (-0.4 * (x["tmag"] - 10))

    # the current light, on these frames, with Petrova's own loading, windows and mask
    best = None
    for prod, path in products(x):
        tf = X.prep(x["star"], path, [])
        if tf is None:
            continue
        tp, fp = np.asarray(tf[0], float), np.asarray(tf[1], float)
        need = max(1, 0.5 * cad / float(np.median(np.diff(tp))))
        lo, hi = np.searchsorted(tp, t - cad / 2), np.searchsorted(tp, t + cad / 2)
        cs = np.concatenate([[0.0], np.cumsum(fp)])
        n = hi - lo
        keep = np.nonzero(n >= need)[0]
        if len(keep) < 300:
            continue
        tj, fj = t[keep], (cs[hi[keep]] - cs[lo[keep]]) / n[keep]
        snr, moms = {}, {}
        for b in BOXES:
            got = []
            for c in moments(tj, cad, b):
                r = noise_and_depth(S2, tj, fj, fj - DEPTH * trap(tj, c, b / 24), c, b)
                if r:
                    got.append((c, r))
            if len(got) >= 3:
                moms[b] = [c for c, _ in got]
                snr[b] = float(np.median([r[1] for _, r in got]) / got[0][1][0])
        good = {b: v for b, v in snr.items() if v > 0}
        if len(good) >= 2 and (best is None or geo(list(good.values())) > best["geo"]):
            best = dict(prod=prod, keep=keep, snr=good, moms=moms, geo=geo(list(good.values())))
    if best is None:
        return dict(row, reason="no current light with two measured boxes")

    # our light on the same frames, moments, mask and detrend; planted in the pixels before any step
    k = best["keep"]
    out = dict(row, prod=best["prod"], tmag=x["tmag"], frames=len(k), by_lam={})
    for lam in lams:
        r0 = pixel_light(t, f, cx, cy, lam)
        if r0 is None:
            out["by_lam"][str(lam)] = dict(reason="pixel light not judged")
            continue
        base, plain = r0
        level = float(np.median(base[k]))
        res, kept = {}, {}
        for b in best["snr"]:
            got, share = [], []
            for c in best["moms"][b]:
                r1 = pixel_light(t, f - (DEPTH * star * trap(t, c, b / 24))[:, None, None] * img[None], cx, cy, lam)
                if r1 is None:
                    continue
                r = noise_and_depth(S2, t[k], base[k] / level, r1[0][k] / level, c, b)
                if r:
                    got.append(r)
                k_ = kept_share(t, base, r1[0], plain, r1[1], c, b)
                if k_ is not None:
                    share.append(k_)
            if len(got) >= 3:
                res[b] = float(np.median([r[1] for r in got]) / got[0][0])
            if share:
                kept[b] = float(np.median(share))
        both = [b for b in res if res[b] > 0]
        if len(both) < 2:
            out["by_lam"][str(lam)] = dict(reason="fewer than two boxes measured in our light")
            continue
        out["by_lam"][str(lam)] = dict(ratio=geo([res[b] / best["snr"][b] for b in both]), snr_new=res, snr_old=best["snr"], kept=kept)
    return out


def run(items, lams, workers=2):
    import multiprocessing as mp
    rows = []
    for camp in ("g2", "g3"):
        mine = [(x, lams) for x in items if x["c"] == camp]
        if mine:
            with mp.Pool(workers, initializer=start, initargs=(camp,)) as pool:
                for r in pool.imap_unordered(one, mine):
                    rows.append(r)
                    print(len(rows), "of", len(items), "done;", r.get("reason", "measured"), flush=True)
    return rows


def tune():
    if os.path.exists(OUT + "/chosen.json"):
        sys.exit("STOP: the ridge strength is already chosen")
    items = json.load(open(OUT + "/plan.json"))["tune"]
    rows = run(items, LAMS)
    json.dump(rows, open(OUT + "/tune-rows.json", "w"))
    med = {}
    for lam in LAMS:
        v = [r["by_lam"][str(lam)]["ratio"] for r in rows if "by_lam" in r and "ratio" in r["by_lam"][str(lam)]]
        med[lam] = (float(np.median(v)) if v else -1.0, len(v))
    print("tuning star-sectors (never in the result): median SNR ratio and number judged", {k: (round(v[0], 3), v[1]) for k, v in med.items()})
    if max(v[1] for v in med.values()) < 4:
        sys.exit("STOP: fewer than 4 tuning star-sectors judged; nothing is chosen")
    lam = max(LAMS, key=lambda a: (round(med[a][0], 3), a))
    json.dump(dict(lam=lam, medians={str(k): v for k, v in med.items()}, chosen_at=time.strftime("%Y-%m-%d %I:%M %p")), open(OUT + "/chosen.json", "w"))
    print("chosen ridge strength", lam)


def measure():
    if not os.path.exists(OUT + "/chosen.json"):
        sys.exit("STOP: choose the ridge strength first (--tune)")
    if os.path.exists(OUT + "/test-rows.json"):
        sys.exit("STOP: the test star-sectors were already measured; they are measured once")
    lam = json.load(open(OUT + "/chosen.json"))["lam"]
    items = json.load(open(OUT + "/plan.json"))["test"]
    rows = run(items, (lam,))
    json.dump(dict(lam=lam, rows=rows), open(OUT + "/test-rows.json", "w"))
    summary()


def summary():
    d = json.load(open(OUT + "/test-rows.json"))
    rows, lam = d["rows"], str(d["lam"])
    why = collections.Counter(r["reason"] if "reason" in r else r["by_lam"][lam].get("reason", "judged") for r in rows)
    J = [dict(r, **r["by_lam"][lam]) for r in rows if "by_lam" in r and "ratio" in r["by_lam"][lam]]
    v = np.array([r["ratio"] for r in J])
    cad = collections.Counter(r["cad"] for r in J)
    print(f"ridge strength {lam}; star-sectors {len(rows)}, outcome {dict(why)}, judged by cadence {dict(cad)}")
    if not len(v):
        print("UNCLEAR: nothing judged. Treated as a fail")
        return
    rng = np.random.default_rng(2026113009)
    b = np.median(v[rng.integers(0, len(v), (4000, len(v)))], 1)
    lo, hi = np.quantile(b, [0.025, 0.975])
    better = float(np.mean(v > 1))
    kept = {h: float(np.median([r["kept"][str(h)] if str(h) in r["kept"] else r["kept"][h] for r in J if str(h) in r["kept"] or h in r["kept"]]))
            if any(str(h) in r["kept"] or h in r["kept"] for r in J) else float("nan") for h in BOXES}
    r1 = len(v) >= 20 and all(cad[c] >= 5 for c in ("30", "10"))
    r2 = np.median(v) >= 1.20 and lo > 1.05
    r3 = better >= 0.70
    r4 = all(k >= 0.90 for k in kept.values())
    print(f"median SNR ratio (ours over the best current light) {np.median(v):.3f} (95% {lo:.3f} to {hi:.3f}); better on {100 * better:.0f}%")
    print("dip depth kept by our pixel step, by box hours", {h: round(k, 3) for h, k in kept.items()})
    print(f"rules: 1 enough judged {r1} | 2 ratio {r2} | 3 better on 70% {r3} | 4 depth kept {r4}")
    print("VERDICT:", "UNCLEAR, treated as a fail" if not r1 else "PASS (a full preregistered bench may be written; nothing else changes)" if r2 and r3 and r4 else "FAIL: this route is closed for 30 and 10 minute light")
    for key in ("cad", "prod"):
        for g in sorted({r[key] for r in J}):
            w = [r["ratio"] for r in J if r[key] == g]
            print(f"  exploratory, {key} {g}: n {len(w)}, median ratio {np.median(w):.3f}")


if __name__ == "__main__":
    if "--test" in sys.argv:
        X = load_petrova("g2")
        t0 = time.time()
        good = run_test(X.G["S2"])
        print(f"{time.time() - t0:.0f} s")
        sys.exit(0 if good else 1)
    for name, job in (("--plan", plan), ("--fetch", fetch), ("--tune", tune), ("--measure", measure), ("--summary", summary)):
        if name in sys.argv:
            job()
            sys.exit(0)
    sys.exit(__doc__)
