"""Independent choosing-only recount for brief 040. No pipeline imports.

Run: D:/second-sun/.venv/Scripts/python.exe -B research/astra/scripts/040_recount.py
Reads saved outcome flags, independently joins original injection journals and
host radii, and estimates whole-star uncertainty. This is NOT a raw-light rerun.
Fresh draws are deliberately absent from the input allowlist.
"""
import csv
import hashlib
import json
import math
import os
from pathlib import Path

os.environ['NUMBA_NUM_THREADS'] = '2'
os.environ['OPENBLAS_NUM_THREADS'] = '2'
import numpy as np

ROOT = Path(r'D:/second-sun-astra')
OUT = ROOT / 'data/astra/040'
SOURCES = {
    'baseline': 'data/astra/027/baseline-planets-{c}-V0.json',
    'c3': 'data/opus-x11/out/x11-planets-{c}-V0.json',
    'x1': 'data/astra/fable-f4/x10-planets-{c}-V2.json',
    'd2': 'data/astra/033/scored/choosing-{c}-6-background.json',
    'd2_base': 'data/astra/033/scored/choosing-{c}-7-background.json',
}
ALLOWED = {v.format(c=c) for v in SOURCES.values() for c in ('g2', 'g3')}
PROVENANCE = {}


def read_bytes(relative):
    path = ROOT / relative
    content = path.read_bytes()
    PROVENANCE[relative] = hashlib.sha256(content).hexdigest()
    return content


def saved(relative):
    if relative not in ALLOWED:
        raise ValueError('Not an allowlisted choosing-bench outcome file')
    return json.loads(read_bytes(relative))


def csv_rows(relative):
    lines = read_bytes(relative).decode('utf-8-sig').splitlines()
    return list(csv.DictReader(line for line in lines if not line.startswith('#')))


def paired(reference, candidate):
    assert reference.keys() == candidate.keys(), 'Trial keys differ'
    assert all((r['star'], r['bin']) == (candidate[k]['star'], candidate[k]['bin'])
               for k, r in reference.items()), 'Paired star or bin differs'


def rate(values, bins):
    return np.mean([np.mean(values[bins == b], axis=0) for b in range(5)], axis=0) * 100


def interval(values):
    return np.quantile(values, [.025, .975], axis=0).tolist()


def selftest():
    # Unequal bin sizes must not change the equal-bin estimand.
    b = np.array([0, 0, 1, 2, 3, 4])
    y = np.array([1, 1, 0, 0, 0, 0])
    assert rate(y, b) == 20 and y.mean() * 100 != 20
    ref = {('g2', 0): dict(star=1, bin=0)}
    try:
        paired(ref, {('g2', 0): dict(star=2, bin=0)})
    except AssertionError:
        pass
    else:
        raise AssertionError('Mismatched-host mutation escaped')
    try:
        saved('data/astra/033/scored/fresh_new-g2-D2.json')
    except ValueError:
        pass
    else:
        raise AssertionError('Fresh-file mutation escaped')
    assert interval(np.zeros(100)) == [0., 0.]
    return ['unequal-bin weighting', 'paired-host mutation rejected',
            'fresh-path mutation rejected before access', 'zero-change interval']


