"""Catalogue rows in full for the open leads (16 Dec 2026): Gaia DR3 EB two-Gaussian model, ATLAS class, WDS pair, Cantat-Gaudin cluster."""
import requests
VIZ="https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"
def rows(cat,ra,de,rs=10):
    r=requests.get(VIZ,params={"-source":cat,"-c":f"{ra} {de:+}","-c.rs":rs,"-out":"**","-out.max":5},timeout=90)
    L=[l for l in r.text.splitlines() if l and not l.startswith("#")]
    i=[k for k,l in enumerate(L) if set(l)<=set("- \t")]
    if not i or len(L)<=i[0]+1: return []
    h=L[i[0]-2].split("\t"); return [dict(zip(h,x.split("\t"))) for x in L[i[0]+1:]]
P={283950549:(233.28445,-54.27150),418306523:(323.80575,77.37098),415400513:(62.89287,8.99778),64705855:(309.50147,40.07800)}
for t in (283950549,418306523):
    for r in rows("I/358/veb",*P[t]): print(t,"GAIA EB",{k:v.strip() for k,v in r.items() if v.strip()})
for r in rows("J/AJ/156/241",*P[415400513]): print("ATLAS",{k:v.strip() for k,v in r.items() if v.strip()})
for r in rows("B/wds/wds",*P[64705855],rs=30): print("WDS",{k:v.strip() for k,v in r.items() if v.strip()})
for r in rows("J/A+A/618/A93/members",*P[64705855]): print("CG2018",{k:v.strip() for k,v in r.items() if v.strip()})
