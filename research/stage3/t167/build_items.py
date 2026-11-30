r"""T167: plant the planets in the pixels and make the blinded item files. Rules: T167-PREREG-2026-11-30.md. Claude only.

Input: data/t167/plan.json and data/t167/cutouts/*.zip. Output: data/t167/items/g2/<id>.npz and g3/<id>.npz (what Codex gets),
labels-g2.json (what Codex gets), key-g3.json (Claude only, opened once, after Codex's frozen G3 score file exists).
Planting (only group P): frame -= depth x trapezoid(time) x star flux x official pixel response at the star's sub-pixel position, as in
the planet bench (10% ingress). Star flux = 15,000 e-/s x 10^(-0.4 (Tmag - 10)). The response comes from the TESS PRF FITS files (README
read in full; a different set for sectors 1 to 3), interpolated between the four nearest grid points and between sub-pixel samples.
Blinding: two leaks were found while writing this and closed before any item was made. (1) Every event length in the files is the nearest
box length (real events already use box lengths; a planted planet's exact length would give it away). (2) Every centre gets a random shift
of up to 15 minutes (a real event's centre sits on the search's time grid). The planted dip itself keeps its true length and time.
--prf    fetch only the needed PRF files (small; into data/t167/prf)
--check  checks that can fail, on the cutouts already here (no items are made):
         the official response must match the real star images (median correlation over isolated-enough stars at least 0.9 in the 5 x 5
         centre), and must match WORSE with its sub-pixel offset flipped or its rows and columns swapped
--build  make the item files (needs every cutout; runs the checks first and stops if they fail)
Run: .venv\Scripts\python.exe -I -B -u research\stage3\t167\build_items.py --prf|--check|--build"""
import collections, glob, io, json, math, os, random, re, sys, urllib.request, warnings, zipfile
import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
warnings.filterwarnings("ignore")

OUT = "D:/second-sun/data/t167"
BASE = "https://archive.stsci.edu/missions/tess/models/prf_fitsfiles/"
BOXES_H = (3, 4, 5, 6.5, 8, 10, 12, 15, 20)
UA = {"User-Agent": "Mozilla/5.0"}
items = json.load(open(OUT + "/plan.json"))["items"]


def open_cutout(star, sec):
    p = f"{OUT}/cutouts/{star}_{sec}.zip"
    if not os.path.exists(p):
        return None
    z = zipfile.ZipFile(p)
    n = [x for x in z.namelist() if x.endswith(".fits")]
    return fits.open(io.BytesIO(z.read(n[0]))) if n else None


def info(x, h):
    """Star position in the cutout (0-based x = column, y = row), camera, CCD and its place on the CCD."""
    px, py = WCS(h[2].header).all_world2pix(x["ra"], x["dec"], 0)
    col = h[1].header["1CRV4P"] + float(px)
    row = h[1].header["2CRV4P"] + float(py)
    return float(px), float(py), int(h[0].header["CAMERA"]), int(h[0].header["CCD"]), col, row


def grid_names(sec, cam, ccd):
    d = f"{OUT}/prf"
    os.makedirs(d, exist_ok=True)
    start = "start_s0001" if sec <= 3 else "start_s0004"
    lst = f"{d}/{start}_cam{cam}_ccd{ccd}.json"
    if not os.path.exists(lst):
        t = urllib.request.urlopen(urllib.request.Request(f"{BASE}{start}/cam{cam}_ccd{ccd}/", headers=UA), timeout=120).read().decode()
        json.dump(sorted(set(re.findall(r'href="([^"]*-prf-\d-\d-row\d+-col\d+\.fits)"', t))), open(lst, "w"))
    names = json.load(open(lst))
    out = {}
    for n in names:
        m = re.search(r"row(\d+)-col(\d+)\.fits", n)
        out[int(m.group(1)), int(m.group(2))] = (f"{BASE}{start}/cam{cam}_ccd{ccd}/{n}", f"{d}/{start}_{n}")
    return out


def corners(names, row, col):
    rows = sorted({k[0] for k in names}); cols = sorted({k[1] for k in names})
    r = min(max(row, rows[0]), rows[-1]); c = min(max(col, cols[0]), cols[-1])
    i = min(max(np.searchsorted(rows, r, "right") - 1, 0), len(rows) - 2)
    j = min(max(np.searchsorted(cols, c, "right") - 1, 0), len(cols) - 2)
    fr, fc = (r - rows[i]) / (rows[i + 1] - rows[i]), (c - cols[j]) / (cols[j + 1] - cols[j])
    return [((rows[i + a], cols[j + b]), (fr if a else 1 - fr) * (fc if b else 1 - fc)) for a in (0, 1) for b in (0, 1)]