def main():
    print('ROOT:', ROOT, 'OUTPUT:', OUT, flush=True)
    tests = selftest()
    design = {(r['list'], int(r['tic'])) for r in csv_rows('targets/r1_targets.csv')
              if r['list'] in ('g2', 'g3') and r['design_seen'] == '1'}
    assert len(design) == 704
    radii = {}
    for row in csv_rows('targets/host_radii_g2_g3.csv'):
        key = row['set'], int(row['tic'])
        if key not in design:
            continue
        try:
            radius = float(row['radius_rsun'])
        except ValueError:
            continue
        if math.isfinite(radius) and radius > 0:
            radii[key] = radius
    draws = {}
    for campaign in ('g2', 'g3'):
        paths = sorted((ROOT / 'data/astra/006').glob(f'planet-*-*-*-{campaign}/results.jsonl'))
        assert paths
        for path in paths:
            for line in read_bytes(path.relative_to(ROOT).as_posix()).decode('utf-8').splitlines():
                if not line.strip():
                    continue
                row = json.loads(line)
                assert row['campaign'] == campaign
                assert (campaign, row['star']) in design
                if row['observed']:
                    key = campaign, row['trial']
                    assert key not in draws
                    draws[key] = row
    outcomes, backgrounds, configs = {}, {}, {}
    for name, template in SOURCES.items():
        rows, events = {}, []
        for campaign in ('g2', 'g3'):
            doc = saved(template.format(c=campaign))
            assert not doc['identity_mismatches']
            if name in configs:
                assert configs[name] == doc['configs']
            configs[name] = doc['configs']
            for row in doc['rows']:
                assert row['campaign'] == campaign and (campaign, row['star']) in design
                key = campaign, row['trial']
                assert key not in rows
                rows[key] = row
            for event in doc['background']:
                assert event['campaign'] == campaign and (campaign, event['tic']) in design
                events.append(event)
        outcomes[name], backgrounds[name] = rows, events
    baseline = outcomes['baseline']
    paired(draws, baseline)
    for name in ('c3', 'x1'):
        paired(baseline, outcomes[name])
    assert all(r['real'][0] == outcomes['c3'][k]['real'][0] and
               r['flip'][0] == outcomes['c3'][k]['flip'][0] for k, r in baseline.items())
    possible = []
    for key, draw in draws.items():
        radius = radii.get((key[0], draw['star']))
        if radius is None or draw['depth_ppm'] <= 1e6 * min(1., (.2009 / radius) ** 2):
            possible.append(key)
    possible.sort()
    assert len(draws) == 1098 and len(possible) == 968
    columns = [('baseline', 0), ('c3', configs['c3'].index('B+C96*C3')),
               ('x1', configs['x1'].index('B+C96*R2'))]
    hosts = sorted({(k[0], draws[k]['star']) for k in possible})
    host_index = {s: i for i, s in enumerate(hosts)}
    bins = np.array([draws[k]['bin'] for k in possible])
    values = np.array([[[outcomes[src][k][arm][idx] for src, idx in columns]
                        for arm in ('real', 'flip')] for k in possible], dtype=float)
    counts = np.zeros((len(hosts), 5))
    successes = np.zeros((len(hosts), 5, 2, 3))
    for i, key in enumerate(possible):
        h, b = host_index[key[0], draws[key]['star']], bins[i]
        counts[h, b] += 1
        successes[h, b] += values[i]
    point = rate(values, bins)
    # A numerical resampling seed, NOT a new planet draw. Whole hosts are drawn
    # with replacement; their trials stay together across bins and both arms.
    rng = np.random.default_rng(40)
    boot = []
    for _ in range(5000):
        indices = rng.integers(len(hosts), size=len(hosts))
        den = counts[indices].sum(axis=0)
        assert np.all(den > 0)
        boot.append((successes[indices].sum(axis=0) / den[:, None, None]).mean(axis=0) * 100)
    boot = np.array(boot)
    summary = []
    for j, (name, idx) in enumerate(columns):
        summary.append(dict(name=name, n=len(possible), P=point[0, j],
                            P95=interval(boot[:, 0, j]), gain=point[0, j]-point[0, 0],
                            gain95=interval(boot[:, 0, j]-boot[:, 0, 0]),
                            flipP=point[1, j], flipP95=interval(boot[:, 1, j]),
                            bins=[dict(n=int(sum(bins == b)),
                                       real_hits=int(values[bins == b, 0, j].sum()),
                                       flip_hits=int(values[bins == b, 1, j].sum())) for b in range(5)]))
    # Background counts and event matching are independently recomputed.
    accepted_base = [e for e in backgrounds['baseline'] if e['options'][0]]
    def event_group(e, include_product):
        fields = ('campaign', 'tic', 'sector', 'kind') + (('product',) if include_product else ())
        return tuple(e[x] for x in fields)
    def new_event(e, reference, include_product):
        return not any(event_group(e, include_product) == event_group(b, include_product) and
                       abs(e['center']-b['center']) <= .1 + max(e['dur_h'], b['dur_h'])/48
                       for b in reference)
    design_index = {s: i for i, s in enumerate(sorted(design))}
    weights = rng.multinomial(len(design), np.full(len(design), 1/len(design)), size=5000)
    alarms = {}
    for name, idx in columns + [('d2', 1), ('d2_base', 0)]:
        # Reproduce each historical definition, without silently harmonizing it.
        # X11's match includes product; 033_summary.py:61 excludes product.
        d2 = name.startswith('d2')
        reference = [e for e in backgrounds['d2_base'] if e['options'][0]] if d2 else accepted_base
        per_host = np.zeros((len(design), 4), dtype=int)
        for e in backgrounds[name]:
            if e['options'][idx]:
                a = 0 if e['kind'] == 'real' else 1
                h = design_index[e['campaign'], e['tic']]
                per_host[h, a] += 1
                per_host[h, a+2] += new_event(e, reference, not d2)
        totals = per_host.sum(axis=0)
        boot_counts = weights @ per_host
        alarms[name] = dict(counts=totals.tolist(), range95=interval(boot_counts),
                            match_includes_product=not d2,
                            excess=float(totals[2]-2.3*totals[3]),
                            excess95=interval(boot_counts[:, 2]-2.3*boot_counts[:, 3]))
    expected = [('baseline', 48.404, 0., [174, 79]), ('c3', 51.07, 2.66, [173, 73]),
                ('x1', 52.48, 4.08, [172, 66])]
    gates = {}
    for name, p, gain, alarm in expected:
        row = next(r for r in summary if r['name'] == name)
        gates[name] = abs(row['P']-p) <= .2 and abs(row['gain']-gain) <= .2 and alarms[name]['counts'][:2] == alarm
    gates['d2_background'] = alarms['d2']['counts'][:2] == [140, 76]
    gates['d2_baseline_background'] = alarms['d2_base']['counts'][:2] == [174, 79]
    gates['d2_new_background'] = alarms['d2']['counts'][2:] == [45, 27]
    result = dict(scope='Choosing outcomes only; no fresh draws or raw light; not a full tier scorer',
                  tests=tests, original_observed=len(draws), possible=len(possible), hosts=len(hosts),
                  bootstrap_replicates=5000, bootstrap_seed=40,
                  planet_rows=summary, alarm_rows=alarms, reproduction_checks=gates,
                  brief_gate_passed=False,
                  d2_gain_status='NOT TESTED: quoted +2.78 belongs to a non-choosing draw; no choosing D2 planet outcomes in the cited run',
                  source_sha256=PROVENANCE)
    OUT.mkdir(exist_ok=True)
    (OUT/'recount.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k != 'source_sha256'}, indent=2))
    assert all(gates.values()), 'Reproduction gate failed; stop brief 040'


if __name__ == '__main__':
    main()
