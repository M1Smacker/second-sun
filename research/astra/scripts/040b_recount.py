"""040b: independently recount authorized spent fresh outcomes, no pipeline imports.

Run with the project Python and -B. No new injection draws, no raw light.
040's choosing recount is reused without changing its historical implementation.
"""
import contextlib
import importlib.util
import json
import math
from pathlib import Path

SPEC = importlib.util.spec_from_file_location('recount040', Path(__file__).with_name('040_recount.py'))
H = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(H)
np = H.np
OUT = H.ROOT / 'data/astra/040b'
TEMPLATES = {
    'c3': 'data/opus-x11/out/x11f-planets-{c}-V0.json',
    'x1base': 'data/astra/fable-f4/x1-planets-{c}-V0.json',
    'x1': 'data/astra/fable-f4/x1m-planets-{c}-V2.json',
    'd2base': 'data/astra/033/scored/fresh_new-{c}-B.json',
    'd2': 'data/astra/033/scored/fresh_new-{c}-D2.json',
}
ALLOWED = {v.format(c=c) for v in TEMPLATES.values() for c in ('g2', 'g3')}


def load(relative, design):
    if relative not in ALLOWED:
        raise ValueError('Outside exact spent-outcome allowlist')
    doc = json.loads(H.read_bytes(relative))
    assert not doc['identity_mismatches']
    rows = {}
    for row in doc['rows']:
        key = row['campaign'], row['trial']
        assert (row['campaign'], row['star']) in design and key not in rows
        rows[key] = row
    return rows, doc['configs']


def matching(a, b):
    return all(a[k] == b[k] for k in ('campaign', 'tic', 'sector', 'kind')) and abs(a['center']-b['center']) <= .1 + max(a['dur_h'], b['dur_h']) / 48


def metric(draws, columns, radii):
    for rows, _ in columns:
        H.paired(draws, rows)
    keys = sorted(k for k, r in draws.items() if (k[0], r['star']) not in radii or r['depth_ppm'] <= 1e6 * min(1., (.2009 / radii[k[0], r['star']]) ** 2))
    hosts = sorted({(k[0], draws[k]['star']) for k in keys})
    index = {s:i for i,s in enumerate(hosts)}
    den = np.zeros((len(hosts), 5), int)
    hits = np.zeros((len(hosts), 5, 2, len(columns)), int)
    for k in keys:
        r = draws[k]
        h, b = index[k[0], r['star']], r['bin']
        den[h,b] += 1
        for j,(rows,col) in enumerate(columns):
            hits[h,b,:,j] += [rows[k][arm][col] for arm in ('real','flip')]
    point = (hits.sum(0) / den.sum(0)[:,None,None]).mean(0) * 100
    rng = np.random.default_rng(40)  # uncertainty resampling only, never planet generation
    weights = rng.multinomial(len(hosts), np.full(len(hosts),1/len(hosts)), size=5000)
    bd = weights @ den
    assert (bd > 0).all()
    boot = ((weights @ hits.reshape(len(hosts),-1)).reshape(-1,5,2,len(columns)) / bd[:,:,None,None]).mean(1) * 100
    return dict(n=len(keys), observed=len(draws), hosts=len(hosts), n_by_bin=den.sum(0).tolist(),
                hits_by_bin=hits.sum(0).tolist(), P=point[0].tolist(), P95=H.interval(boot[:,0]),
                gain=float(point[0,1]-point[0,0]), gain95=H.interval(boot[:,0,1]-boot[:,0,0]),
                flipP=point[1].tolist(), flipP95=H.interval(boot[:,1]),
                flipgain=float(point[1,1]-point[1,0]), flipgain95=H.interval(boot[:,1,1]-boot[:,1,0]))


