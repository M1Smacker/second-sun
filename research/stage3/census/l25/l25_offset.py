"""L25 study (Claude, 20 Dec 2026, 6:50 am): a period-free own-eclipse test. Hand checks keep closing alarms that sit a fixed time before or after
a deep eclipse in two or more cycles (TIC 338683208: 14.1 d before the deep eclipse three times; 150465032, 148294643, 98415611 on 19 Dec).
Rule under test: take the star's deep dips (L22 _deep_times on all sectors). For the deep dip T_j nearest the event (within 60 d), predict
T_i + (event - T_j) for every other deep dip T_i; median light in +-0.8 x half of 4 h around each prediction more than 1 d from the event.
Flag if at least 2 predictions have data, the combined depth >= 0.5 x event depth and z >= 3. Upside-down arm uses 2 - y, real deep-dip times
(a star property, as L22). Census 2 tier-1 of batches 101-152 from data/census/l22_study_sym_PRIVATE.csv. Writes data/census/l25_offset_PRIVATE.csv."""
import os, sys, glob, numpy as np, pandas as pd
sys.path.insert(0, r"D:\second-sun\research\stage3\census_runner\pinned_p16"); os.environ.setdefault("SS_SET", "c_census101"); os.environ.setdefault("VESPER_OPTS", "c6,p1")
import stage2_search as S2
A = pd.read_csv(r"D:\second-sun\data\census\l22_study_sym_PRIVATE.csv"); rows = []; DL = {}
for r in A.itertuples():
    if r.tic not in DL:
        p = sorted(glob.glob(rf"D:\second-sun\data\census\b{r.b}\lc\{r.tic}\*.fits")); dl = S2.deep_light(p) if p else None
        DL[r.tic] = (dl, S2._deep_times(*dl)[0] if dl is not None else [])
    dl, T = DL[r.tic]; res = dict(b=r.b, tic=r.tic, kind=r.kind, center=r.center, depth=r.depth, l22=r.caught, n=0, f=np.nan, z=np.nan, flag=False)
    if dl is not None and len(T) >= 2:
        t, y, s = dl; yy = 2 - y if r.kind == "flip" else y; T = np.array(T)
        j = int(np.argmin(np.abs(T - r.center)))
        if abs(T[j] - r.center) <= 60 and abs(T[j] - r.center) > 0.3:
            off = r.center - T[j]; hw = 4.0 / 2 / 24; vals = []; far = np.abs(t - r.center) > 1.0
            sd = 1.4826 * np.median(np.abs(yy - np.median(yy)))
            for i, Ti in enumerate(T):
                if i == j: continue
                m = far & (np.abs(t - (Ti + off)) < 0.8 * hw)
                if m.sum() >= 3: vals.append((np.median(yy[m]), m.sum()))
            if len(vals) >= 2:
                d = 1 - np.mean([v for v, _ in vals]); err = sd * 1.25 * np.sqrt(sum(1.0 / k for _, k in vals)) / len(vals)   # FIX 147
                f = d / (abs(r.depth) / 1e6); z = d / err if err > 0 else np.nan
                res.update(n=len(vals), f=f, z=z, flag=bool(f >= 0.5 and z >= 3))
    rows.append(res)
D = pd.DataFrame(rows); D.to_csv(r"D:\second-sun\data\census\l25_offset_PRIVATE.csv", index=False)
for k in ("real", "flip"):
    d = D[D.kind == k]; print(f"L25 {k}: {len(d)} tier-1; testable {int((d.n >= 2).sum())}; flagged {int(d.flag.sum())}; flagged and not L22 {int((d.flag & ~d.l22).sum())}")
print("EXIT 0")
