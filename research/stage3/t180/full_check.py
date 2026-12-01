r"""T180 step 2 (rules: RULES-STEP2-2026-12-01.md). Only the four leads below can be opened.
  selftest       made-up light and pixels only
  fetch          SPOC pixel files (MAST) and Gaia DR3 neighbours (Heidelberg copy), into data/t180/
  real <lead>    ONCE per lead: every check except 11 and 12, then the word. Saves data/t180/<lead>.json and <lead>.npz (numbers for the pictures)"""
import csv, datetime, glob, json, os, pathlib, sys, urllib.error, urllib.request
import numpy as np

ROOT = "D:/second-sun"
D = pathlib.Path(f"{ROOT}/data/t180")
# star, sector, time, length (h), depth (ppm), old strength, the light that found it, catalogue periods, catalogue eclipse length (d; 0 = not listed)
LEADS = dict(L2=(300446210, 93, 3832.702, 3.0, 2501, 12.5, "SPOC", [7.865851], .146), L4=(267542728, 74, 3337.770, 15.0, 958, 9.0, "TESS-SPOC", [39.726466], 1.456),
             L5=(151267228, 61, 2966.266, 3.0, 8872, 8.4, "SPOC", [9.160182], 0), L6=(441794509, 49, 2661.547, 3.0, 3268, 7.8, "SPOC", [14.817499, 14.939849], .254))
PIX = 21.0


# ---------- measuring ----------
def box(t, f, c, d, step, want=.7):
    """depth of a box dip (d in days) below a straight line through both sides; f can be (n,) or (n, k). None if it can't be measured. t must be sorted"""
    a, b = np.searchsorted(t, [c - d / 2 - max(.5, 1.5 * d), c + d / 2 + max(.5, 1.5 * d)])
    x, y = t[a:b] - c, f[a:b]
    inn, left, right = np.abs(x) <= d / 2, x < -d / 2 - .05, x > d / 2 + .05
    if inn.sum() < max(3, want * d / step) or left.sum() < 8 or right.sum() < 8:
        return None
    o = left | right
    M = np.c_[np.ones(o.sum()), x[o]]
    k = np.linalg.lstsq(M, y[o], rcond=None)[0]
    line = k[0] + (k[1][None, :] * x[inn][:, None] if y.ndim > 1 else k[1] * x[inn])
    return (line - y[inn]).mean(axis=0)


def fakes(t, d, lead, step, skip=()):
    out = []
    for c in np.arange(t[0] + d / 2 + .1, t[-1] - d / 2 - .1, d / 2):
        if lead is not None and abs(c - lead) <= 1.5 * d + .5:
            continue
        if any(abs(c - e) <= (w + d) / 2 + .1 for e, w in skip):
            continue
        out.append(c)
    return out


def mad(x):
    x = np.asarray(x, float)
    return 1.4826 * float(np.median(np.abs(x - np.median(x))))


def strength(t, f, c, d, lead=None, skip=()):
    """dict(depth, noise, snr, n fakes, biggest fake strength), or None"""
    if len(t) < 100:
        return None
    step = float(np.median(np.diff(t)))
    dep = box(t, f, c, d, step)
    fk = [v for v in (box(t, f, x, d, step) for x in fakes(t, d, c if lead is None else lead, step, skip)) if v is not None]
    if dep is None or len(fk) < 20 or mad(fk) == 0:
        return None
    s = mad(fk)
    return dict(depth=float(dep), noise=s, snr=float(dep) / s, n=len(fk), top=float(np.max(np.abs(fk)) / s))


# ---------- reading ----------
def products(star, sec=None):
    out = []
    for p in sorted(glob.glob(f"{ROOT}/data/g2/{star}/*.fits")):
        n = os.path.basename(p).lower()
        s = int(n.split("s0")[1][:3]) if "qlp" not in n and "tess-spoc" not in n else int(n.split("_s0")[1][:3]) if "qlp" in n else int(n.split("-s0")[1][:3])
        if "fast" in n or (sec is not None and s != sec):
            continue
        out.append((s, "QLP" if "qlp" in n else "TESS-SPOC" if "tess-spoc" in n else "SPOC", p))
    return out