def get_prf(p, u):
    """Fetch one response file unless it is already here; returns the bytes downloaded (cutouts may still be arriving)."""
    if os.path.exists(p):
        return 0
    b = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=120).read()
    open(p + ".part", "wb").write(b)
    os.replace(p + ".part", p)
    return len(b)


def fetch_prf():
    need, size, n = {}, 0, 0
    for x in items:
        h = open_cutout(x["star"], x["sec"])
        if h is None:
            continue
        with h:
            _, _, cam, ccd, col, row = info(x, h)
        names = grid_names(x["sec"], cam, ccd)
        for k, _ in corners(names, row, col):
            need[names[k][1]] = names[k][0]
    for p, u in need.items():
        k = get_prf(p, u)
        size += k; n += k > 0
    print(f"PRF files needed {len(need)}, fetched now {n}, {size / 1e6:.1f} MB")


_prf = {}


def prf_image(x, h):
    """11 x 11 pixel response for this star (sums to 1 over all pixels of the model)."""
    px, py, cam, ccd, col, row = info(x, h)
    names = grid_names(x["sec"], cam, ccd)
    img = 0
    for k, w in corners(names, row, col):
        u, p = names[k]
        if p not in _prf:
            get_prf(p, u)
            with fits.open(p) as f:
                _prf[p] = np.asarray(f[0].data, float)
        img = img + w * _prf[p]
    return sample(img, px, py), px, py


def sample(img, px, py, n=11, flip=False, swap=False):
    """Pixel values for a star at (px, py); 9 model samples per pixel, the model's centre is its middle sample."""
    if swap:
        img = img.T
    s = -1 if flip else 1
    mid = (img.shape[0] - 1) / 2

    def grid(p, m):
        return mid + 9 * ((np.arange(m) - round(p)) - s * (p - round(p)))
    out = []
    for m, off in ((n, 0), (13, None)):
        if off is None:            # every model pixel, for the normalisation
            yy = mid + 9 * (np.arange(-6, 7) - s * (py - round(py)))
            xx = mid + 9 * (np.arange(-6, 7) - s * (px - round(px)))
        else:
            yy, xx = grid(py, m), grid(px, m)
        Y, X = np.meshgrid(yy, xx, indexing="ij")
        i0, j0 = np.floor(Y).astype(int), np.floor(X).astype(int)
        v = np.zeros(Y.shape)
        for a in (0, 1):
            for b in (0, 1):
                i, j = i0 + a, j0 + b
                ok = (i >= 0) & (j >= 0) & (i < img.shape[0]) & (j < img.shape[1])
                w = (1 - np.abs(Y - i)) * (1 - np.abs(X - j))
                v[ok] += (w * img[np.clip(i, 0, img.shape[0] - 1), np.clip(j, 0, img.shape[1] - 1)])[ok]
        out.append(v)
    return out[0] / out[1].sum()


def median_image(h):
    q = np.asarray(h[1].data["QUALITY"]) == 0
    f = np.asarray(h[1].data["FLUX"], float)[q]
    f = f[np.isfinite(f).all((1, 2)) & (f != 0).any((1, 2))]
    return np.nanmedian(f, 0) if len(f) >= 50 else None


