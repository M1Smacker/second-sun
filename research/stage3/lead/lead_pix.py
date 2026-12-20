r"""Lead checker: literature + pixel location (prototype of T207 / lesson L21). Claude, 19 Dec 2026.

For one event (TIC, sector, centre BTJD, duration h, product depth ppm):
  1. Literature: SIMBAD (Harvard mirror) id and 20" cone; VizieR (Harvard) VSX, Gaia DR3 EB, Prsa 2022, Kostov 2026 TGV
     within 10". A positive control (TIC 144882339 must be found in VSX) proves the VizieR query works.
  2. Pixels: TESScut 15 x 15 FFI cutout for that sector. Every 2 x 2 pixel box gets its own light curve, normalised by a
     running median; the dip depth is measured in each box and scored against 300 random times in the same sector.
     - where: the box that loses the most light, and its distance from the target star;
     - present: a small aperture on the star, plus a fake dip of the product depth injected at the same time, to prove a
       real dip of that size would be seen.
  Label: ON (dip within about 1.5 px of the star), OFF (dip on a box > 1.5 px away, nothing on the star),
         NOT-IN-PIXELS (no dip anywhere, though an injected one is plain), UNSURE.

Run:  .venv\Scripts\python.exe -I -B research\stage3\lead\lead_pix.py --test        (4 known answers from 18 Dec)
      .venv\Scripts\python.exe -I -B research\stage3\lead\lead_pix.py TIC SECTOR CENTRE DUR_H DEPTH_PPM
      .venv\Scripts\python.exe -I -B research\stage3\lead\lead_pix.py --csv FILE  (columns tic,sector,center,dur_h,depth_ppm)
"""
import os, sys, json, math, urllib.request, urllib.parse, warnings
warnings.filterwarnings("ignore")
import numpy as np
from scipy.ndimage import median_filter

ROOT = "D:/second-sun"
CACHE = ROOT + "/data/leadpix"
N = 15


def http(url, timeout=40):
    return urllib.request.urlopen(url, timeout=timeout).read().decode("utf-8", "replace")


def tic_info(tic):
    from astroquery.mast import Catalogs
    r = Catalogs.query_criteria(catalog="TIC", ID=int(tic))
    return float(r["ra"][0]), float(r["dec"][0]), float(r["Tmag"][0]), (float(r["rad"][0]) if r["rad"][0] is not None and np.isfinite(float(r["rad"][0] or np.nan)) else np.nan)


def vizier_rows(cat, ra, de, rad=10):
    q = urllib.parse.urlencode({"-source": cat, "-c": f"{ra:.6f} {de:+.6f}", "-c.rs": str(rad), "-out.max": "5"})
    txt = http("https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?" + q)
    lines = [l for l in txt.splitlines() if l and not l.startswith("#")]
    if len(lines) < 3:
        return []
    head = lines[0].split("\t")
    return [dict(zip(head, [x.strip() for x in l.split("\t")])) for l in lines[3:]]


CATS = {"B/vsx/vsx": "VSX", "I/358/veb": "GaiaDR3-EB", "J/ApJS/258/16": "Prsa2022", "J/AJ/171/29": "Kostov2026-TGV"}


def literature(tic, ra, de):
    out = {}
    # positive control, once per run
    if not getattr(literature, "ok", False):
        ctl = vizier_rows("B/vsx/vsx", 232.363419, -50.214391)
        if not ctl:
            raise RuntimeError("VizieR positive control failed: server not answering properly")
        literature.ok = True
    s = http(f"https://simbad.cfa.harvard.edu/simbad/sim-id?Ident=TIC+{tic}&output.format=ASCII&list.bibsel=on")
    if "Identifier not found" in s:
        q = urllib.parse.urlencode({"Coord": f"{ra} {de}", "Radius": "20", "Radius.unit": "arcsec", "output.format": "ASCII", "list.bibsel": "on"})
        s = http("https://simbad.cfa.harvard.edu/simbad/sim-coo?" + q)
        out["simbad"] = "none within 20 arcsec" if "No astronomical object" in s else "cone hit: " + " ".join(s.split("\n")[0:3])[:160]
    else:
        obj = next((l for l in s.splitlines() if l.startswith("Object")), "")
        bib = [l.strip() for l in s.splitlines() if len(l.strip()) == 19 and l.strip()[:4].isdigit()]
        out["simbad"] = (obj[:70] + f" | {len(bib)} refs " + " ".join(bib[:6])).strip()
    for cat, name in CATS.items():
        rows = vizier_rows(cat, ra, de)
        if rows:
            r = rows[0]
            per = next((r[k] for k in r if k.lower() in ("period", "per", "p", "pb", "porb")), "")
            typ = r.get("Type", "")
            out[name] = f"{len(rows)} row(s) {typ} P={per}".strip()
        else:
            out[name] = "none"
    return out


