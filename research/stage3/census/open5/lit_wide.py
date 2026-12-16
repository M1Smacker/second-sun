"""Wider literature check for open leads (Claude, 16 Dec 2026, 11:15 pm): SIMBAD cone 15 arcsec (any id, refs), VizieR cone 15 arcsec on
EB/variable catalogues beyond lit_check, ExoFOP TOI list membership, Gaia DR3 neighbours within 42 arcsec (2 TESS pixels) with G mag."""
import sys, io, requests, pandas as pd
SIM="https://simbad.harvard.edu/simbad/sim-tap/sync"; VIZ="https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"
CATS={"J/A+A/652/A120":"IJspeert 2021 OBA EBs","J/ApJ/912/123":"Justesen 2021 TESS EBs","II/366/catalog":"ASAS-SN variables",
 "J/ApJS/249/18":"ZTF periodic var (Chen 2020)","J/AJ/156/241":"ATLAS variables","J/AJ/171/29":"Kostov 2026 TGV","J/ApJS/258/16":"Prsa 2022 TESS EBs",
 "I/358/veb":"Gaia DR3 EBs","B/vsx/vsx":"VSX","J/MNRAS/?":None}
import time
def tap(q):
    err=None
    for w in (0,10,30):
        for host in (SIM,"https://simbad.cds.unistra.fr/simbad/sim-tap/sync","https://simbad.u-strasbg.fr/simbad/sim-tap/sync"):
            time.sleep(w)
            try:
                r=requests.get(host,params=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",QUERY=q),timeout=90); r.raise_for_status(); return pd.read_csv(io.StringIO(r.text))
            except Exception as e: err=e
    raise err
def viz(cat,ra,de,rs=15,out="*"):
    r=requests.get(VIZ,params={"-source":cat,"-c":f"{ra} {de:+}","-c.rs":rs,"-out.max":50,"-out":out,"-sort":"_r","-out.add":"_r"},timeout=90); r.raise_for_status()
    L=[l for l in r.text.splitlines() if l and not l.startswith("#")]
    i=[k for k,l in enumerate(L) if set(l)<=set("- \t")]
    if not i: return pd.DataFrame()
    h=L[i[0]-2].split("\t"); return pd.DataFrame([x.split("\t") for x in L[i[0]+1:]],columns=h) if len(L)>i[0]+1 else pd.DataFrame()
from astroquery.mast import Catalogs
toi=pd.read_csv("https://exofop.ipac.caltech.edu/tess/download_toi.php?sort=toi&output=csv",usecols=["TIC ID","TOI","TFOPWG Disposition"])
for tic in map(int,sys.argv[1:]):
    t=Catalogs.query_criteria(catalog="Tic",ID=tic); ra,de=float(t["ra"][0]),float(t["dec"][0])
    print(f"\n=== TIC {tic}  ra {ra:.5f} dec {de:+.5f}  Tmag {float(t['Tmag'][0]):.2f}  Teff {t['Teff'][0]}  R {t['rad'][0]}  contratio {t['contratio'][0]}")
    try: s=tap(f"select oid,main_id,otype,nbref,DISTANCE(POINT('ICRS',ra,dec),POINT('ICRS',{ra},{de}))*3600 as d from basic where CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{de},15/3600.))=1")
    except Exception as e: s=pd.DataFrame(columns=["nbref"]); print("SIMBAD INCOMPLETE",type(e).__name__)
    print("SIMBAD cone15:", s.to_dict("records") if len(s) else "none")
    for _,r in s[s.nbref>0].iterrows():
        try:
            rr=tap(f"select r.bibcode,r.title from ref r join has_ref h on h.oidbibref=r.oidbib where h.oidref={int(r.oid)}")
            for x in rr.itertuples(): print("   REF", x.bibcode, str(x.title)[:110])
        except Exception as e: print("   REF lookup INCOMPLETE", type(e).__name__)
    for c,n in CATS.items():
        if not n: continue
        try: d=viz(c,ra,de); print(f"{n}: {len(d)}", d.iloc[:,:9].to_dict('records')[:3] if len(d) else "")
        except Exception as e: print(n,"ERROR",type(e).__name__)
    print("TOI:", toi[toi["TIC ID"]==tic].to_dict("records") or "none")
    g=viz("I/355/gaiadr3",ra,de,rs=42,out="Source,Gmag,RPmag,RUWE,Plx,VarFlag")
    print("Gaia DR3 within 42\":"); print(g.to_string(index=False) if len(g) else "none")
