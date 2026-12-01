r"""T176 step A (Claude, 1 Dec 2026): ready-made Eleanor-Lite light against our own light, on faint design stars. Rules: STEP-A-RULES-2026-12-01.md.
Modes:  selftest (made-up arrays only) | fetch (downloads the files; opens none) | measure g2, then measure g3 (opens them once and refuses to run twice) | report (prints the totals)
Prints totals only. Per-star rows stay in data/eleanor-light-2026-12-01/.
Run: .venv\Scripts\python.exe -I -B research\stage3\t176\step_a.py <mode>"""
import collections, csv, glob, json, os, pathlib, sys, time, urllib.request
import numpy as np

ROOT = "D:/second-sun"
OUT = pathlib.Path(f"{ROOT}/data/eleanor-light-2026-12-01")
LIST = pathlib.Path(f"{ROOT}/data/eleanor-listing-2026-12-01/head-results.json")
BASE = "https://mast.stsci.edu/api/v0.1/Download/file/?uri=mast:HLSP/gsfc-eleanor-lite"
MAIN, HOURS = 10, (6.5, 10, 15)


def sample():
    camp, mag = {}, {}
    with open(f"{ROOT}/targets/r1_targets.csv", encoding="utf-8-sig") as f:
        for r in csv.DictReader(l for l in f if not l.startswith("#")):
            if r["list"] in ("g2", "g3") and r["design_seen"] == "1":
                camp.setdefault(int(r["tic"]), []).append(r["list"])
                mag[int(r["tic"])] = float(r["tmag"])
    hidden = {int(json.load(open(p))["star"]) for p in glob.glob(f"{ROOT}/data/t175/truth-*.json")}      # never printed
    rows = [(t, s, n) for t, s, code, n in json.load(open(LIST)) if code == 200 and 12 <= mag[t] < 14]    # a star outside the design list stops the script
    keep = [(t, s, n, camp[t]) for t, s, n in rows if t not in hidden]
    print(f"faint design star-sectors with a file: {len(rows)}; left out because their star is a T175 example: {len(rows) - len(keep)}")
    return keep


def name(t, s):
    return f"hlsp_gsfc-eleanor-lite_tess_ffi_s{s:04d}-{t:016d}_tess_v1.0_lc.fits"


def mad(x):
    x = x[np.isfinite(x)]
    return 1.4826 * float(np.median(np.abs(x - np.median(x)))) if len(x) else np.nan


def rel_depth(ours, other, sc):
    """slope through zero of the other light's drop against ours, on points more than 5 scatters below normal"""
    k = np.isfinite(ours) & np.isfinite(other) & (1 - ours > 5 * sc)
    if k.sum() < 5:
        return None
    x, y = 1 - ours[k], 1 - other[k]
    s = float((x * y).sum() / (x * x).sum())
    return s if 0.2 <= s <= 5 else None


def match(te, t, f, cad_min):
    """our light at Eleanor's times (NaN where there is no match), and the share of our points that were used"""
    out, used = np.full(len(te), np.nan), np.zeros(len(t), bool)
    if cad_min < 10:
        lo, hi = np.searchsorted(t, te - 15 / 1440), np.searchsorted(t, te + 15 / 1440)
        for i, (a, b) in enumerate(zip(lo, hi)):
            if b - a >= 8:
                out[i] = f[a:b].mean()
                used[a:b] = True
    else:
        j = np.searchsorted(t, te).clip(1, len(t) - 1)
        j = np.where(np.abs(t[j - 1] - te) < np.abs(t[j] - te), j - 1, j)
        ok = np.abs(t[j] - te) < 5 / 1440
        out[ok] = f[j[ok]]
        used[j[ok]] = True
    return out, float(used.mean())


def summary(stars, seed=2026120176):
    v = np.array([np.median(x) for x in stars.values()])
    r = np.random.default_rng(seed)
    b = np.median(v[r.integers(0, len(v), (4000, len(v)))], axis=1)
    return float(np.median(v)), float(np.quantile(b, .025)), float(np.quantile(b, .975)), len(v)


def verdict(med, lo, hi, n):
    if n < 40:
        return "NOT TESTED (fewer than 40 stars)"
    if med >= 1.30 and lo > 1.15:
        return "HELPS"
    if hi < 1.10:
        return "DOES NOT HELP"
    return "UNCLEAR (counts as not shown to help)"


def box_noise(S2, t, f):
    pr = S2.Prod(t, f)
    out = {}
    for h in HOURS:
        if h in S2.DURS_H:
            m = pr.scores(h)[2]
            m = np.asarray(m, float)
            out[h] = mad(m) if np.isfinite(m).sum() >= 20 else np.nan
    return out


def frozen(camp):
    sys.path.insert(0, f"{ROOT}/data/fable/f2")
    import x4_faint as X
    X.HERE = f"{ROOT}/data/fable/f2"
    X.init(camp)
    return X.G


