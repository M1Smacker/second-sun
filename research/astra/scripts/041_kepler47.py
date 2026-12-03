"""Independent table-driven Newtonian transit check. No pipeline imports.
Run with the project venv and -B. All machine output is private under 041.
"""
import os
os.environ['NUMBA_NUM_THREADS'] = '2'
import json
import hashlib
from pathlib import Path
import re
import argparse
import numpy as np
import rebound
from scipy.optimize import brentq

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'data/astra/041'
PAPER = ROOT / 'data/papers_rs061_2026-12-03/src/orosz_ms.tex'
G = 0.01720209895 ** 2
# Acceptance fixed before integration: every historical row within 0.05 d,
# unique matching and equal counts over the table's per-planet coverage.
LIMIT = 0.05

def inputs():
    text = PAPER.read_text(encoding='utf-8')
    cart = text.split(r'\label{cartcoords}')[1].split(r'\enddata')[0]
    rows = []
    for line in cart.splitlines():
        if '&' in line and 'E$' in line:
            vals = [float(re.sub(r'[^0-9eE+.-]', '', x)) for x in line.split('&')[1:]]
            rows.append(vals)
    assert np.shape(rows) == (7, 5)
    future = text.split(r'\label{tabfuture}')[1].split(r'\enddata')[0]
    records = []; planet = None
    for line in future.splitlines():
        for label, p in [('Inner Planet', 'b'), ('Middle Planet', 'd'), ('Outer Planet', 'c')]:
            if label in line: planet = p
        m = re.match(r'\$(\d+\.\d+)\\pm\s*(\d+\.\d+)\$', line)
        if m:
            assert planet
            records.append(dict(planet=planet, btjd=float(m[1])-2000, sigma_d=float(m[2])))
    assert len(records) > 80
    return np.array(rows), records

def run(rows, end, dt):
    sim = rebound.Simulation(); sim.G = G; sim.integrator = 'ias15'
    for m, x, y, z, vx, vy, vz in rows.T:
        sim.add(m=m, x=x, y=y, z=z, vx=vx, vy=vy, vz=vz)
    radii = [0.936*0.00465047, 0.338*0.00465047]
    rp = [radii[0]/33.51, radii[0]/14.55, radii[0]/21.97]
    def geometry(s, k, star):
        a, b = s.particles[k+2], s.particles[star]
        dx, dy = a.x-b.x, a.y-b.y
        return dx*(a.vx-b.vx)+dy*(a.vy-b.vy), dx*dx+dy*dy, a.z-b.z
    events=[]; old = [[geometry(sim,k,s)[0] for s in (0,1)] for k in range(3)]
    energy = sim.energy()
    for t in np.arange(dt, end+dt/2, dt):
        before=sim.copy(); sim.integrate(min(t,end))
        for k in range(3):
            for star in (0,1):
                cur=geometry(sim,k,star)[0]
                if old[k][star] < 0 <= cur:
                    def f(x):
                        q=before.copy(); q.integrate(x)
                        return geometry(q,k,star)[0]
                    tc=brentq(f,before.t,sim.t,xtol=1e-10)
                    q=before.copy(); q.integrate(tc)
                    _, sep2, dz=geometry(q,k,star)
                    if sep2 < (radii[star]+rp[k])**2:
                        events.append(dict(btjd=tc-2035, planet='bdc'[k], star='AB'[star],
                                           los='z+' if dz>0 else 'z-', impact=np.sqrt(sep2)/radii[star]))
                old[k][star]=cur
    return events, abs(sim.energy()/energy-1)

def score(events, paper, los):
    diffs=[]; matched=[]; counts={}
    for p in 'bdc':
        ref=[r for r in paper if r['planet']==p]
        obs=[e for e in events if e['planet']==p and e['star']=='A' and e['los']==los]
        ix=[]
        for r in ref:
            j=min(range(len(obs)),key=lambda j:abs(obs[j]['btjd']-r['btjd']))
            ix.append(j); d=obs[j]['btjd']-r['btjd']; diffs.append(abs(d))
            matched.append(dict(**r, model_btjd=obs[j]['btjd'], residual_d=d))
        n=sum(ref[0]['btjd']-LIMIT <= e['btjd'] <= ref[-1]['btjd']+LIMIT for e in obs)
        counts[p]=dict(reference=len(ref), model=n, unique=len(set(ix)),
                       median_d=float(np.median([abs(r['residual_d']) for r in matched if r['planet']==p])),
                       max_d=max(abs(r['residual_d']) for r in matched if r['planet']==p))
    return dict(los=los, median_d=float(np.median(diffs)),max_d=max(diffs),counts=counts,rows=matched)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--historical-fine',action='store_true')
    args=parser.parse_args()
    OUT.mkdir(parents=True,exist_ok=True)
    print('ROOT',ROOT,'OUTPUT',OUT,flush=True)
    rows,paper=inputs()
    # Historical check ends at 2026 table coverage; no forecast on a failed gate.
    hist,energy=run(rows,max(r['btjd'] for r in paper)+2035+1,0.025 if args.historical_fine else 0.05)
    scores=[score(hist,paper,los) for los in ['z+','z-']]
    best=min(scores,key=lambda x:x['max_d'])
    passed=best['max_d']<LIMIT and all(c['reference']==c['model']==c['unique'] for c in best['counts'].values())
    result=dict(paper_sha256=hashlib.sha256(PAPER.read_bytes()).hexdigest(),
                method='Newtonian IAS15, projected separation minimum, finite radii, no LTT or GR',
                limit_d=LIMIT, gate_pass=passed,energy_relative_error=energy,scores=scores)
    if passed and not args.historical_fine:
        forecast,energy2=run(rows,6935,0.025)
        result['forecast']=[e for e in forecast if e['los']==best['los'] and 4590<=e['btjd']<=4900]
        fine=score(forecast,paper,best['los'])
        result['fine_score']=fine
        result['convergence_max_d']=max(abs(a['model_btjd']-b['model_btjd']) for a,b in zip(best['rows'],fine['rows']))
        result['energy_relative_error_fine']=energy2
    dest='kepler47_fine.json' if args.historical_fine else 'kepler47.json'
    (OUT/dest).write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k not in ['scores','fine_score','forecast']}),flush=True)
    print(json.dumps({k:v for k,v in best.items() if k!='rows'}),flush=True)

if __name__=='__main__': main()
