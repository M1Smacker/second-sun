"""Literature-first check by star id (Claude, 15 Dec 2026, 1:35 pm; replaces the draft novelty.py, which could not reach CDS).
Plain HTTP to the Harvard mirrors (CDS main hosts give 404 from this PC). Per TIC: SIMBAD main id, object type, reference count and titles;
VizieR cone (10 arcsec) on EB / multiple / variable catalogues. Any source error -> INCOMPLETE (the lead waits). Usage: lit_check.py <csv with tic column> <out csv>"""
import sys, io, requests, pandas as pd
SIM = "https://simbad.harvard.edu/simbad/sim-tap/sync"; VIZ = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"
CATS = {"J/AJ/171/29": "Kostov 2026 TGV quadruples", "J/ApJS/258/16": "Prsa 2022 TESS EBs", "I/358/veb": "Gaia DR3 EBs", "B/vsx/vsx": "VSX variables", "I/357/tbosb2": "Gaia DR3 SB2"}
def tap(q):
    r = requests.get(SIM, params=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=q), timeout=60); r.raise_for_status(); return pd.read_csv(io.StringIO(r.text))
def viz(cat, ra, de):
    r = requests.get(VIZ, params={"-source": cat, "-c": f"{ra} {de:+}", "-c.rs": 10, "-out.max": 5, "-out": "*"}, timeout=60); r.raise_for_status()
    rows = [l for l in r.text.splitlines() if l and not l.startswith("#")]
    return max(0, len(rows) - 3) if any(set(l) <= set("- \t") for l in rows) else 0   # header, units, dashes, then data
tics = pd.read_csv(sys.argv[1]).tic.drop_duplicates().astype(int); out = []
for tic in tics:
    rec = dict(tic=tic, status="ok")
    try:
        b = tap(f"select main_id, otype, nbref, ra, dec from basic join ident on oid=oidref where id='TIC {tic}'")
        if len(b) == 0:
            rec.update(simbad="not in SIMBAD"); ra = de = None
        else:
            r0 = b.iloc[0]; ra, de = r0.ra, r0.dec; rec.update(simbad=r0.main_id, otype=r0.otype, nbref=int(r0.nbref))
            if r0.nbref > 0:
                t = tap(f"select r.bibcode, r.title from ref r join has_ref h on h.oidbibref=r.oidbib join ident i on i.oidref=h.oidref where i.id='TIC {tic}'")
                rec["titles"] = " || ".join(f"{x.bibcode}: {str(x.title)[:90]}" for x in t.itertuples())
        if ra is None:
            mast = requests.get("https://exo.mast.stsci.edu/api/v0.1/exoplanets/identifiers/", params={"tic": tic}, timeout=30)
            rec["note"] = "no SIMBAD position; VizieR cone skipped"; rec["status"] = "INCOMPLETE"
        else:
            for c, name in CATS.items():
                rec[name] = viz(c, ra, de)
    except Exception as e:
        rec["status"] = f"INCOMPLETE ({type(e).__name__})"
    out.append(rec); print(rec.get("tic"), rec.get("status"), rec.get("simbad"), rec.get("otype"), rec.get("nbref"), {k: rec.get(k) for k in CATS.values()}, flush=True)
pd.DataFrame(out).to_csv(sys.argv[2], index=False)
