"""Label one event from a SPOC target pixel file. Usage: python run_label.py TPF.fits CENTER_BTJD DUR_H
Target position from the TPF WCS at RA_OBJ, DEC_OBJ; neighbours from the TIC (astroquery) within 60 arcsec."""
import sys, json, pathlib
import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import pixel_label as L


def load_tpf(path):
    with fits.open(path, memmap=False) as h:
        d = h[1].data
        t = np.asarray(d["TIME"], float); f = np.asarray(d["FLUX"], float); q = np.asarray(d["QUALITY"])
        ra, dec = h[0].header["RA_OBJ"], h[0].header["DEC_OBJ"]
        w = WCS(h[2].header)
        tic = h[0].header.get("TICID")
    ok = (q == 0) & np.isfinite(t)
    x, y = w.all_world2pix(ra, dec, 0)
    return t[ok], f[ok], (float(x), float(y)), (ra, dec), tic, w


def neighbours(ra, dec, w, radius=60):
    try:
        from astroquery.mast import Catalogs
        tab = Catalogs.query_region(f"{ra} {dec}", radius=radius / 3600, catalog="TIC")
        out = []
        for r in tab:
            x, y = w.all_world2pix(float(r["ra"]), float(r["dec"]), 0)
            out.append(dict(tic=int(r["ID"]), tmag=float(r["Tmag"]), sep_arcsec=round(float(r["dstArcSec"]), 1), xy=(round(float(x), 2), round(float(y), 2))))
        return sorted(out, key=lambda z: z["sep_arcsec"])
    except Exception as e:
        return [dict(error=str(e))]


if __name__ == "__main__":
    path, cen, dur_h = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
    t, f, xy, (ra, dec), tic, w = load_tpf(path)
    r = L.label(t, f, cen, dur_h / 24, xy)
    nb = neighbours(ra, dec, w)
    if "diff_xy" in r and nb and "error" not in nb[0]:
        dx, dy = r["diff_xy"]
        for n in nb:
            n["dist_to_dip_px"] = round(float(np.hypot(n["xy"][0] - dx, n["xy"][1] - dy)), 2)
        r["nearest_to_dip"] = sorted(nb, key=lambda n: n["dist_to_dip_px"])[:3]
    r["tic"] = tic
    print(json.dumps(r, indent=1, default=str))