def cutout(tic, sector, ra, de):
    os.makedirs(CACHE, exist_ok=True)
    fn = f"{CACHE}/{tic}_s{sector}.fits"
    from astropy.io import fits
    if not os.path.exists(fn):
        from astroquery.mast import Tesscut
        from astropy.coordinates import SkyCoord
        hl = Tesscut.get_cutouts(coordinates=SkyCoord(ra, de, unit="deg"), size=N, sector=int(sector))
        if not hl:
            raise RuntimeError(f"no TESScut data for sector {sector}")
        hl[0].writeto(fn, overwrite=True)
    return fits.open(fn), fn


def robust_sd(v):
    v = np.asarray(v, float); v = v[np.isfinite(v)]
    return 1.4826 * np.median(np.abs(v - np.median(v))) if len(v) > 20 else np.nan


def pixels(tic, sector, T0, dur_h, depth_ppm, ra, de, own=None, seed=7):
    from astropy.wcs import WCS
    h, fn = cutout(tic, sector, ra, de)
    w = WCS(h[2].header); d = h[1].data
    t = d["TIME"]; f = d["FLUX"].astype(float); q = d["QUALITY"]
    ok = (q == 0) & np.isfinite(t) & np.all(np.isfinite(f.reshape(len(t), -1)), axis=1)
    t, f = t[ok], f[ok]
    if not (t.min() < T0 < t.max()):
        return {"label": "NO-DATA", "why": f"event {T0} outside cutout {t.min():.2f}-{t.max():.2f}"}
    f = f - np.percentile(f.reshape(len(t), -1), 10, axis=1)[:, None, None]
    dt = float(np.median(np.diff(t)))
    win = int(max(1.0, 4 * dur_h / 24) / dt) | 1
    hw = max(0.4 * dur_h / 24, 1.5 * dt)          # in-dip half width (inner 80% of the dip)
    tx, ty = w.all_world2pix(ra, de, 0); tx, ty = float(tx), float(ty)
    inn = np.abs(t - T0) < hw
    if inn.sum() < 2:
        return {"label": "NO-DATA", "why": "fewer than 2 good cadences in the dip"}
    rng = np.random.default_rng(seed)
    R = rng.uniform(t.min() + 0.3, t.max() - 0.3, 600)
    R = R[np.abs(R - T0) > 1.0]
    Rin = [np.abs(t - x) < hw for x in R]
    Rin = [m for m in Rin if m.sum() >= max(2, inn.sum() // 2)][:300]

    def norm(x):
        return x / median_filter(x, win, mode="nearest")

    def dep(xn, m):
        return 1 - np.median(xn[m])

    # every 2 x 2 box: normalised light, event depth, depth at 300 random times (its own noise)
    XN = {}; Z = np.full((N - 1, N - 1), np.nan); PPM = Z.copy(); SD = Z.copy()
    for r0 in range(N - 1):
        for c0 in range(N - 1):
            x = f[:, r0:r0 + 2, c0:c0 + 2].reshape(len(t), -1).sum(1)
            if np.median(x) <= 0:
                continue
            xn = norm(x); XN[r0, c0] = xn
            D = dep(xn, inn); sd = robust_sd([dep(xn, m) for m in Rin])
            PPM[r0, c0] = D * 1e6; SD[r0, c0] = sd * 1e6; Z[r0, c0] = D / sd if sd > 0 else np.nan
    br, bc = np.unravel_index(np.nanargmax(Z), Z.shape)
    tr, tc = int(min(max(round(ty - 0.5), 0), N - 2)), int(min(max(round(tx - 0.5), 0), N - 2))
    dist = math.hypot(br + 0.5 - ty, bc + 0.5 - tx)
    Dt, zt, Db, zb = PPM[tr, tc], Z[tr, tc], PPM[br, bc], Z[br, bc]
    yy, xx = np.mgrid[:N, :N]; ap = np.hypot(yy - ty, xx - tx) < 1.5
    raw = f[:, ap].sum(1); xa = norm(raw)
    Da = dep(xa, inn); sda = robust_sd([dep(xa, m) for m in Rin]); za = Da / sda if sda > 0 else np.nan
    inj = raw.copy(); full = np.abs(t - T0) < dur_h / 48
    inj[full] *= 1 - depth_ppm / 1e6
    Di = dep(norm(inj), inn); zi = Di / sda if sda > 0 else np.nan
    res = dict(file=fn, cad_min=round(dt * 1440, 1), n_in=int(inn.sum()), target_rc=(round(ty, 1), round(tx, 1)),
               target_box=(tr, tc, round(Dt), round(zt, 1)), best_box=(int(br), int(bc), round(Db), round(zb, 1)),
               best_dist_px=round(dist, 2), aperture=(round(Da * 1e6), round(za, 1)), injected=(depth_ppm, round(Di * 1e6), round(zi, 1)))
    # leak control: the star's OWN eclipses show how its light spreads over the boxes.
    # Times: from the ephemeris if given, else the deepest dips on the target box (at least 3x the event, 0.7 d from it).
    xt = XN[tr, tc]; own_t = []
    if own:
        P, E0 = own
        own_t = [E0 + k * P for k in range(-3000, 3000) if t.min() + 0.2 < E0 + k * P < t.max() - 0.2 and abs(E0 + k * P - T0) > 0.7]
    if not own_t:
        thr = max(5000e-6, 3 * max(Dt, 0) / 1e6)
        for i in np.argsort(xt):
            if 1 - xt[i] < thr or len(own_t) >= 8:
                break
            if abs(t[i] - T0) > 0.7 and all(abs(t[i] - e) > 0.5 for e in own_t):
                own_t.append(float(t[i]))
    if own_t:
        m = np.zeros(len(t), bool)
        for e in own_t:
            m |= np.abs(t - e) < hw
        ot, ob = dep(xt, m), dep(XN[br, bc], m)
        ratio = ob / ot if ot > 0 else np.nan
        excess = (Db - Dt * ratio) / SD[br, bc] if np.isfinite(ratio) else np.nan
        res["own_eclipses"] = dict(n=len(own_t), times=[round(e, 3) for e in own_t[:8]], target_ppm=round(ot * 1e6), best_ppm=round(ob * 1e6),
                                   leak_ratio=round(ratio, 3), event_ratio=round(Db / Dt, 2) if Dt > 0 else None, best_excess_z=round(excess, 1))
    else:
        excess = np.nan
        res["own_eclipses"] = "none found (no leak control)"
    # label
    same = dist <= 0.75 or (br, bc) == (tr, tc)
    if zi >= 4 and za < 2 and np.nanmax(Z) < 4:
        lab = "NOT-IN-PIXELS"
    elif same:
        lab = "ON" if max(zt, za) >= 3 else "UNSURE"
    elif np.isfinite(excess):
        if zb >= 4 and excess >= 4:
            lab = "OFF"
        elif max(zt, za) >= 3 and abs(excess) < 3:
            lab = "ON"
        else:
            lab = "UNSURE"
    else:
        lab = "OFF" if (zb >= 4 and zt < 2.5 and dist > 1.5) else ("ON" if max(zt, za) >= 3 and zb < zt + 3 else "UNSURE")
    own = res.get("own_eclipses")
    if lab == "OFF" and isinstance(own, dict) and (ob <= 0 or ot * 1e6 < 5000):
        # Codex 064 (20 Dec 2026): an eclipse footprint whose neighbour loss is not positive, or whose pooled target eclipse is under the
        # 5,000 ppm selection floor, cannot calibrate leakage; OFF on that evidence becomes UNSURE (real TOIs OFF 15 -> 4, plants 40 -> 21,
        # upside-down ON unchanged at 4). Labels stay advisory: a lead is never closed on a pixel label alone.
        lab = "UNSURE"; res["correction"] = "invalid eclipse footprint (Codex 064): nonpositive neighbour loss or shallow pooled control"
    res["label"] = lab
    # neighbours on the cutout
    from astroquery.mast import Catalogs
    from astropy.coordinates import SkyCoord
    try:
        tm = tic_info(tic)[2]
        nb = Catalogs.query_region(SkyCoord(ra, de, unit="deg"), radius=0.04, catalog="TIC")
        nb = nb[(nb["Tmag"] < tm + 4)]; nb.sort("dstArcSec")
        near = []
        for row in nb[:12]:
            x, y = w.all_world2pix(row["ra"], row["dec"], 0)
            near.append((int(row["ID"]), round(float(row["Tmag"]), 2), round(float(row["dstArcSec"]), 1), round(float(y), 1), round(float(x), 1)))
        res["stars_on_cutout(id,Tmag,arcsec,row,col)"] = near
        bnear = [s for s in near if math.hypot(s[3] - (br + 0.5), s[4] - (bc + 0.5)) < 1.2]
        res["stars_at_best_box"] = bnear
    except Exception as e:
        res["neighbours"] = f"query failed: {e}"
    return res


def check(tic, sector, T0, dur_h, depth_ppm, own=None, lit=True):
    ra, de, tm, rad = tic_info(tic)
    out = dict(tic=int(tic), sector=int(sector), T0=T0, dur_h=dur_h, depth_ppm=depth_ppm, Tmag=round(tm, 2),
               rstar=rad, radius_earth_if_on_target=(round(math.sqrt(depth_ppm / 1e6) * rad * 109.08, 1) if np.isfinite(rad) else None))
    if lit:
        try:
            out["literature"] = literature(tic, ra, de)
        except Exception as e:
            out["literature"] = f"FAILED: {e}"
    try:
        out["pixels"] = pixels(tic, sector, T0, dur_h, depth_ppm, ra, de, own)
    except Exception as e:
        out["pixels"] = {"label": "ERROR", "why": str(e)[:200]}
    return out


KNOWN = [  # (tic, sector, T0, dur_h, depth, expected) from the 18 Dec lead checks
    (142425464, 7, 1506.734, 8.0, 3000, "UNSURE"),  # was OFF until Codex 064 (20 Dec 2026): its OFF used an invalid eclipse footprint; closure stands on size (24.5 Re) and a 15,791 ppm box elsewhere
    (144882339, 12, 1641.11, 5.0, 15000, "OFF"),
    (148582552, 7, 1497.505, 3.0, 31036, "ON"),
    (142460505, 7, 1512.713, 8.0, 3769, "NOT-IN-PIXELS"),
]

if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "--test":
        bad = 0
        for tic, s, T0, du, dp, exp in KNOWN:
            r = check(tic, s, T0, du, dp, lit=False); lab = r["pixels"]["label"]
            print("   own:", r["pixels"].get("own_eclipses"))
            print(f"{tic} S{s}: got {lab}, expected {exp}", "OK" if lab == exp else "FAIL", json.dumps(r["pixels"].get("best_box")), r["pixels"].get("target_box"), r["pixels"].get("aperture"), r["pixels"].get("injected"))
            bad += lab != exp
        print("ALL KNOWN ANSWERS PASS" if not bad else f"{bad} FAILED"); sys.exit(1 if bad else 0)
    if a and a[0] == "--csv":
        import csv
        for row in csv.DictReader(open(a[1])):
            r = check(int(row["tic"]), int(row["sector"]), float(row["center"]), float(row["dur_h"]), float(row["depth_ppm"]))
            print(json.dumps(r, default=str), flush=True)
    elif len(a) == 5:
        print(json.dumps(check(int(a[0]), int(a[1]), float(a[2]), float(a[3]), float(a[4])), indent=1, default=str))
    else:
        print(__doc__)
