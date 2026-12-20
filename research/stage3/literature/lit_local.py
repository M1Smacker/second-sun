"""Offline literature check against the local store E:\\second-sun-data\\literature (Claude, 20 Dec 2026). Usage: python lit_local.py <tic> [<tic> ...]
Uses the newest copy of each catalogue; says which catalogues were missing so a gap is never read as 'nothing known'. The web is still needed to READ papers."""
import sys, glob, pathlib, pandas as pd
ROOT = pathlib.Path(r"E:\second-sun-data\literature")
def newest(pat):
    fs = sorted(glob.glob(str(ROOT / pat))); fs = [f for f in fs if "TRUNCATED" not in f]
    return fs[-1] if fs else None
def load(pat, **kw):
    f = newest(pat); return (pd.read_csv(f, comment="#", low_memory=False, **kw), f) if f else (None, None)
toi, ftoi = load("toi_*/toi.csv"); ctoi, fctoi = load("ctoi_*/ctoi.csv"); ps, fps = load("pscomppars_*/pscomppars.csv")
eb, feb = load("tess_ebs_*/public_prsa.csv")
snap = newest("snapshot_*"); sim = pd.read_csv(pathlib.Path(snap) / "simbad.csv") if snap and (pathlib.Path(snap) / "simbad.csv").exists() else None
refs = pd.read_csv(pathlib.Path(snap) / "refs.csv") if snap and (pathlib.Path(snap) / "refs.csv").exists() else None
viz = pd.read_csv(pathlib.Path(snap) / "vizier.csv") if snap and (pathlib.Path(snap) / "vizier.csv").exists() else None
print("store:", {k: (pathlib.Path(v).parent.name if v else "MISSING") for k, v in dict(toi=ftoi, ctoi=fctoi, archive=fps, tess_ebs=feb, snapshot=snap).items()})
for t in map(int, sys.argv[1:]):
    print(f"== TIC {t}")
    def col(df, names): return next((c for c in names if df is not None and c in df.columns), None)
    for name, df, c in (("TOI", toi, col(toi, ["TIC ID", "tic_id"])), ("CTOI", ctoi, col(ctoi, ["TIC ID", "tic_id"])), ("TESS EB", eb, col(eb, ["tess_id"]))):
        if df is None or c is None: print(f"  {name}: catalogue MISSING"); continue
        m = df[pd.to_numeric(df[c], errors="coerce") == t]; print(f"  {name}: {len(m)} match" + ("" if not len(m) else f" -> {m.iloc[0].to_dict() if name != 'TESS EB' else m[['period','morph_coeff','prim_depth_pf','sec_depth_pf']].iloc[0].to_dict()}"))
    if ps is not None:
        m = ps[ps["tic_id"].astype(str).str.replace("TIC ", "") == str(t)] if "tic_id" in ps else ps.iloc[0:0]
        print(f"  Exoplanet Archive: {len(m)} planet(s)" + ("" if not len(m) else f" {list(m.pl_name)}"))
    if sim is None: print("  SIMBAD/VizieR snapshot: MISSING (CDS was down; snapshot builder waits for it)")
    else:
        s = sim[sim.tic == t].sort_values("sep"); print(f"  SIMBAD within 60\": {len(s)} objects; within 10\": {list(s[s.sep <= 10][['main_id','otype','nbref']].itertuples(index=False, name=None))}")
        if refs is not None and len(s): r = refs[refs.oid.isin(s[s.sep <= 10].oid)]; print(f"  papers naming objects within 10\": {len(r)}", list(r.sort_values('year').bibcode)[-8:])
        if viz is not None: v = viz[viz.tic == t]; print(f"  VizieR catalogues within 30\": {len(v)}", list(v.catalogue)[:15])