def selftest():
    G = frozen("g2")
    S2 = G["S2"]
    print("box lengths in the frozen search:", list(S2.DURS_H), "| main one present:", MAIN in S2.DURS_H)
    if MAIN not in S2.DURS_H:
        sys.exit("STOP: the main box length does not exist")
    r = np.random.default_rng(7)
    t = np.concatenate([np.arange(0, 12.5, 1 / 48), np.arange(13.6, 26, 1 / 48)])
    ecl = np.abs((t + 1) % 5 - 2.5) < 0.1
    good, gains = ~ecl, []
    for k in range(60):                                    # made-up truth: depth 0.8, noise ratio 1.6, so the gain is 1.28
        ours = 1 - 0.1 * ecl + r.normal(0, 0.0016, len(t))
        other = 1 - 0.08 * ecl + r.normal(0, 0.0010, len(t))
        d = rel_depth(ours[ecl], other[ecl], mad(ours[good]))
        gains.append(d * box_noise(S2, t[good], ours[good])[MAIN] / box_noise(S2, t[good], other[good])[MAIN])
    print(f"made-up gain should be 1.28; middle of 60 tries: {np.median(gains):.3f}")
    t2 = np.arange(0, 5, 2 / 1440)
    a, ua = match(np.arange(0.5, 4.5, 1 / 48), t2, 1 + 0.01 * t2, 2)
    b, ub = match(t + 0.001, t, 1 + 0.01 * t, 30)
    c, uc = match(t + 0.006, t, t, 30)                     # 8.6 minutes off: nothing may match
    ok = [abs(np.median(gains) - 1.28) < 0.06, np.allclose(a, 1 + 0.01 * np.arange(0.5, 4.5, 1 / 48), atol=2e-5), ub == 1.0, not np.isfinite(c).any() and uc == 0,
          rel_depth(np.ones(20), np.ones(20), 0.001) is None, rel_depth(np.full(20, .9), np.full(20, .999), 0.001) is None,
          verdict(1.4, 1.2, 1.5, 60) == "HELPS", verdict(1.4, 1.1, 1.5, 60).startswith("UNCLEAR"), verdict(1.0, .95, 1.09, 60) == "DOES NOT HELP",
          verdict(1.0, .95, 1.2, 60).startswith("UNCLEAR"), verdict(2, 2, 2, 39).startswith("NOT TESTED")]
    print("checks passed:", sum(ok), "of", len(ok), "" if all(ok) else ok)
    sys.exit(0 if all(ok) else 1)


def fetch():
    (OUT / "fits").mkdir(parents=True, exist_ok=True)
    rows, total, bad = sample(), 0, 0
    for i, (t, s, n, _) in enumerate(rows):
        f = OUT / "fits" / name(t, s)
        x = f"{t:016d}"
        for k in range(4):
            if f.exists() and f.stat().st_size == n:
                break
            try:
                u = f"{BASE}/s{s:04d}/{x[:4]}/{x[4:8]}/{x[8:12]}/{x[12:]}/{name(t, s)}"
                b = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=90).read()
                if len(b) == n and b[:6] == b"SIMPLE":
                    f.write_bytes(b)
            except Exception:
                time.sleep(3 * (k + 1))
        ok = f.exists() and f.stat().st_size == n
        total, bad = total + (n if ok else 0), bad + (not ok)
        if (i + 1) % 50 == 0:
            print(i + 1, "of", len(rows), flush=True)
    print(f"files saved: {len(rows) - bad} of {len(rows)}; {total / 1e6:.1f} MB; failed: {bad}")


