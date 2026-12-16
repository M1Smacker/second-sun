"""Match survivor events against published ephemerides (Claude, 15 Dec 2026, 1:45 pm; literature-first step 2).
Sources: NASA Exoplanet Archive TOI table (by TIC) and KOI cumulative table (KIC from SIMBAD ids); Kepler EB catalogue Kirk+2016 (J/AJ/151/68, primary,
BJD0 checked for BJD-2400000 vs BKJD); TESS EB catalogue Prsa+2022 (J/ApJS/258/16, primary and pf secondary phase); Kostov+2026 (J/AJ/171/29, listed eclipse
times, period from them is NOT inferred). A match = event centre within max(1.5 h, 0.6 x duration) of a predicted transit/eclipse. Times in BTJD.
Usage: ephem_match.py <survivors csv> <out csv>"""
import sys, io, time, requests, numpy as np, pandas as pd
def get(url, params):   # FIX 139 (16 Dec 2026): retry server timeouts (SIMBAD 504 crashed the whole Census triage on b132, b133, b137-139)
    for wait in (0, 15, 45):
        time.sleep(wait)
        try:
            r = requests.get(url, params=params, timeout=90); r.raise_for_status(); return r
        except requests.RequestException as e: err = e
    raise err
SIM = "https://simbad.harvard.edu/simbad/sim-tap/sync"; VIZ = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"; EA = "https://exoplanetarchive.ipac.caltech.edu/TAP/sync"
def csv(url, **p): r = get(url, p); return pd.read_csv(io.StringIO(r.text))
def viz(cat, ra, de, rs=10, extra=None):
    q = {"-source": cat, "-out": "*", "-out.max": 50, **({"-c": f"{ra} {de:+}", "-c.rs": rs} if ra is not None else {}), **(extra or {})}
    r = get(VIZ, q)
    L = [l for l in r.text.splitlines() if l and not l.startswith("#")]
    if len(L) < 4: return pd.DataFrame()
    return pd.DataFrame([x.split("\t") for x in L[3:]], columns=L[0].split("\t"))
def near(c, T0, P, tol):
    if not (np.isfinite(T0) and np.isfinite(P) and P > 0): return None
    n = np.round((c - T0) / P); d = (c - (T0 + n * P)) * 24
    return d if abs(d) <= tol * 24 else None
S = pd.read_csv(sys.argv[1]); out = []
def one(tic, g):
    preds = []   # (label, T0_btjd, P)
    b = csv(SIM, REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=f"select ra, dec, oid from basic join ident on oid=oidref where id='TIC {tic}'")
    if len(b):
        ra, de, oid = b.iloc[0]; oid = int(oid)   # FIX 141 (17 Dec 2026): iloc upcast oid to float ('oidref=3418586.0'), SIMBAD answered 503, every SIMBAD-known star went INCOMPLETE
        ids = csv(SIM, REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=f"select id from ident where oidref={oid}").id.tolist()
    else:
        from astroquery.mast import Catalogs
        tt = Catalogs.query_criteria(catalog="Tic", ID=int(tic)); ra, de = float(tt["ra"][0]), float(tt["dec"][0]); ids = [f"KIC {tt['KIC'][0]}"] if str(tt["KIC"][0]).isdigit() else []
    kic = [i.split()[-1] for i in ids if i.startswith("KIC ")]
    t = csv(EA, query=f"select toi,tfopwg_disp,pl_orbper,pl_tranmid from toi where tid={tic}", format="csv")
    preds += [(f"TOI {r.toi} {r.tfopwg_disp}", r.pl_tranmid - 2457000, r.pl_orbper) for r in t.itertuples()]
    if kic:
        k = csv(EA, query=f"select kepoi_name,koi_disposition,koi_period,koi_time0bk from cumulative where kepid={int(kic[0])}", format="csv")
        preds += [(f"{r.kepoi_name} {r.koi_disposition}", r.koi_time0bk - 2167, r.koi_period) for r in k.itertuples()]
    for cat, tcol, pcol, lab in (("J/AJ/151/68", "BJD0", "Per", "KeplerEB"), ("J/ApJS/258/16", "BJD0", "Per", "TESS-EB")):
        v = viz(cat, ra, de)
        for r in v.itertuples():
            try: T0, P = float(getattr(r, tcol) or "nan"), float(getattr(r, pcol) or "nan")
            except ValueError: continue   # repeated header row of a multi-table answer
            T0 = T0 - 57000 if T0 > 50000 else (T0 - 2167 if T0 < 1400 and lab == "KeplerEB" else T0)
            preds.append((f"{lab} primary", T0, P))
            if lab == "TESS-EB":
                try: preds.append((f"{lab} secondary", T0 + float(r._asdict().get("Phis_pf") or r._asdict().get("Phis-pf") or "nan") * P, P))
                except Exception: pass
    # FIX 140 (17 Dec 2026; was mislabelled 'FIX 113' in the lessons register, L12): the old cone on J/AJ/171/29 hit only table2 (Necl, no times),
    # so Kostov's binary-B eclipses never matched (TIC 466310009: 7 false survivors). Read table2 ephemerides of BOTH binaries, and table B1 times by TIC.
    def fnum(x):
        try: return float(str(x).strip())
        except ValueError: return np.nan
    k2 = viz("J/AJ/171/29/table2", ra, de, extra={"-out": "TIC,PerA,T0A1,T0A2,PerB,T0B1,T0B2"})
    for r in k2.itertuples():
        PA, PB = fnum(r.PerA), fnum(r.PerB)
        if not np.isfinite(PA): continue   # repeated header row
        preds += [("Kostov2026 A primary", fnum(r.T0A1), PA), ("Kostov2026 A secondary", fnum(r.T0A2), PA), ("Kostov2026 B primary", fnum(r.T0B1), PB), ("Kostov2026 B secondary", fnum(r.T0B2), PB)]
    kv = viz("J/AJ/171/29/tableb1", None, None, extra={"TIC": str(int(tic)), "-out": "TIC,Bin,Time"})
    ktimes = [fnum(x) for x in kv.get("Time", pd.Series(dtype=str))]; ktimes = [x for x in ktimes if np.isfinite(x)]
    for r in g.itertuples():
        tol = max(1.5, 0.6 * r.dur) / 24; hit = []
        for lab, T0, P in preds:
            d = near(r.center, T0, P, tol)
            if d is not None: hit.append(f"{lab} ({d:+.1f} h)")
        for kt in ktimes:
            if abs(kt - r.center) <= tol: hit.append(f"Kostov2026 listed eclipse ({(r.center-kt)*24:+.1f} h)")
        out.append(dict(tic=tic, center=r.center, depth=r.depth, dur=r.dur, product=r.product, n_ephem=len(preds) + (1 if ktimes else 0),
                        ephems="; ".join(f"{l} P={P:.4f}" for l, T0, P in preds)[:300] + (f"; Kostov2026 {len(ktimes)} listed eclipses" if ktimes else ""), match="; ".join(hit) or "NO MATCH"))
for tic, g in S.groupby("tic"):
    try: one(tic, g)
    except Exception as e:   # a lookup that still fails is INCOMPLETE, never NO MATCH (and never crashes the batch)
        out[:] = [o for o in out if o["tic"] != tic]
        for r in g.itertuples(): out.append(dict(tic=tic, center=r.center, depth=r.depth, dur=r.dur, product=r.product, n_ephem=0, ephems="", match=f"INCOMPLETE lookup ({type(e).__name__})"))
    print(tic, [o["match"] for o in out if o["tic"] == tic], flush=True)
pd.DataFrame(out).to_csv(sys.argv[2], index=False)