def columns(p):
    from astropy.io import fits
    with fits.open(p) as h:
        a = h[1].data
        return {c: np.asarray(a[c]).astype(float) for c in a.columns.names if a[c].ndim == 1}, dict(h[0].header), dict(h[1].header)


def clean_name(c):
    return next(x for x in ("PDCSAP_FLUX", "KSPSAP_FLUX", "DET_FLUX") if x in c)


def series(c, col, norm=True):
    k = np.isfinite(c["TIME"]) & np.isfinite(c[col]) & (c["QUALITY"] == 0)
    t, f = c["TIME"][k], c[col][k]
    o = np.argsort(t, kind="stable")
    t, f = t[o], f[o]
    return t, (f / np.median(f) if norm and len(f) else f)


def bin30(t, f):
    i = np.floor(t * 48).astype(int)
    u, inv = np.unique(i, return_inverse=True)
    n = np.bincount(inv)
    return np.bincount(inv, t) / n, np.bincount(inv, f) / n


def flatten(t, f, w):
    out = np.empty(len(t))
    for i, x in enumerate(t):
        a, b = np.searchsorted(t, [x - w / 2, x + w / 2])
        out[i] = np.median(f[a:b])
    return f / out


# ---------- the pair's period ----------
def visits(sectors, c0, P, d, depth, lead):
    """strength in every measurable orbit at c0 + nP (not the lead itself)"""
    out = []
    for s, t, f in sectors:
        for n in range(int(np.ceil((t[0] - c0) / P)), int(np.floor((t[-1] - c0) / P)) + 1):
            c = c0 + n * P
            if lead is not None and abs(c - lead[0]) < lead[1] / 2 + d / 2 + .25:
                continue
            r = strength(t, f, c, d)
            if r:
                out.append(dict(r, time=c, sector=int(s)))
    return out


def ok(v):
    if len(v) < 3:
        return False
    usual = np.median([x["depth"] for x in v])
    return usual > 0 and np.mean([x["snr"] >= 3 and x["depth"] >= .5 * usual for x in v]) >= .7


def find_period(sectors, periods, ecl, lead):
    """sectors: [(sector, t, f)], cleaned and divided by their middle value. Returns dict(P, t0, dur, ok, visits, second)"""
    from astropy.timeseries import BoxLeastSquares
    W = max(2., 3 * ecl)
    T, F = [], []
    for s, t, f in sectors:
        k = np.abs(t - lead[0]) > lead[1] / 2 + .25
        if k.sum() < 100:
            continue
        x, y = bin30(t[k], f[k])
        T.append(x)
        F.append(flatten(x, y, W))
    T, F = np.concatenate(T), np.concatenate(F)
    o = np.argsort(T)
    T, F = T[o], F[o]
    durs = sorted({.1, .2, .4} | ({round(ecl, 3)} if ecl else set()))
    span, best = T[-1] - T[0], None
    for P0 in sorted({p * m for p in periods for m in (.5, 1, 2)}):
        grid = np.arange(.97 * P0, 1.03 * P0, P0 * min(durs) / (3 * span))
        r = BoxLeastSquares(T, F).power(grid, [x for x in durs if x < .2 * P0], objective="snr")
        i = int(np.nanargmax(r.power))
        if best is None or r.power[i] > best[0]:
            best = (float(r.power[i]), float(r.period[i]), float(r.transit_time[i]), float(r.duration[i]))
    _, P, t0, dur = best
    v = visits(sectors, t0, P, dur, None, lead)
    out = dict(P=P, t0=t0, dur=dur, ok=bool(ok(v)), visits=v, second=None)
    ph = ((T - t0) / P + .5) % 1 - .5
    keep, cand = np.abs(ph) * P > 1.5 * dur, None
    for w in durs:
        for q in np.arange(0, 1, w / 4 / P):
            z = np.abs((ph - q + .5) % 1 - .5) * P <= w / 2
            if abs((q + .5) % 1 - .5) * P > 1.5 * (w + dur) / 2 + .1 and (z & keep).sum() >= 10:
                y = F[z & keep]
                sc = (1 - y.mean()) * np.sqrt(len(y))
                if cand is None or sc > cand[0]:
                    cand = (sc, q, w)
    if cand:
        v2 = visits(sectors, t0 + cand[1] * P, P, cand[2], None, lead)
        if ok(v2):
            out["second"] = dict(phase=float(cand[1]), dur=float(cand[2]), visits=v2)
    return out


