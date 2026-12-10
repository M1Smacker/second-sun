"""Claude's first-key vet of Petrova's 16 G1 leads (G1-AMENDMENT-2026-12-10 section 3). Per lead: every product file of that star-sector,
depth and SNR of a box at the event (local linear baseline +-1.5 d outside the box), quality bits inside the box, binary phase (Kepler bjd0
minus 57000 = BTJD), the same phase in every other sector (fold), and a picture. Outputs ONLY under data/g1_leads/ (private)."""
import re, glob, pathlib, warnings
import numpy as np, pandas as pd
from astropy.io import fits
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
warnings.filterwarnings("ignore")
ROOT = pathlib.Path(r"D:\second-sun"); OUT = ROOT / "data" / "g1_leads"
L = pd.read_csv(OUT / "g1_petrova_leads_PRIVATE.csv")
G = pd.read_csv(ROOT / "targets" / "g1_targets.csv", comment="#").drop_duplicates("tic").set_index("tic")

def sector_of(name):
    m = re.search(r"-s0*(\d{1,4})-", name) or re.search(r"_s0*(\d{1,4})[-_]", name)
    return int(m.group(1)) if m else -1

def read(p):
    with fits.open(p) as h:
        d = h[1].data; cols = d.columns.names
        t = np.asarray(d["TIME"], float); q = np.asarray(d["QUALITY"], int) if "QUALITY" in cols else np.zeros(len(t), int)
        out = {}
        for c in ("PDCSAP_FLUX", "SAP_FLUX", "KSPSAP_FLUX", "DET_FLUX"):
            if c in cols:
                f = np.asarray(d[c], float); out[c] = f
        return t, q, out

def box(t, f, c, dur_d):
    ok = np.isfinite(t) & np.isfinite(f)
    t, f = t[ok], f[ok]
    inb = np.abs(t - c) <= dur_d / 2
    near = (np.abs(t - c) > dur_d) & (np.abs(t - c) < 1.5)
    if inb.sum() < 2 or near.sum() < 10: return np.nan, np.nan, int(inb.sum())
    a, b = np.polyfit(t[near] - c, f[near], 1); base = b + a * (t - c)
    r = f / base - 1; sd = 1.4826 * np.median(np.abs(r[near] - np.median(r[near])))
    dep = -np.mean(r[inb]); return dep * 1e6, dep / (sd / np.sqrt(inb.sum())), int(inb.sum())

rows = []
for i, r in L.iterrows():
    tic, sec, c, dur = int(r.tic), int(r.sector), float(r.center), float(r.dur_h) / 24
    files = [p for p in glob.glob(str(ROOT / "data" / "g1" / str(tic) / "*.fits"))]
    P = float(G.loc[tic, "p_bin_d"]); T0 = float(G.loc[tic, "bjd0"]) - 57000
    ph = ((c - T0) / P) % 1
    fig, axes = plt.subplots(1, 2, figsize=(13, 3.6))
    info = dict(i=i, tic=tic, kic=int(G.loc[tic, "kic"]), sector=sec, center=c, dur_h=r.dur_h, snr=r.snr, product=r["product"], P=round(P, 4), phase=round(ph, 4), tmag=G.loc[tic, "tmag"])
    allt, allf = [], []
    for p in sorted(files):
        s = sector_of(pathlib.Path(p).name)
        try: t, q, fl = read(p)
        except Exception: continue
        prod = "QLP" if "qlp" in p else ("TESS-SPOC" if "tess-spoc" in p else "SPOC")
        main = fl.get("PDCSAP_FLUX", fl.get("KSPSAP_FLUX", fl.get("SAP_FLUX")))
        good = (q == 0) & np.isfinite(main)
        if good.sum() > 50:
            allt.append(t[good]); allf.append(main[good] / np.nanmedian(main[good]))
        if s != sec: continue
        for col, f in fl.items():
            dep, sn, n = box(t[q == 0], f[q == 0], c, dur)
            dep_all, sn_all, _ = box(t, f, c, dur)
            inb = np.abs(t - c) <= dur / 2
            qbits = int(np.bitwise_or.reduce(q[inb])) if inb.any() else -1
            info[f"{prod}:{col}"] = f"{dep:.0f}ppm snr{sn:.1f} n{n} q{qbits}" if np.isfinite(dep) else f"n{n} q{qbits} (no clean)"
            if col in ("PDCSAP_FLUX", "KSPSAP_FLUX", "SAP_FLUX"):
                w = np.abs(t - c) < 2.5
                fn = f / np.nanmedian(f[w]); axes[0].plot(t[w], fn[w] + 0.0 * ("SAP" == col), ".", ms=2, label=f"{prod} {col}")
    axes[0].axvspan(c - dur / 2, c + dur / 2, color="r", alpha=0.15); axes[0].legend(fontsize=6); axes[0].set_title(f"#{i} TIC {tic} S{sec} SNR {r.snr:.1f} dur {r.dur_h} h, P {P:.3f} d, phase {ph:.3f}", fontsize=8)
    if allt:
        T = np.concatenate(allt); F = np.concatenate(allf); x = ((T - T0) / P) % 1
        axes[1].plot(x, F, ",", color="k", alpha=0.4); axes[1].axvline(ph, color="r", alpha=0.5)
        lo, hi = np.nanpercentile(F, [0.5, 99.9]); axes[1].set_ylim(lo - 0.002, hi + 0.002); axes[1].set_title("all sectors folded at the binary period (red = this dip)", fontsize=8)
        # repeat check: median flux at this phase (+-half duration in phase) in other sectors
        w = np.abs(((x - ph + 0.5) % 1) - 0.5) < (dur / 2) / P
        other = ~np.isin(np.round(T), np.round(allt[0][:0]))
        info["fold_n_at_phase"] = int(w.sum()); info["fold_depth_ppm"] = round((1 - np.median(F[w])) * 1e6) if w.sum() > 5 else None
    fig.tight_layout(); fig.savefig(OUT / f"vet_{i:02d}.png", dpi=80); plt.close(fig)
    rows.append(info)
D = pd.DataFrame(rows); D.to_csv(OUT / "vet_measures_PRIVATE.csv", index=False)
pd.set_option("display.width", 400); pd.set_option("display.max_colwidth", 40)
print(D.T.to_string())
