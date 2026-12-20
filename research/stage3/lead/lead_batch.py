r"""One-command lead check for a hunt (Claude, 20 Dec 2026, 3:30 am). For every real tier-1 event in the given leads CSVs:
  literature: SIMBAD (optional, short timeout; CDS is degraded since Dec 2026), ADS full text through the API (TIC, Gaia DR3, 2MASS ids;
              positive control 'TIC 260128333' must return papers), Harvard VizieR (VSX, Gaia DR3 EB, Prsa 2022, Kostov TGV), ExoFOP TOI/CTOI lists;
  pixels:     lead_pix.pixels (on target or not, with injection and own-eclipse leak control);
  clock:      Petrova 1.6 deep-dip period (pinned_p16 functions) and the event's phase at it; whether L22 / L11 already flag it.
Usage: .venv\Scripts\python.exe -I -B research\stage3\lead\lead_batch.py OUT.jsonl leads_c_census153_PRIVATE.csv [more csv ...]
Writes one JSON line per event and prints a one-line verdict hint per event. A hint is NOT a verdict: every lead still gets read by Claude."""
import sys, os, json, glob, math, urllib.request, urllib.parse
import numpy as np, pandas as pd
sys.path[:0] = [os.path.dirname(__file__), r"D:\second-sun\research\stage3\census_runner\pinned_p16"]
import lead_pix as LP

TOI_DIR = r"D:\second-sun\data\exofop_toi_20261219"


def ads(ids):
    key = os.environ.get("ADS_DEV_KEY")
    if not key:
        return "no ADS key in environment"
    def q(s):
        u = "https://api.adsabs.harvard.edu/v1/search/query?" + urllib.parse.urlencode({"q": s, "fl": "bibcode,title", "rows": 20})
        r = urllib.request.Request(u, headers={"Authorization": "Bearer " + key})
        return json.load(urllib.request.urlopen(r, timeout=40))["response"]
    if not getattr(ads, "ok", False):
        if q('full:"TIC 260128333"')["numFound"] < 1:
            raise RuntimeError("ADS positive control failed")
        ads.ok = True
    hits = {}
    for i in ids:
        if i:
            r = q(f'full:"{i}" OR abs:"{i}"')
            if r["numFound"]:
                hits[i] = [d["bibcode"] for d in r["docs"]][:8]
    return hits or "no papers"


def toi_hit(tic):
    out = []
    for f in glob.glob(os.path.join(TOI_DIR, "*.csv")):
        try:
            d = pd.read_csv(f, comment="#", low_memory=False)
        except Exception:
            continue
        col = next((c for c in d.columns if c.lower() in ("tic id", "tic", "tic_id", "ticid")), None)
        if col is not None and (d[col].astype(str).str.replace(r"\.0$", "", regex=True) == str(tic)).any():
            out.append(os.path.basename(f))
    return out or "none"


def simbad(tic):
    try:
        s = LP.http(f"https://simbad.cfa.harvard.edu/simbad/sim-id?Ident=TIC+{tic}&output.format=ASCII&list.bibsel=on", timeout=15)
        obj = next((l for l in s.splitlines() if l.startswith("Object")), "")
        bib = [l.strip() for l in s.splitlines() if len(l.strip()) == 19 and l.strip()[:4].isdigit()]
        return "not found" if "Identifier not found" in s else (obj[:70] + f" | {len(bib)} refs " + " ".join(bib[:6]))
    except Exception as e:
        return f"SIMBAD unavailable ({type(e).__name__}); recheck later"


def ids_of(tic):
    from astroquery.mast import Catalogs
    r = Catalogs.query_criteria(catalog="TIC", ID=int(tic))[0]
    g = r["GAIA"]; m = r["TWOMASS"]
    return [f"TIC {tic}", str(g) if g is not None and str(g) not in ("--", "") else None, str(m) if m is not None and str(m) not in ("--", "") else None]


def clock(b, tic, center):
    import stage2_search as S2
    paths = sorted(glob.glob(rf"D:\second-sun\data\census\b{b}\lc\{tic}\*.fits"))
    dl = S2.deep_light(paths) if paths else None
    if dl is None:
        return {"P": None}
    r = S2.deep_rep_fields(dl, tic, dict(center=center, depth_ppm=1000), "real")
    T, P = S2._DPL.get(tic, ([], None))
    return {"P": P, "phase": (round(((center - T[0]) / P) % 1, 4) if P else None), "deep_dips": [round(x, 2) for x in T][:8]}


def main():
    out, files = sys.argv[1], sys.argv[2:]
    rows = []
    for f in files:
        b = int("".join(ch for ch in os.path.basename(f).split("census")[1] if ch.isdigit())[:3])
        d = pd.read_csv(f)
        d = d[d.tier.astype(str).isin(["1A", "1L", "1B"])].assign(batch=b)
        rows.append(d)
    E = pd.concat(rows) if rows else pd.DataFrame()
    print(f"{len(E)} real tier-1 events on {E.tic.nunique() if len(E) else 0} stars")
    with open(out, "w", encoding="utf-8") as fh:
        for _, r in E.iterrows():
            rec = dict(batch=int(r.batch), tic=int(r.tic), sector=int(r.sector), center=float(r.center), dur_h=float(r.dur_h), depth_ppm=float(r.depth_ppm),
                       snr=float(r.snr), deep_p=bool(r.get("deep_p", False)) if "deep_p" in r else None)
            try:
                ra, de, tm, rad = LP.tic_info(r.tic)
                rec.update(Tmag=round(tm, 2), rstar=rad, radius_earth=(round(math.sqrt(abs(r.depth_ppm) / 1e6) * rad * 109.08, 1) if np.isfinite(rad) else None))
                rec["simbad"] = simbad(r.tic)
                try: rec["ads"] = ads(ids_of(r.tic))
                except Exception as e: rec["ads"] = f"FAILED {e}"
                rec["toi"] = toi_hit(r.tic)
                try: rec["vizier"] = {n: (lambda rows: f"{len(rows)} row(s) {rows[0].get('Type', '')}" if rows else "none")(LP.vizier_rows(c, ra, de)) for c, n in LP.CATS.items()}
                except Exception as e: rec["vizier"] = f"FAILED {e}"
                try: rec["pixels"] = LP.pixels(r.tic, r.sector, r.center, r.dur_h, abs(r.depth_ppm), ra, de)
                except Exception as e: rec["pixels"] = {"label": "ERROR", "why": str(e)[:150]}
                try: rec["clock"] = clock(int(r.batch), int(r.tic), float(r.center))
                except Exception as e: rec["clock"] = {"error": str(e)[:150]}
            except Exception as e:
                rec["error"] = str(e)[:200]
            fh.write(json.dumps(rec, default=str) + "\n"); fh.flush()
            px = rec.get("pixels", {}).get("label") if isinstance(rec.get("pixels"), dict) else None
            print(f"b{rec['batch']} TIC {rec['tic']} S{rec['sector']} {rec['center']:.3f} {rec['depth_ppm']:.0f} ppm Re {rec.get('radius_earth')} | pixels {px} | ads {'papers' if isinstance(rec.get('ads'), dict) else rec.get('ads')} | toi {rec.get('toi')} | P {rec.get('clock', {}).get('P')}", flush=True)


if __name__ == "__main__":
    main()
