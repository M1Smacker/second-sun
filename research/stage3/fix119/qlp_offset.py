"""FIX 119 size check (Claude, 14 Dec 2026): eclipse times in QLP v01 vs SPOC/TESS-SPOC of the SAME star and sector, sectors 95 to 104 (95 to 98 = control, unaffected).
Uses our own downloads (t201, fresh, fresh2, fresh3; no design or G1 light). Timing by clockbuild.time_eclipses with the catalogue ephemeris; offset = median(QLP - other) per star-sector."""
import sys, re, glob, pathlib
import numpy as np, pandas as pd
ROOT = pathlib.Path(r"D:\second-sun"); sys.path[:0] = [str(ROOT / "research/stage3/clocks"), str(ROOT / "pipeline")]
import clockbuild as C, detect_v2 as D
eph = pd.concat([pd.read_csv(ROOT / f"data/clocks/{f}/selection.csv")[["tic", "P", "T0", "dur_h"]] for f in ("fresh", "fresh2", "fresh3")]
                + [pd.read_csv(ROOT / "data/t201/clocks_final.csv").rename(columns=str)[["tic", "P", "T0"]].assign(dur_h=np.nan)] if (ROOT / "data/t201/clocks_final.csv").exists() else []).drop_duplicates("tic").set_index("tic")
def sec(n):
    m = re.search(r"[-_]s0*(\d{1,4})[-_]", n); return int(m.group(1)) if m else None
rows = []
for d in ("data/t201/lc", "data/clocks/fresh/lc", "data/clocks/fresh2/lc", "data/clocks/fresh3/lc"):
    for tdir in glob.glob(str(ROOT / d / "*")):
        try:
            tic = int(pathlib.Path(tdir).name)
        except ValueError:
            continue
        if tic not in eph.index:
            continue
        fs = glob.glob(tdir + "/*.fits"); by = {}
        for f in fs:
            s = sec(pathlib.Path(f).name)
            if s and 95 <= s <= 104:
                by.setdefault(s, []).append(f)
        for s, g in by.items():
            q = [f for f in g if "qlp" in f.lower()]; o = [f for f in g if "qlp" not in f.lower()]
            if not q or not o:
                continue
            e = eph.loc[tic]; w = (e.dur_h / 24) if np.isfinite(e.dur_h) else 0.15
            T = {}
            for lab, f in (("q", q[0]), ("o", o[0])):
                try:
                    t, fl = D.load(f)[:2]; ok = np.isfinite(t) & np.isfinite(fl); t, fl = t[ok], fl[ok] / np.nanmedian(fl[ok])
                    r = C._flatten(t, fl) - 1; k = np.isfinite(r)
                    ecl, _ = C.time_eclipses(t[k], r[k], e.P, e.T0, w, max(w / 2, 2 / 24)); T[lab] = {int(x[0]): x[1] for x in ecl}
                except Exception as ex:
                    T[lab] = {}
            common = set(T["q"]) & set(T["o"])
            if common:
                dd = [(T["q"][n] - T["o"][n]) * 1440 for n in common]
                rows.append(dict(tic=tic, sector=s, n=len(common), offset_min=float(np.median(dd)), other=pathlib.Path(o[0]).name[:22]))
r = pd.DataFrame(rows)
print(r.groupby("sector").offset_min.agg(["size", "median", "min", "max"]).round(2).to_string())
r.to_csv(ROOT / "data/fix119_offsets.csv", index=False)
