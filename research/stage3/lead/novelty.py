"""Novelty gate for a lead star (Claude, 15 Dec 2026; lesson from TIC 286779918 / Donnie 061). Read-only public lookups by star id only.
# DRAFT, NOT WORKING YET (15 Dec 4:44 am): CDS SIMBAD/VizieR unreachable from this PC tonight; mirror override did not take; catalogue ids J/ApJS/279/50 and J/MNRAS/521/3405 typed from memory, UNVERIFIED. Fails safe (INCOMPLETE).
Usage: python novelty.py TIC. Prints per source: status (hit / none / error) and what was found. A lead is not modelled until every source is hit or none."""
import sys, warnings; warnings.filterwarnings("ignore")
from astroquery.simbad import Simbad
from astroquery.vizier import Vizier, conf as VC; VC.server = "vizier.cfa.harvard.edu"
from astroquery.simbad import conf as SC; SC.server = "simbad.harvard.edu"
tic = sys.argv[1]; out = []
try:
    S = Simbad(); S.add_votable_fields("otype", "ids")
    r = S.query_object(f"TIC {tic}")
    if r is None or len(r) == 0: out.append(("SIMBAD", "none", ""))
    else:
        main = r[0]["main_id"] if "main_id" in r.colnames else r[0][0]
        refs = Simbad.query_tap(f"SELECT b.bibcode, b.title FROM ref AS b JOIN has_ref h ON h.oidbibref=b.oidbib JOIN ident i ON i.oidref=h.oidref WHERE i.id='TIC {tic}'")
        out.append(("SIMBAD", "hit", f"{main} | otype {r[0]['otype']} | {len(refs)} papers: " + "; ".join(f"{x['bibcode']} {str(x['title'])[:70]}" for x in refs[:8])))
except Exception as e: out.append(("SIMBAD", "error", repr(e)[:120]))
for cat, name in (("J/AJ/171/29", "TGV quadruple candidates, Kostov+2026"), ("J/ApJS/279/50", "TESS 10k EBs"), ("J/MNRAS/521/3405", "TESS EB triples/quads")):
    try:
        v = Vizier(columns=["**"], row_limit=5).query_constraints(catalog=cat, TIC=tic)
        out.append((name, "hit" if len(v) else "none", " | ".join(str(dict(t[0])) [:200] for t in v)))
    except Exception as e: out.append((name, "error", repr(e)[:120]))
for s, st, d in out: print(f"{st.upper():5} {s}: {d}")
print("GATE:", "INCOMPLETE (a source errored; do not model yet)" if any(o[1] == "error" for o in out) else ("KNOWN HOST: read each paper for the event time before modelling" if any(o[1] == "hit" for o in out) else "CLEAR"))