def run_check(limit=80):
    res = []
    for x in items:
        if not 8 <= x["tmag"] <= 12.5:          # not saturated, bright against the background
            continue
        h = open_cutout(x["star"], x["sec"])
        if h is None:
            continue
        with h:
            med = median_image(h)
            if med is None:
                continue
            model, px, py = prf_image(x, h)
            img = np.zeros(1)
            names = grid_names(x["sec"], *info(x, h)[2:4])
            img = sum(w * _prf[names[k][1]] for k, w in corners(names, *reversed(info(x, h)[4:6])))
        if not (3 < px < 7 and 3 < py < 7):
            continue
        cx, cy = int(round(px)), int(round(py))
        box = (slice(cy - 2, cy + 3), slice(cx - 2, cx + 3))
        y = med[box] - np.percentile(med, 10)
        cor = lambda m: np.corrcoef(y.ravel(), m[box].ravel())[0, 1]
        flux = 15000 * 10 ** (-0.4 * (x["tmag"] - 10))
        amp = (y * model[box]).sum() / (model[box] ** 2).sum() / flux
        res.append((cor(model), cor(sample(img, px, py, flip=True)), cor(sample(img, px, py, swap=True)), amp))
        if len(res) >= limit:
            break
    r = np.array(res)
    print(f"check on {len(r)} stars: correlation with the real image {np.median(r[:, 0]):.3f} (median); sub-pixel offset flipped {np.median(r[:, 1]):.3f}, "
          f"rows and columns swapped {np.median(r[:, 2]):.3f}; better than flipped for {100 * np.mean(r[:, 0] > r[:, 1]):.0f}% and than swapped for "
          f"{100 * np.mean(r[:, 0] > r[:, 2]):.0f}% of stars; fitted over expected flux {np.median(r[:, 3]):.2f} (quartiles {np.quantile(r[:, 3], .25):.2f} to {np.quantile(r[:, 3], .75):.2f})")
    ok = len(r) >= 20 and np.median(r[:, 0]) >= 0.9 and np.mean(r[:, 0] > r[:, 1]) > 0.75 and np.median(r[:, 0]) >= np.median(r[:, 2])
    print("CHECK PASSED" if ok else "CHECK FAILED: the planted star shape does not match the real images; no items may be made")
    return ok


def build():
    missing = [x for x in items if not os.path.exists(f"{OUT}/cutouts/{x['star']}_{x['sec']}.zip")]
    if missing:
        sys.exit(f"STOP: {len(missing)} items have no cutout yet (run --fetch again, or amend the rules first)")
    if not run_check():
        sys.exit(1)
    if os.path.exists(OUT + "/items"):
        sys.exit("STOP: item files already exist; nothing is overwritten")
    rng = np.random.default_rng(2026113004)
    labels, key, left = {}, {}, collections.Counter()
    for c in ("g2", "g3"):
        os.makedirs(f"{OUT}/items/{c}")
    for x in sorted(items, key=lambda x: x["id"]):
        shift = rng.uniform(-15, 15) / 1440
        h = open_cutout(x["star"], x["sec"])
        if h is None:
            left[x["c"], x["g"], "no light in the cutout"] += 1
            continue
        with h:
            t = np.asarray(h[1].data["TIME"], float)
            f = np.asarray(h[1].data["FLUX"], float)
            q = np.asarray(h[1].data["QUALITY"], int)
            med = median_image(h)
            model, px, py = prf_image(x, h)
        ok = np.isfinite(t) & np.isfinite(f).all((1, 2)) & (f != 0).any((1, 2))
        t, f, q = t[ok], f[ok], q[ok]
        box = min(BOXES_H, key=lambda b: abs(math.log(b / (24 * x["d"])))) / 24
        centre = x["t"] + shift
        half = max(3 * box, 1.0)
        inside = np.abs(t - x["t"]) <= x["d"] / 2
        w = np.abs(t - centre) <= half
        if med is None or inside.sum() < 3 or (w & ~inside).sum() < 6:
            left[x["c"], x["g"], "no light at the event"] += 1
            continue
        if x["g"] == "P":
            flux = 15000 * 10 ** (-0.4 * (x["tmag"] - 10))
            trap = np.clip((x["d"] / 2 - np.abs(t - x["t"])) / (0.1 * x["d"]), 0, 1)
            f = f - (x["depth"] * flux * trap)[:, None, None] * model[None]
        np.savez_compressed(f"{OUT}/items/{x['c']}/{x['id']}.npz", time=t[w], flux=f[w].astype(np.float32), quality=q[w],
                            xy=np.array([px, py]), tmag=x["tmag"], centre=centre, length_d=box, median_image=med.astype(np.float32))
        (labels if x["c"] == "g2" else key)[str(x["id"])] = x["g"]
    json.dump(labels, open(f"{OUT}/items/labels-g2.json", "w"))
    json.dump(key, open(f"{OUT}/key-g3.json", "w"))
    print("items made:", {"g2": len(labels), "g3": len(key)}, "G2 groups", dict(collections.Counter(labels.values())),
          "| G3 groups", dict(collections.Counter(key.values())), "| left out", dict(left))


if "--prf" in sys.argv:
    fetch_prf()
elif "--check" in sys.argv:
    sys.exit(0 if run_check() else 1)
elif "--build" in sys.argv:
    build()
else:
    sys.exit(__doc__)