def main():
    OUT.mkdir(exist_ok=True)
    print('ROOT:', H.ROOT, 'OUTPUT:', OUT, flush=True)
    H.OUT = OUT
    with (OUT/'choosing-recount.log').open('w', encoding='utf-8') as log, contextlib.redirect_stdout(log):
        H.main()
    choosing = json.loads((OUT/'recount.json').read_text(encoding='utf-8'))
    design = {(r['list'],int(r['tic'])) for r in H.csv_rows('targets/r1_targets.csv') if r['list'] in ('g2','g3') and r['design_seen']=='1'}
    radii = {}
    for r in H.csv_rows('targets/host_radii_g2_g3.csv'):
        key = r['set'], int(r['tic'])
        if key not in design:
            continue
        try:
            radius = float(r['radius_rsun'])
        except ValueError:
            continue
        if math.isfinite(radius) and radius>0:
            radii[key] = radius
    docs, configs = {}, {}
    for name,template in TEMPLATES.items():
        docs[name] = {}
        for c in ('g2','g3'):
            rows,conf = load(template.format(c=c), design)
            if name in configs:
                assert configs[name] == conf
            configs[name] = conf
            assert not docs[name].keys() & rows.keys()
            docs[name].update(rows)
    draws = {'old':{},'d2':{}}
    for c in ('g2','g3'):
        paths = sorted((H.ROOT/'data/astra/fable-fresh').glob(f'planet-*-*-*-{c}/results.jsonl'))
        assert paths
        records = [json.loads(line) for path in paths for line in H.read_bytes(path.relative_to(H.ROOT).as_posix()).decode('utf-8').splitlines() if line.strip()]
        d2 = json.loads(H.read_bytes(f'data/astra/033/records/fresh_new-{c}.json'))
        for name,rows in [('old',records),('d2',d2)]:
            for r in rows:
                assert r['campaign']==c and (c,r['star']) in design
                if r['observed']:
                    key = c,r['trial']
                    assert key not in draws[name]
                    draws[name][key] = r
    H.paired(docs['c3'],docs['x1base'])
    assert all(all(r[arm][0]==docs['x1base'][k][arm][0] for arm in ('real','flip')) for k,r in docs['c3'].items())
    fresh = {
        'c3': metric(draws['old'], [(docs['c3'],0),(docs['c3'],configs['c3'].index('B+C96*C3'))],radii),
        'x1': metric(draws['old'], [(docs['x1base'],0),(docs['x1'],configs['x1'].index('B+C96*R2'))],radii),
        'd2': metric(draws['d2'], [(docs['d2base'],0),(docs['d2'],0)],radii),
    }
    # Standardize new-event counting for ALL candidates to 033's fixed definition.
    source_columns = [('baseline',0),('c3',33),('x1',29),('d2',1)]
    backgrounds, cfg = {}, {}
    for name,_ in source_columns:
        backgrounds[name] = []
        for c in ('g2','g3'):
            d = H.saved(H.SOURCES[name].format(c=c))
            backgrounds[name].extend(d['background'])
            cfg[name] = d['configs']
    source_columns = [('baseline',0),('c3',cfg['c3'].index('B+C96*C3')),('x1',cfg['x1'].index('B+C96*R2')),('d2',1)]
    reference = [e for e in backgrounds['baseline'] if e['options'][0]]
    host_index = {s:i for i,s in enumerate(sorted(design))}
    rng = np.random.default_rng(40)
    w = rng.multinomial(len(design),np.full(len(design),1/len(design)),size=5000)
    alarms = {}
    for name,col in source_columns:
        h = np.zeros((len(design),4),int)
        for e in backgrounds[name]:
            assert (e['campaign'],e['tic']) in design
            if e['options'][col]:
                i,a = host_index[e['campaign'],e['tic']], 0 if e['kind']=='real' else 1
                h[i,a] += 1
                h[i,a+2] += not any(matching(e,b) for b in reference)
        counts,boot = h.sum(0), w@h
        alarms[name] = dict(counts=counts.tolist(),range95=H.interval(boot),excess=float(counts[2]-2.3*counts[3]),excess95=H.interval(boot[:,2]-2.3*boot[:,3]),match_includes_product=False)
    checks = dict(choosing['reproduction_checks'])
    for name,expected,n in [('c3',1.56,941),('x1',3.94,941),('d2',2.78,971)]:
        checks[name+'_fresh'] = abs(fresh[name]['gain']-expected)<=.2 and fresh[name]['n']==n
    # A product-only difference must match, whereas an arm or distant-time mutation must not.
    toy = dict(campaign='synthetic',tic=0,sector=0,kind='real',product='a',center=0.,dur_h=2.)
    assert matching(toy,dict(toy,product='b'))
    assert not matching(toy,dict(toy,kind='flip')) and not matching(toy,dict(toy,center=1.))
    try:
        load('data/not-allowlisted.json',design)
    except ValueError:
        pass
    else:
        raise AssertionError('Allowlist failed')
    result = dict(fresh=fresh,choosing=choosing['planet_rows'],alarms=alarms,checks=checks,
                  brief_gate_passed=all(checks.values()),source_sha256=H.PROVENANCE,
                  scope='Saved outcome recount only. No fresh outcomes may select new rules.',
                  tests=choosing['tests']+['product-independent matching and arm/time mutations','exact spent-outcome allowlist rejection'])
    (OUT/'recount-040b.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k!='source_sha256'},indent=2))
    assert all(checks.values()), '040b step 1 reproduction gate failed: stop and report'


if __name__=='__main__':
    main()
