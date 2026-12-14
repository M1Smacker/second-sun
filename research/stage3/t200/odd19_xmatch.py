"""Block 7: are the triple-like timing stars already known? TIC -> Gaia DR3 (MAST TIC), then Gaia DR3 RUWE and
non-single-star solutions (Gaia archive), and SIMBAD object type and reference count. Metadata only. Private output data/t200/xmatch/."""
import pathlib, pandas as pd, numpy as np
from astroquery.mast import Catalogs
from astroquery.gaia import Gaia
from astroquery.simbad import Simbad
ROOT = pathlib.Path(r"D:\second-sun")
o = pd.read_csv(ROOT / "data/t200/odd19_final_private.csv", index_col=0)
rows = []
for r in o.itertuples():
    tic = Catalogs.query_criteria(catalog="Tic", ID=int(r.tic)).to_pandas().iloc[0]
    gid = tic.get("GAIA"); ra, dec = tic.ra, tic.dec
    row = dict(tic=r.tic, P=r.P, visual=r.visual, ra=round(ra, 5), dec=round(dec, 5), tmag=round(tic.Tmag, 2), gaia=gid, dist_pc=tic.get("d"))
    if pd.notna(gid):
        g = Gaia.launch_job(f"select source_id, ruwe, non_single_star, phot_g_mean_mag from gaiadr3.gaia_source where source_id={int(gid)}").get_results().to_pandas()
        if len(g): row.update(ruwe=round(float(g.ruwe[0]), 2), nss_flag=int(g.non_single_star[0]))
        n = Gaia.launch_job(f"select nss_solution_type, period, eccentricity from gaiadr3.nss_two_body_orbit where source_id={int(gid)}").get_results().to_pandas()
        row["nss_orbit"] = "; ".join(f"{a} P={p:.1f}" for a, p in zip(n.nss_solution_type, n.period)) if len(n) else ""
        a = Gaia.launch_job(f"select nss_solution_type from gaiadr3.nss_acceleration_astro where source_id={int(gid)}").get_results().to_pandas()
        row["nss_accel"] = ";".join(a.nss_solution_type) if len(a) else ""
    try:
        s = Simbad(); s.add_votable_fields("otype", "nbref") if hasattr(s, "add_votable_fields") else None
        q = s.query_object(f"TIC {int(r.tic)}")
        if q is not None and len(q):
            q = q.to_pandas(); row.update(simbad=str(q.iloc[0].get("main_id", q.iloc[0].get("MAIN_ID", ""))), otype=str(q.iloc[0].get("otype", q.iloc[0].get("OTYPE", ""))), nbref=q.iloc[0].get("nbref", q.iloc[0].get("NB_REF", "")))
    except Exception as e:
        row["simbad"] = "ERR " + repr(e)[:60]
    rows.append(row); print(r.Index + 1, row.get("visual"), row.get("ruwe"), row.get("nss_orbit"), row.get("nss_accel"), row.get("otype"), row.get("nbref"), flush=True)
pd.DataFrame(rows).to_csv(ROOT / "data/t200/xmatch/odd19_xmatch.csv", index=False)