def measure():
    """one campaign in each process, because the frozen code sets itself up for one campaign"""
    one = sys.argv[2]
    assert one in ("g2", "g3")
    res = OUT / f"rows-{one}.json"
    if res.exists():
        sys.exit("already measured: step A runs once")
    from astropy.io import fits
    todo, rows, why = sample(), [], collections.Counter()
    for camp in (one,):
        G = frozen(camp)
        S2, A, PM = G["S2"], G["A"], G["PM"]
        for tic, sec, n, camps in todo:
            if camp != camps[0]:                           # a star on both lists is measured once
                continue
            try:
                p = OUT / "fits" / name(tic, sec)
                if not p.exists():
                    why["file not downloaded"] += 1
                    continue
                with fits.open(p, memmap=False) as h:
                    d = h[1].data
                    te, q = np.asarray(d["TIME"], float), np.asarray(d["QUALITY"])
                    col = {c: np.asarray(d[c], float) for c in ("CORR_FLUX", "PCA_FLUX")}
                got = []
                for o in sorted(glob.glob(f"{ROOT}/data/{camp}/{tic}/*.fits")):
                    if fits.getheader(o, 0).get("SECTOR") != sec:
                        continue
                    t, f, _, info = S2.load(o, info=True)
                    if info["needs_windows"]:
                        s0, cam, ccd = A.head(pathlib.Path(o))
                        nbw, nn = A.neighbour_windows(s0, cam, ccd, tic)
                        own = next(iter(glob.glob(f"{ROOT}/data/{camp}/{tic}/tess*-s{s0:04d}-{tic:016d}-*_lc.fits")), None)
                        k = S2.in_windows(t, S2.good_windows(own)) if own else (S2.in_windows(t, nbw) if nn >= 2 else np.zeros(len(t), bool))
                        t, f = t[k], f[k]
                    if len(t) < 200:
                        continue
                    k = np.argsort(t)
                    t, f = t[k], f[k]
                    r = dict(tic=tic, sec=sec, prod=info["product"])
                    for c, fe in col.items():
                        good = np.isfinite(te) & np.isfinite(fe) & (q == 0)
                        a, fa = te[good], fe[good]
                        k = np.argsort(a)
                        a, fa = a[k], fa[k]
                        if len(a) < 200 or not np.nanmedian(fa) > 0:
                            continue
                        mine, used = match(a, t, f, info["cadence_min"])
                        k = np.isfinite(mine)
                        if k.sum() < 200:
                            continue
                        a, fa, mine = a[k], fa[k] / np.nanmedian(fa[k]), mine[k] / np.nanmedian(mine[k])
                        tm = PM.mask_runs(a, mine, A.PER.get(tic, []), tic)[0]
                        keep = np.isin(a, tm)
                        if keep.sum() < 200:
                            continue
                        x = dict(n=int(k.sum()), used=round(used, 3), dep=rel_depth(mine[~keep], fa[~keep], mad(mine[keep])))
                        no, ne = box_noise(S2, a[keep], mine[keep]), box_noise(S2, a[keep], fa[keep])
                        x["noise"] = {str(h): [no[h], ne[h]] for h in no}
                        r[c] = x
                    if "CORR_FLUX" in r or "PCA_FLUX" in r:
                        got.append(r)
                if not got:
                    why["no product of ours with 200 matched points"] += 1
                rows += got
            except Exception as e:
                why[f"error {type(e).__name__}"] += 1
    res.write_text(json.dumps(dict(rows=rows, why=why)), encoding="utf-8")
    print(one, "measured; no result is printed here")


def report():
    both = [json.loads((OUT / f"rows-{c}.json").read_text(encoding="utf-8")) for c in ("g2", "g3")]
    rows = both[0]["rows"] + both[1]["rows"]
    why = collections.Counter(both[0]["why"]) + collections.Counter(both[1]["why"])
    print("star-sectors without a comparison:", dict(why) or "none")

    def gains(c, h, prods=None):
        per, nodep, nn = collections.defaultdict(list), 0, 0
        for r in rows:
            if c not in r or (prods and r["prod"] not in prods):
                continue
            no, ne = r[c]["noise"].get(str(h), (np.nan, np.nan))
            nn += 1
            if r[c]["dep"] is None:
                nodep += 1
            elif np.isfinite(no) and np.isfinite(ne) and no > 0 and ne > 0:
                per[r["tic"], r["sec"]].append(r[c]["dep"] * no / ne)
        stars = collections.defaultdict(list)
        for (tic, _), v in per.items():
            stars[tic].append(min(v))                      # the lowest gain is the one against our best product
        return stars, nodep, nn, len(per)

    for c in ("CORR_FLUX", "PCA_FLUX"):
        for h in HOURS:
            stars, nodep, nn, ns = gains(c, h)
            if not stars:
                continue
            med, lo, hi, n = summary(stars)
            tag = "  <== MAIN: " + verdict(med, lo, hi, n) if (c, h) == ("CORR_FLUX", MAIN) else ""
            print(f"{c}, {h} h, against our best: middle gain {med:.2f} ({lo:.2f} to {hi:.2f}); {n} stars, {ns} star-sectors; {nodep} of {nn} product pairs had no usable eclipse depth{tag}")
    for pr in ("QLP", "TESS-SPOC", "SPOC"):
        stars = gains("CORR_FLUX", MAIN, {pr})[0]
        if len(stars) >= 5:
            med, lo, hi, n = summary(stars)
            print(f"CORR_FLUX, {MAIN} h, against {pr} only: {med:.2f} ({lo:.2f} to {hi:.2f}); {n} stars")
    R = [r["CORR_FLUX"] for r in rows if "CORR_FLUX" in r]
    dep = [x["dep"] for x in R if x["dep"] is not None]
    nr = [x["noise"][str(MAIN)][0] / x["noise"][str(MAIN)][1] for x in R if x["noise"][str(MAIN)][1] > 0]
    if R and dep:
        print(f"all product pairs, CORR_FLUX: middle relative depth {np.median(dep):.2f}; middle (our noise / Eleanor's noise, {MAIN} h) {np.nanmedian(nr):.2f}; middle share of our light with an Eleanor match {np.median([x['used'] for x in R]):.2f}")


if __name__ == "__main__":
    {"selftest": selftest, "fetch": fetch, "measure": measure, "report": report}[sys.argv[1]]()