def eclipses(per, a, b):
    if not per["ok"]:
        return []
    e = []
    for off, w in [(0, per["dur"])] + ([(per["second"]["phase"], per["second"]["dur"])] if per["second"] else []):
        c0 = per["t0"] + off * per["P"]
        e += [(c0 + n * per["P"], w) for n in range(int((a - c0) // per["P"]), int((b - c0) // per["P"]) + 2)]
    return e


def same_place(sectors, per, lead, depth):
    if not per["ok"]:
        return "UNCLEAR", []
    v = [x for x in visits(sectors, lead[0], per["P"], lead[1], depth, lead) if depth / x["noise"] >= 5]
    hit = [x["snr"] >= 3 and x["depth"] >= .5 * depth for x in v]
    if len(v) < 3:
        return "UNCLEAR", v
    return ("YES" if np.mean(hit) >= .5 else "NO" if np.mean(hit) <= .25 else "UNCLEAR"), v


def others(sectors, d, depth):
    """separate boxes as strong as a lead, real and upside-down"""
    out = dict(real=[], flip=[])
    for s, t, f in sectors:
        if len(t) < 100:
            continue
        step = float(np.median(np.diff(t)))
        x = [(c, box(t, f, c, d, step)) for c in np.arange(t[0] + d, t[-1] - d, d / 2)]
        x = [(c, v) for c, v in x if v is not None]
        if len(x) < 20 or mad([v for _, v in x]) == 0:
            continue
        sd = mad([v for _, v in x])
        for name, sign in (("real", 1), ("flip", -1)):
            got = []
            for c, v in sorted(x, key=lambda q: -sign * q[1]):
                if sign * v >= max(7 * sd, .5 * depth) and all(abs(c - g) > d + .5 for g, _ in got):
                    got.append((c, sign * v / sd))
            out[name] += [dict(sector=int(s), time=float(c), snr=float(v)) for c, v in got]
    return out


# ---------- pixels ----------
def gauss(p, X, Y):
    return p[0] * np.exp(-((X - p[1]) ** 2 + (Y - p[2]) ** 2) / (2 * p[3] ** 2)) + p[4]


def fit(img, sd, xy):
    """(amplitude, x, y, width, level): best of nine starting places"""
    from scipy.optimize import least_squares
    Y, X = np.mgrid[:img.shape[0], :img.shape[1]]
    good = np.isfinite(img) & np.isfinite(sd) & (sd > 0)
    best, top = None, max(float(np.nanmax(img)), 1e-6)
    for dx in (-1.5, 0, 1.5):
        for dy in (-1.5, 0, 1.5):
            lo = [0, xy[0] - 3.5, xy[1] - 3.5, .5, -np.inf]
            hi = [np.inf, xy[0] + 3.5, xy[1] + 3.5, 1.5, np.inf]
            r = least_squares(lambda p: ((gauss(p, X, Y) - img) / sd)[good], [top, xy[0] + dx, xy[1] + dy, .8, 0.], bounds=(lo, hi))
            if best is None or r.cost < best.cost:
                best = r
    return best.x


def pixel_check(t, cube, c, d, xy, lost, skip=()):
    """t sorted, cube (n, ny, nx), xy = the star's pixel place, lost = total light (e/s) the dip takes from the star"""
    n, ny, nx = cube.shape
    flat = cube.reshape(n, -1)
    good = np.isfinite(flat).mean(axis=0) > .99
    flat = np.where(np.isfinite(flat), flat, 0)
    step = float(np.median(np.diff(t)))
    shape = lambda v: np.where(good, v, np.nan).reshape(ny, nx)
    dep = box(t, flat, c, d, step)
    fk = [shape(v) for v in (box(t, flat, x, d, step) for x in fakes(t, d, c, step, skip)) if v is not None]
    if dep is None or len(fk) < 20:
        return dict(word="UNCLEAR", why="not enough pixel data", n=len(fk))
    img = shape(dep)
    med = np.median(fk, axis=0)
    sd = 1.4826 * np.median(np.abs(np.array(fk) - med), axis=0)
    p = fit(img, sd, xy)
    Y, X = np.mgrid[:ny, :nx]
    star = gauss([1, xy[0], xy[1], .8, 0], X, Y)
    star *= lost / np.sum(star)
    pl = np.array([fit(v + star, sd, xy)[1:3] for v in fk])
    mid = np.median(pl, axis=0)
    err = np.hypot(*(pl - mid).T)
    off = float(np.hypot(p[1] - mid[0], p[2] - mid[1]))
    # signal: one star shape at the fitted place, the same measurement at every fake time
    g = gauss([1, p[1], p[2], p[3], 0], X, Y)
    k = np.isfinite(img) & (sd > 0)
    A = np.c_[g[k], np.ones(k.sum())] / sd[k][:, None]
    amp = lambda v: float(np.linalg.lstsq(A, v[k] / sd[k], rcond=None)[0][0])
    snr = amp(img) / mad([amp(v) for v in fk])
    if snr < 5 or np.median(err) > .5:
        word = "UNCLEAR"
    elif off <= np.quantile(err, .95):
        word = "ON TARGET"
    elif off > 1 and off > err.max():
        word = "OFF TARGET"
    else:
        word = "UNCLEAR"
    return dict(word=word, snr=float(snr), off=off, err_mid=float(np.median(err)), err95=float(np.quantile(err, .95)), err_max=float(err.max()), n=len(fk), fit=[float(v) for v in p],
                star=[float(v) for v in xy], planted_mid=[float(v) for v in mid], img=img, sd=sd)


# ---------- the word ----------
def word(r):
    if r["pixels"] == "OFF TARGET" or r["same_place"] == "YES":
        return "EXPLAINED"
    if r["warnings"]:
        return "WEAKENED"
    if r["pixels"] == "ON TARGET" and r["period_ok"] and r["same_place"] == "NO" and not r["missing"]:
        return "STRONGER"
    return "OPEN"


# ---------- downloads ----------
def log(what, url, size, dest, why):
    with open(f"{ROOT}/research/downloads.csv", "a", newline="", encoding="utf-8") as f:
        csv.writer(f).writerow([datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), what, url, size, str(dest).replace("/", "\\"), why, "t180"])


def fetch():
    (D / "pixels").mkdir(parents=True, exist_ok=True)
    (D / "gaia").mkdir(exist_ok=True)
    for name, (star, sec, *_) in LEADS.items():
        lc = next(p for s, pr, p in products(star, sec) if pr == "SPOC")
        fn = os.path.basename(lc).replace("_lc.fits", "_tp.fits")
        dest = D / "pixels" / fn
        if not dest.exists():
            url = f"https://mast.stsci.edu/api/v0.1/Download/file?uri=mast:TESS/product/{fn}"
            part = dest.with_suffix(".part")
            with urllib.request.urlopen(url, timeout=120) as r, open(part, "wb") as f:
                while chunk := r.read(1 << 20):
                    f.write(chunk)
            part.rename(dest)
            log(f"T180 {name}: SPOC 2-minute pixel file, sector {sec}", url, dest.stat().st_size, dest, "which star dims (rules check 8)")
        print(name, fn, dest.stat().st_size, "bytes", flush=True)
        g = D / "gaia" / f"{name}.csv"
        if not g.exists():
            _, h, _ = columns(lc)
            ra, dec = h["RA_OBJ"], h["DEC_OBJ"]
            import urllib.parse
            q = ("SELECT source_id, ra, dec, pmra, pmdec, phot_g_mean_mag, phot_rp_mean_mag, ruwe, non_single_star FROM gaiadr3.gaia_source "
                 f"WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra}, {dec}, {63 / 3600}))")
            url = "https://gaia.ari.uni-heidelberg.de/tap/sync"
            body = urllib.parse.urlencode(dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=q)).encode()
            try:
                with urllib.request.urlopen(url, data=body, timeout=120) as r:
                    rows = list(csv.reader(r.read().decode("utf-8").splitlines()))
            except urllib.error.HTTPError as e:
                sys.exit("Gaia query refused: " + e.read()[:400].decode("utf-8", "replace"))
            if rows[0][:3] != ["source_id", "ra", "dec"] or len(rows) < 2:
                sys.exit(f"unexpected Gaia answer: {rows[:2]}")
            with open(g, "w", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                w.writerow(["Source", "RA_ICRS", "DE_ICRS", "pmRA", "pmDE", "Gmag", "RPmag", "RUWE", "NSS", "_r"])
                for x in rows[1:]:
                    sep = 3600 * np.hypot((float(x[1]) - ra) * np.cos(np.radians(dec)), float(x[2]) - dec)
                    w.writerow(x + [f"{sep:.3f}"])
            log(f"T180 {name}: Gaia DR3 stars within 63 arcseconds", url, g.stat().st_size, g, "neighbours (rules check 9); VizieR gave 404 and the ESA archive was down for DR4")
        print(name, "Gaia rows", sum(1 for _ in open(g, encoding="utf-8")) - 1, flush=True)


def neighbours(name, depth):
    rows = list(csv.DictReader(open(D / "gaia" / f"{name}.csv", encoding="utf-8")))
    num = lambda r, k: float(r[k]) if r.get(k) not in (None, "", "--") else np.nan
    for r in rows:
        r["mag"] = num(r, "RPmag") if np.isfinite(num(r, "RPmag")) else num(r, "Gmag")
    near = [r for r in rows if num(r, "_r") <= 5]
    me = min(near or rows, key=lambda r: r["mag"])                 # the brightest star within 5 arcseconds of the target's place
    out = []
    for r in rows:
        if r is me or not np.isfinite(r["mag"]):
            continue
        ratio = 10 ** (-.4 * (r["mag"] - me["mag"]))
        out.append(dict(source=r["Source"], sep=num(r, "_r"), mag=r["mag"], ratio=float(ratio), could=bool(ratio >= depth), ra=num(r, "RA_ICRS"), dec=num(r, "DE_ICRS")))
    return dict(target=dict(source=me["Source"], sep=num(me, "_r"), mag=me["mag"], ruwe=num(me, "RUWE"), nss=me.get("NSS")), stars=sorted(out, key=lambda x: x["sep"]))


# ---------- the real check ----------
def real(name):
    star, sec, c, dh, ppm, old, found, periods, ecl = LEADS[name]
    d, depth, lead = dh / 24, ppm * 1e-6, (c, dh / 24)
    out = D / f"{name}.json"
    if out.exists() or (D / f"{name}.started").exists():
        sys.exit("already run")
    (D / f"{name}.started").write_text("started")
    r, keep = dict(lead=name, star=star, sector=sec, warnings=[], missing=[]), {}

    by = {}
    for s, pr, p in products(star):
        by.setdefault(s, {})[pr] = p
    sectors = []
    for s in sorted(by):
        for pr in ("SPOC", "TESS-SPOC", "QLP"):
            if pr in by[s]:
                cols, _, _ = columns(by[s][pr])
                t, f = series(cols, clean_name(cols))
                if len(t) >= 200:
                    sectors.append((s, t, f))
                    break
    print(name, "sectors with light:", len(sectors), flush=True)
    per = find_period(sectors, periods, ecl, lead)
    r["period_ok"], r["period"] = per["ok"], per
    skip = eclipses(per, c - 40, c + 40)
    r["nearest_eclipse_d"] = min([abs(c - e) for e, _ in skip], default=None)
    if any(abs(c - e) <= (w + d) / 2 + .1 for e, w in skip):
        r["warnings"].append("NEAR ECLIPSE")
    r["same_place"], r["same_place_orbits"] = same_place(sectors, per, lead, depth)
    print(name, "period done", flush=True)

    r["light"], clean_seen = [], []
    for pr, p in by[sec].items():
        cols, _, _ = columns(p)
        for col in [x for x in ("SAP_FLUX", "PDCSAP_FLUX", "KSPSAP_FLUX", "DET_FLUX", "SYS_RM_FLUX") if x in cols]:
            t, f = series(cols, col)
            x = strength(t, f, c, d, skip=skip)
            seen = None if x is None else bool(x["snr"] >= 3 and .5 * depth <= x["depth"] <= 2 * depth)
            r["light"].append(dict(light=pr, col=col, seen=seen, **(x or {})))
            keep[f"t|{pr}|{col}"], keep[f"f|{pr}|{col}"] = t, f
            if col == clean_name(cols):
                clean_seen.append(seen)
                if pr == found:
                    if x is None:
                        r["missing"].append("stands out")
                    elif x["top"] >= x["snr"]:
                        r["warnings"].append("ORDINARY")
    if not any(s is not None for s in clean_seen):
        r["missing"].append("cleaned light")
    if any(s is False for s in clean_seen):
        r["warnings"].append("NOT IN ALL CLEANED LIGHT")

    pr = "SPOC" if "SPOC" in by[sec] else "TESS-SPOC"
    cols, h0, h1 = columns(by[sec][pr])
    t, b = series(cols, "SAP_BKG", norm=False)
    r["background"] = strength(t, b, c, d, skip=skip)
    keep["t|bkg"], keep["f|bkg"] = t, b
    if r["background"] is None:
        r["missing"].append("background")
    elif abs(r["background"]["snr"]) >= 5:
        r["warnings"].append("BACKGROUND")
    for i in "12":
        cols["CEN" + i] = cols["MOM_CENTR" + i] - cols["POS_CORR" + i]
        t, x = series(cols, "CEN" + i, norm=False)
        r["centre" + i] = strength(t, x, c, d, skip=skip)
        keep["t|cen" + i], keep["f|cen" + i] = t, x

    cols2, _, _ = columns(by[sec][found])
    t, f = series(cols2, clean_name(cols2))
    lo, hi = c - d / 2 - .25, c + d / 2 + .25
    z = t[(t >= lo) & (t <= hi)]
    edges = np.r_[lo, z, hi]
    raw_q = cols["QUALITY"].astype(int)
    k = np.isfinite(cols["TIME"]) & (cols["TIME"] >= lo) & (cols["TIME"] <= hi)
    r["dump"] = bool(((raw_q[k] & 32) > 0).any())
    r["widest_break_d"] = float(np.max(np.diff(edges)))
    if r["dump"] or r["widest_break_d"] > .2 or t[0] > lo or t[-1] < hi:
        r["warnings"].append("GAP")
    r["flagged_points_in_dip"] = int((raw_q[np.isfinite(cols["TIME"]) & (np.abs(cols["TIME"] - c) <= d / 2)] != 0).sum())

    R = h0.get("RADIUS")
    r["radius_sun"], r["teff"], r["tmag"], r["crowdsap"] = R, h0.get("TEFF"), h0.get("TESSMAG"), h1.get("CROWDSAP")
    r["size_rjup"] = None if not R else float(R) * depth ** .5 / .10276
    if r["size_rjup"] and r["size_rjup"] > 2.2:
        r["warnings"].append("TOO DEEP")
    r["neighbours"] = neighbours(name, depth)
    r["others"] = others(sectors, d, depth)
    print(name, "light done", flush=True)

    from astropy.io import fits
    from astropy.wcs import WCS
    tp = next(p for p in (D / "pixels").glob(f"*s{sec:04d}-{star:016d}*_tp.fits"))
    with fits.open(tp) as h:
        T = np.asarray(h[1].data["TIME"], float)
        cube = np.asarray(h[1].data["FLUX"], float)
        q = np.asarray(h[1].data["QUALITY"])
        k = np.isfinite(T) & (q == 0) & np.isfinite(cube).any(axis=(1, 2))
        T, cube = T[k], cube[k]
        w, ap = WCS(h[2].header), np.asarray(h[2].data)
        H = h[0].header
    yrs = (2457000 + c - 2451545.0) / 365.25
    dec = H["DEC_OBJ"] + (H.get("PMDEC") or 0) / 3.6e6 * yrs
    ra = H["RA_OBJ"] + (H.get("PMRA") or 0) / 3.6e6 * yrs / np.cos(np.radians(dec))
    xy = [float(v) for v in w.all_world2pix(ra, dec, 0)]
    mask = (ap & 2) > 0
    total = float(np.median(np.nansum(cube[:, mask], axis=1)))
    lost = depth * total * float(h1.get("CROWDSAP") or 1) / float(h1.get("FLFRCSAP") or 1)
    px = pixel_check(T, cube, c, d, xy, lost, skip)
    for a in ("img", "sd"):
        if a in px:
            keep[a] = px.pop(a)
    keep["mean"], keep["aperture"] = np.nanmedian(cube, axis=0), mask
    st = r["neighbours"]["stars"]
    keep["gaia_xy"] = np.array([w.all_world2pix(s["ra"], s["dec"], 0) for s in st], float).reshape(-1, 2)
    keep["gaia_could"], keep["gaia_ratio"] = np.array([s["could"] for s in st]), np.array([s["ratio"] for s in st])
    if px.get("fit"):
        fr, fd = [float(v) for v in w.all_pix2world(px["fit"][1], px["fit"][2], 0)]
        sep = lambda s: 3600 * np.hypot((s["ra"] - fr) * np.cos(np.radians(fd)), s["dec"] - fd)
        px["closest_gaia_to_fit"] = [dict(source=s["source"], arcsec=float(sep(s)), could=s["could"]) for s in sorted(st, key=sep)[:3]]
        px["target_arcsec_from_fit"] = float(PIX * np.hypot(px["fit"][1] - xy[0], px["fit"][2] - xy[1]))
    r["pixel_detail"], r["pixels"] = px, px["word"]
    r["word"] = word(r)
    np.savez_compressed(D / f"{name}.npz", **keep)
    out.write_text(json.dumps(r, indent=1), encoding="utf-8")
    print(name, "DONE", r["word"])


# ---------- made-up checks ----------
def selftest():
    chk = []
    g = np.random.default_rng(180)

    def sector(a, step=10 / 1440, sd=1e-3, dips=(), wave=0.):
        t = np.arange(a, a + 26, step)
        t = t[(t < a + 12.5) | (t > a + 13.5)]
        f = 1 + g.normal(0, sd, len(t)) + wave * np.sin(2 * np.pi * t / 6.3)
        for c, d, dep in dips:
            f[np.abs(t - c) <= d / 2] -= dep
        return t, f

    t, f = sector(100, dips=[(107, .125, .005)], wave=.002)
    x = strength(t, f, 107, .125)
    chk.append(("a planted dip keeps its depth to 15% and is strong", abs(x["depth"] / .005 - 1) < .15 and x["snr"] > 7))
    chk.append(("a dip stands out from the fake times", x["top"] < x["snr"]))
    chk.append(("empty light gives nothing strong", abs(strength(t, f, 104.3, .125, lead=107)["snr"]) < 4))
    chk.append(("a dip in a gap can't be measured", strength(t, f, 113, .125) is None))
    P, t0, e2 = 9.16, 103.3, .37
    starts = (100, 130, 700, 1500, 1530)
    dips = [(t0 + (n + o) * P, .2, v) for n in range(0, 170) for o, v in ((0, .010), (e2, .006))]
    lead = (107.9, .125)
    secs = [(i, *sector(a, dips=dips + ([(lead[0], lead[1], .006)]))) for i, a in enumerate(starts)]
    per = find_period(secs, [P * 1.011], 0, lead)
    chk.append(("the period is found when the catalogue is 1.1% wrong", per["ok"] and abs(per["P"] - P) < .003))
    chk.append(("a second eclipse away from halfway is found", per["second"] is not None and min(abs(per["second"]["phase"] - q) for q in (e2, 1 - e2)) < .02))
    w, v = same_place(secs, per, lead, .006)
    chk.append(("a single dip doesn't repeat at the same place", w == "NO" and len(v) >= 3))
    secs2 = [(i, *sector(a, dips=dips + [(lead[0] + n * P, lead[1], .006) for n in range(170)])) for i, a in enumerate(starts)]
    per2 = find_period(secs2, [P * 1.011], 0, lead)
    chk.append(("a dip tied to the pair's orbit is YES", per2["ok"] and same_place(secs2, per2, lead, .006)[0] == "YES"))
    near = min(abs(dips[4][0] - e) for e, _ in eclipses(per, 100, 200))
    chk.append(("a measured eclipse lies on the true one", near < .06))
    noise = [(i, *sector(a)) for i, a in enumerate(starts)]
    chk.append(("pure noise is PERIOD UNSURE", not find_period(noise, [P], 0, lead)["ok"]))
    o = others([(0, *sector(100, dips=[(105, .125, .006), (118, .125, -.006)]))], .125, .006)
    chk.append(("other strong dips and bumps are counted once, on the right side", len(o["real"]) == 1 and len(o["flip"]) == 1))

    Y, X = np.mgrid[:11, :11]
    psf = lambda x, y: (lambda z: z / z.sum())(np.exp(-((X - x) ** 2 + (Y - y) ** 2) / (2 * .85 ** 2)))
    T = np.arange(100, 126, 10 / 1440)
    T = T[(T < 112.5) | (T > 113.5)]

    def cube(x, y, lost):
        C = 2000 * psf(5.2, 4.9)[None] + 1500 * psf(6.9, 6.0)[None] + g.normal(0, 1.2, (len(T), 11, 11))
        C[np.abs(T - 107) <= .0625] -= lost * psf(x, y)
        return C
    on = [pixel_check(T, cube(5.2, 4.9, 20), 107, .125, [5.2, 4.9], 20) for _ in range(5)]
    away = [pixel_check(T, cube(6.9, 6.0, 20), 107, .125, [5.2, 4.9], 20) for _ in range(3)]
    weak = [pixel_check(T, cube(5.2, 4.9, .5), 107, .125, [5.2, 4.9], .5) for _ in range(3)]
    print("pixel tests", [(p["word"], round(p.get("off", 0), 2), round(p.get("snr", 0), 1)) for p in on + away + weak])
    chk.append(("pixels: a dip on the star is never OFF TARGET, and most are ON TARGET", all(p["word"] != "OFF TARGET" for p in on) and sum(p["word"] == "ON TARGET" for p in on) >= 4))
    chk.append(("pixels: a dip on a neighbour 2 pixels away is OFF TARGET", all(p["word"] == "OFF TARGET" for p in away)))
    chk.append(("pixels: a dip that's too weak is UNCLEAR", all(p["word"] == "UNCLEAR" for p in weak)))

    base = dict(pixels="ON TARGET", same_place="NO", warnings=[], period_ok=True, missing=[])
    W = lambda **k: word(dict(base, **k))
    chk.append(("the words follow the rules", [W(), W(pixels="OFF TARGET", warnings=["GAP"]), W(same_place="YES"), W(warnings=["GAP"]), W(pixels="UNCLEAR"), W(period_ok=False), W(same_place="UNCLEAR"), W(missing=["background"])] ==
                ["STRONGER", "EXPLAINED", "EXPLAINED", "WEAKENED", "OPEN", "OPEN", "OPEN", "OPEN"]))
    for n, good in chk:
        print("pass" if good else "FAIL", "|", n)
    print(f"{sum(bool(x) for _, x in chk)} of {len(chk)} checks passed")
    sys.exit(0 if all(x for _, x in chk) else 1)


if __name__ == "__main__":
    {"selftest": selftest, "fetch": fetch}[sys.argv[1]]() if sys.argv[1] != "real" else real(sys.argv[2])
