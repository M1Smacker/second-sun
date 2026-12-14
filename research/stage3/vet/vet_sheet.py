"""General first-key vet sheet (T202 wiring), Claude 14 Dec 2026. NEVER for fence A (G1) or fence B light: refuses those stars.
Input CSV: tic, folder (data subfolder holding the star's FITS files), sector, center (BTJD), dur_h, sign (+1 dip, -1 bump).
Per event: box depth and SNR in every product/column of that sector, quality bits in the box, and the clean-flux line
(QLP SYS_RM_FLUX depth kept, sectors 56 on, via qlpflag/cleanflux.py; advisory only, never removes an event).
Output: <out>.csv. Usage: python vet_sheet.py events.csv out_prefix"""
import sys, glob, re, pathlib
import numpy as np, pandas as pd
from astropy.io import fits
ROOT = pathlib.Path(r"D:\second-sun"); sys.path.insert(0, str(ROOT / "research/stage3/qlpflag"))
from cleanflux import depth_kept


def fenced():
    t = pd.read_csv(ROOT / "targets/r1_targets.csv", comment="#")
    bad = set(t[t.list == "g1"].tic) | set(t[(t.design_seen == 0) & t.list.isin(["g2", "g3"])].tic) | {1883519478}
    g1 = ROOT / "targets/g1_targets.csv"
    if g1.exists():
        bad |= set(pd.read_csv(g1, comment="#").tic)
    return bad


def sector_of(n):
    m = re.search(r"-s0*(\d{1,4})-", n) or re.search(r"_s0*(\d{1,4})[-_]", n)
    return int(m.group(1)) if m else -1


def box(t, f, c, dur_d, sign):
    ok = np.isfinite(t) & np.isfinite(f); t, f = t[ok], f[ok]
    if sign < 0:
        f = 2 * np.nanmedian(f) - f
    inb = np.abs(t - c) <= dur_d / 2; near = (np.abs(t - c) > dur_d) & (np.abs(t - c) < 1.5)
    if inb.sum() < 2 or near.sum() < 10:
        return np.nan, np.nan
    a, b = np.polyfit(t[near] - c, f[near], 1); r = f / (b + a * (t - c)) - 1
    sd = 1.4826 * np.median(np.abs(r[near] - np.median(r[near]))); dep = -np.mean(r[inb])
    return dep * 1e6, dep / (sd / np.sqrt(inb.sum()))


def main(inp, out):
    E = pd.read_csv(inp); bad = fenced(); rows = []
    for e in E.itertuples():
        if int(e.tic) in bad:
            raise SystemExit(f"REFUSED: TIC {e.tic} is fenced (G1 / fence B / fenced star)")
        info = dict(tic=e.tic, sector=e.sector, center=e.center, dur_h=e.dur_h, sign=e.sign)
        for p in sorted(glob.glob(str(ROOT / "data" / e.folder / str(e.tic) / "**" / "*.fits"), recursive=True)):
            if sector_of(pathlib.Path(p).name) != int(e.sector):
                continue
            prod = "QLP" if "qlp" in p else ("TESS-SPOC" if "tess-spoc" in p else "SPOC")
            with fits.open(p) as h:
                d = h[1].data; t = np.asarray(d["TIME"], float); q = np.asarray(d["QUALITY"], int) if "QUALITY" in d.names else np.zeros(len(t), int)
                deps = {}
                for col in ("PDCSAP_FLUX", "SAP_FLUX", "KSPSAP_FLUX", "DET_FLUX", "SYS_RM_FLUX"):
                    if col in d.names:
                        dep, sn = box(t[q == 0], np.asarray(d[col], float)[q == 0], e.center, e.dur_h / 24, e.sign); deps[col] = dep
                        info[f"{prod}:{col}"] = f"{dep:.0f}ppm snr{sn:.1f}" if np.isfinite(dep) else "n/a"
                det = deps.get("DET_FLUX", deps.get("KSPSAP_FLUX", deps.get("PDCSAP_FLUX"))); raw = deps.get("SAP_FLUX")
                if det is not None and raw is not None and np.isfinite(det) and np.isfinite(raw) and raw > 0:
                    info[f"{prod}:detrended_kept"] = round(det / raw, 2)   # advisory: detrending also shrinks long REAL transits (KSPSAP/DET study, qlpflag RESULT)
                inb = np.abs(t - e.center) <= e.dur_h / 48
                info[f"{prod}:qbits_in_box"] = int(np.bitwise_or.reduce(q[inb])) if inb.any() else -1
            if prod == "QLP":
                fr, note = depth_kept(p, e.center, e.dur_h, e.sign)
                info["clean_flux_kept"] = None if not np.isfinite(fr) else round(fr, 2); info["clean_flux_line"] = note
        rows.append(info)
    D = pd.DataFrame(rows); D.to_csv(f"{out}.csv", index=False); print(D.T.to_string())


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
