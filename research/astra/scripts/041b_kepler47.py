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
OUT = ROOT / 'data/astra/041b'
PAPER = ROOT / 'data/papers_rs061_2026-12-03/src/orosz_ms.tex'
G = 0.01720209895 ** 2
# Legacy score padding only. 041b explicitly supersedes the 0.05 d gate.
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
    from datetime import datetime, timezone, timedelta
    OUT.mkdir(parents=True, exist_ok=True)
    started = datetime.now(timezone.utc)
    progress = dict(status='running', started_utc=started.isoformat(),
                    expected_finish_utc=(started+timedelta(minutes=5)).isoformat())
    (OUT/'progress.json').write_text(json.dumps(progress), encoding='utf-8')
    print('ROOT', ROOT, 'OUTPUT', OUT, flush=True)
    try:
        rows, paper = inputs()
        events, energy = run(rows, 6935, 0.025)
        historical = score(events, paper, 'z+')
        assert all(v['reference'] == v['unique'] for v in historical['counts'].values())
        # Explicit first-key decision in 041b, not a silent reinterpretation of 041.
        assert historical['counts']['b']['max_d'] < 0.021
        assert historical['counts']['c']['max_d'] < 0.209
        trends = {}
        for p in 'bdc':
            rr = [r for r in historical['rows'] if r['planet'] == p]
            t = np.array([r['btjd'] for r in rr]); y = np.array([r['residual_d'] for r in rr])
            last = float(max(t)); x = (t-last)/365.25
            slope, intercept = np.polyfit(x, y, 1)
            scatter = float(max(abs(y-(intercept+slope*x))))
            trends[p] = dict(n=len(rr), last_btjd=last, first_btjd=float(min(t)),
                             slope_d_per_year=float(slope), intercept_last_d=float(intercept),
                             max_detrended_abs_d=scatter, historical_max_abs_d=float(max(abs(y))),
                             first_residual_d=float(y[0]), last_residual_d=float(y[-1]))
        forecast = [e for e in events if e['los']=='z+' and 4589 <= e['btjd'] <= 4900]
        for e in forecast:
            tr = trends[e['planet']]
            predicted = tr['intercept_last_d']+tr['slope_d_per_year']*(e['btjd']-tr['last_btjd'])/365.25
            # Descriptive engineering envelope, NOT a confidence bound.
            e['model_margin_d'] = max(tr['historical_max_abs_d'], abs(predicted)+tr['max_detrended_abs_d'])
        old = json.loads((ROOT/'data/astra/041/kepler47_fine.json').read_text(encoding='utf-8'))
        oldbest = min(old['scores'], key=lambda s:s['max_d'])
        delta = max(abs(a['model_btjd']-b['model_btjd']) for a,b in zip(historical['rows'],oldbest['rows']))
        assert delta < 1e-6
        result = dict(method='Newtonian IAS15, no GR or LTT, z+ observer', end_btjd=4900,
                      paper_sha256=hashlib.sha256(PAPER.read_bytes()).hexdigest(),
                      script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                      historical=historical, trends=trends, forecast=forecast,
                      energy_relative_error=energy, historical_reproduction_max_d=delta)
        (OUT/'kepler47.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
        progress['status']='complete'
        print(json.dumps(dict(events=len(forecast), trends=trends, energy_error=energy)), flush=True)
    except Exception:
        progress['status']='failed'
        raise
    finally:
        progress['finished_utc']=datetime.now(timezone.utc).isoformat()
        (OUT/'progress.json').write_text(json.dumps(progress, indent=2), encoding='utf-8')


if __name__ == '__main__':
    main()


