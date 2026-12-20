"""Literature-first check for a lead (Claude, 20 Dec 2026): TIC position (MAST), SIMBAD objects within 30" with bibcode counts, VizieR catalogue hits within 30" (all catalogues; EB / variable / binary ones printed first).
Usage: python lead_lit.py <tic> [<tic> ...]"""
import sys, warnings; warnings.filterwarnings("ignore")
from astroquery.mast import Catalogs
from astroquery.simbad import Simbad
from astroquery.vizier import Vizier
import astropy.units as u
from astropy.coordinates import SkyCoord
import os, pyvo
TAP = pyvo.dal.TAPService("https://" + os.environ.get("SIMBAD_SERVER", "simbad.cds.unistra.fr") + "/simbad/sim-tap")
V = Vizier(row_limit=5, columns=["*"])
if os.environ.get("VIZIER_SERVER"): V.VIZIER_SERVER = os.environ["VIZIER_SERVER"]
for t in sys.argv[1:]:
    r = Catalogs.query_criteria(catalog="Tic", ID=int(t))[0]
    c = SkyCoord(float(r["ra"]), float(r["dec"]), unit="deg")
    print(f"== TIC {t}: RA {c.ra.deg:.5f} Dec {c.dec.deg:.5f} Tmag {float(r['Tmag']):.2f} Teff {r['Teff']} R* {r['rad']} dist {r['d']} pc")
    try:
        q = f"SELECT main_id, otype, nbref, sp_type, ra, dec FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {c.ra.deg}, {c.dec.deg}, {30/3600})) = 1"
        s = TAP.search(q).to_table()
        if len(s) == 0: print("  SIMBAD: nothing within 30\"")
        for x in s:
            sep = SkyCoord(float(x["ra"]), float(x["dec"]), unit="deg").separation(c).arcsec
            print(f"  SIMBAD: {x['main_id']} | type {x['otype']} | refs {x['nbref']} | sp {x['sp_type']} | {sep:.1f}\"")
    except Exception as e: print("  SIMBAD error:", str(e)[:120])
    try:
        res = V.query_region(c, radius=30 * u.arcsec)
        keys = list(res.keys())
        hot = [k for k in keys if any(w in (res[k].meta.get("description", "") + k).lower() for w in ("eclips", "binar", "variab", " eb", "vsx", "toi", "planet", "transit"))]
        print(f"  VizieR: {len(keys)} catalogues; variable/binary/planet-related: {len(hot)}")
        for k in hot: print("   ", k, "|", res[k].meta.get("description", "")[:90], "| rows", len(res[k]))
    except Exception as e: print("  VizieR error:", str(e)[:120])
