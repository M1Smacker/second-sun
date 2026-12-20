"""FIX 149 effect (Claude, 20 Dec 2026): L22 flags (dp_f >= 0.5, dp_z >= 3) on the Census 2 tier-1 events (l22_study_sym_PRIVATE.csv rows),
computed by the real pinned_p16 and pinned_p17 deep_rep_fields on the same light. Usage: fix149_effect.py <pinned dir> -> CSV."""
import os, sys, glob, runpy, importlib
os.environ.setdefault("SS_SET", "c_census101"); os.environ.setdefault("VESPER_OPTS", "c6,p1")
pin = sys.argv[1]; sys.path.insert(0, pin); os.chdir(pin)
import pandas as pd, stage2_search as S2
A = pd.read_csv(r"D:\second-sun\data\census\l22_study_sym_PRIVATE.csv"); rows = []
for tic, g in A.groupby("tic"):
    b = int(g.b.iloc[0]); fs = sorted(glob.glob(rf"D:\second-sun\data\census\b{b}\lc\{tic}\*.fits"))
    dl = S2.deep_light(fs) if fs else None
    for r in g.itertuples():
        q = S2.deep_rep_fields(dl, tic, dict(center=r.center, depth_ppm=r.depth), r.kind)
        f, z = q["dp_f"], q["dp_z"]; rows.append(dict(tic=tic, kind=r.kind, center=r.center, dp_f=f, dp_z=z, flag=bool(f is not None and z is not None and f == f and z == z and f >= .5 and z >= 3)))
    print(tic, flush=True)
out = pd.DataFrame(rows); out.to_csv(rf"D:\second-sun\data\census\fix149_effect_{os.path.basename(pin)}_PRIVATE.csv", index=False)
for k in ("real", "flip"): print(os.path.basename(pin), k, int(out[out.kind == k].flag.sum()), "of", int((out.kind == k).sum()))
