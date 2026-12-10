"""Independent final-view recount. No project imports or light-curve access.

approved-python -B research/astra/scripts/055b_recount.py --verify
approved-python -B research/astra/scripts/055b_recount.py --g1
"""
import argparse
from collections import Counter, defaultdict
import csv
import ctypes
import hashlib
import itertools
import json
import math
from pathlib import Path
import re
import shutil
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'data/astra/055b'
T1 = {'1A', '1L', '1B'}
BARS = (7, 8, 10, 12)
PBINS = (5, 10, 14, 20, 27.4, math.inf)
TBINS = (0, 11, 12, 14)
PERIOD_LABELS = {'5-10':'0', '10-14':'1', '14-20':'2', '20-27':'3', '27+':'4'}


def memory_floor():
    class M(ctypes.Structure):
        _fields_ = [('length', ctypes.c_ulong), ('load', ctypes.c_ulong),
                    ('total', ctypes.c_ulonglong), ('available', ctypes.c_ulonglong),
                    ('rest', ctypes.c_ulonglong * 5)]
    m = M(); m.length = ctypes.sizeof(m)
    if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)) or m.available < 3 * 2**30:
        raise RuntimeError('Free RAM floor 3 GiB not met')


def dump(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, allow_nan=False) + '\n', encoding='utf-8')


def rows(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(line for line in f if not line.startswith('#')))


def num(x, default=math.nan):
    try:
        return float(x)
    except (ValueError, TypeError):
        return default


def flag(x):
    return bool(x) and x == x


def tier(e):
    if any(flag(e.get(k)) for k in ('gap_dump', 'common', 'flipmatch', 'c5', 'ecl_overlap',
                                   'repeater', 'orbit_lock', 'step', 'ramp', 'dominated',
                                   'too_deep', 'flare', 'p1_veto')):
        return '2'
    if num(e.get('pdc_snr')) < 3:
        return '3'
    # Readout numerically coerces c8_best: a missing score is NaN, not None.
    if not num(e.get('c8_n'), 0) > 0:
        return '1B'
    return '1A' if num(e['c8_best']) >= 4 else ('1L' if num(e['c8_best']) >= 3 else '3')


def grouped(events, keys):
    out = defaultdict(list)
    for e in events:
        out[tuple(e[k] for k in keys)].append(e)
    return out


def final_view(events, best, periods):
    # Preserve the producer's first eligible PDC match; SAP matches never consume it.
    pdc = [e for e in events if e['product'] == best.get((e['tic'], e['sector']))]
    matches = grouped(pdc, ('kind', 'tic', 'sector'))
    for e in pdc:
        e['seen_by'] = 'PDCSAP only'
    primary = list(pdc)
    for e in events:
        if e['product'] != str(best.get((e['tic'], e['sector']))) + '-SAP':
            continue
        hit = next((q for q in matches.get((e['kind'], e['tic'], e['sector']), [])
                    if abs(q['center'] - e['center']) <= max(q['dur_h'], e['dur_h']) / 48 + .1), None)
        if hit is not None:
            hit['seen_by'] = 'both'
        else:
            e['seen_by'] = 'SAP only'; primary.append(e)
    # The SAP burst flag is superseded by common in every final primary tier.
    for pool in grouped(primary, ('sector', 'camera')).values():
        for e in pool:
            e['common'] = len({q['tic'] for q in pool if abs(q['center'] - e['center']) < .1} - {e['tic']}) >= 3
    for e in primary:
        e['orbit_lock'] = e['p1_veto'] = False
        if e['seen_by'] != 'SAP only':
            e['pdc_snr'] = None
        e['tier'] = tier(e)
    for pool in grouped([e for e in primary if e['tier'] in T1], ('tic', 'kind')).values():
        for a, b in itertools.combinations(pool, 2):
            if (a['sector'] == b['sector'] or not 1/1.6 <= a['dur_h']/b['dur_h'] <= 1.6
                    or not .5 <= a['depth_ppm']/b['depth_ppm'] <= 2):
                continue
            for p in periods.get(a['tic'], []):
                r = abs(a['center'] - b['center']) / p
                if round(r) >= 1 and abs(r - round(r)) * p <= max(a['dur_h'], b['dur_h']) / 48 + .1:
                    a['orbit_lock'] = b['orbit_lock'] = True
    for e in primary:
        e['tier'] = tier(e)
    for pool in grouped([e for e in primary if num(e.get('p1_P')) >= 13], ('tic', 'kind')).values():
        for a in pool:
            other = [b for b in pool if b['sector'] != a['sector']]
            needed = 2 if len({b['sector'] for b in other}) >= 3 else 1
            hits = set()
            pa = ((a['center'] - a['p1_T0'] - a['p1_off']) / a['p1_P']) % 1
            for b in other:
                pb = ((b['center'] - b['p1_T0'] - b['p1_off']) / b['p1_P']) % 1
                delta = abs(pa - pb)
                da, db = a['dur_h'], b['dur_h']
                aa, ab = abs(a['depth_ppm']) + 1e-9, abs(b['depth_ppm']) + 1e-9
                if (min(delta, 1-delta) * a['p1_P'] * 24 < (da+db)/2 + 1
                        and max(da, db) <= 2.5*min(da, db) and max(aa, ab) <= 3*min(aa, ab)):
                    hits.add(b['sector'])
            a['p1_veto'] = len(hits) >= needed
    for e in primary:
        e['tier'] = tier(e)
    return primary


def binof(value, edges):
    return next((str(i) for i, (lo, hi) in enumerate(zip(edges, edges[1:])) if lo <= value < hi), 'missing/outside')


def recount(name, drop=None, write=True, run_override=None):
    memory_floor()
    base = ROOT / ('data/stage3' if name == 'g1' else f'data/stage3_{name}')
    run = base / f'r1_{name}_unseen_bcd29c7aabb0'
    if run_override is not None:
        assert name != 'g1' and run_override.resolve().is_relative_to(OUT.resolve())
        run = run_override
    if name == 'g1' and not completed():
        raise RuntimeError('G1 SEARCH DONE absent; run folder remains unread')
    assert (run / 'v7.json').is_file(), 'v7 marker missing'
    bestpath = ROOT / ('research/audit-2026-10-23/best_per_star_sector.csv' if name == 'g1' else f'data/{name}/audit/best_per_star_sector.csv')
    target = ROOT / ('targets/g1_targets.csv' if name == 'g1' else f'targets/{name}_chain_targets.csv')
    pins = [bestpath, target, ROOT / 'targets/r1_targets.csv']
    # Width tables are read by Ephem, but its period list used by c6 depends only on targets.
    width = ROOT / 'data/xmatch/ebs.csv'
    if name != 'g3' and width.exists():
        pins.append(width)
    hashes = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in pins}
    best = {}
    for r in rows(bestpath):
        key = (int(r['tic']), int(r['sector']))
        assert key not in best, 'Duplicate best mapping'
        best[key] = r['product']
    periods = defaultdict(list)
    for r in rows(target):
        periods[int(r['tic'])].append(num(r['p_bin_d']))
    labels = {int(r['tic']): r for r in rows(ROOT / 'targets/r1_targets.csv') if r['list'] == name}
    events, meta, files = [], [], {}
    digest = hashlib.sha256()
    for directory in ('groups', 'groups_sap'):
        paths = list((run / directory).glob('*.json'))
        files[directory] = len(paths) - int(drop is not None and drop in paths)
        for i, path in enumerate(paths):
            if path == drop:
                continue
            if i % 100 == 0:
                memory_floor()
            raw = path.read_bytes(); digest.update(directory.encode() + hashlib.sha256(raw).digest())
            g = json.loads(raw)
            assert all('tier' in e for e in g['events']), 'Unenriched group refused'
            events.extend(g['events'])
            meta.extend(dict(m, tic=g['tic'], sector=g['sector']) for m in g['meta'])
    E = final_view(events, best, periods)
    ok = {(m['tic'], m['sector']): m for m in meta if m['status'] == 'ok' and m['product'] == best.get((m['tic'], m['sector']))}
    recss = {k: m for k, m in ok.items() if isinstance(m.get('p1'), dict) and m['p1'].get('recovered')}
    for e in E:
        r = labels[e['tic']]
        e['pb'] = PERIOD_LABELS.get(r['pbin'], 'missing/outside')
        e['tb'] = binof(num(r['tmag']), TBINS)
        e['rec'] = bool(e.get('recovered'))
    counts = Counter()
    for e in E:
        for bar in BARS:
            if e['snr'] >= bar:
                for dim, value in (('all', 'all'), ('period', e['pb']), ('tmag', e['tb'])):
                    counts[(dim, value, 'recovered' if e['rec'] else 'kept', e['kind'], e['tier'], bar)] += 1
    arm = lambda seq: {k: sum(e['kind'] == k for e in seq) for k in ('real', 'flip')}
    rec = [e for e in E if e['rec']]
    kb = Counter(e['tic'] for e in rec if e['kind'] == 'flip' and e['tier'] in T1 and e['snr'] >= 7)
    nb = Counter(t for t, s in recss)
    stars = sorted(nb)
    rng = np.random.default_rng(20261114)
    boot = []
    if stars:
        kval, nval = np.array([kb[t] for t in stars]), np.array([nb[t] for t in stars])
        for _ in range(100):
            memory_floor()
            ix = rng.integers(0, len(stars), size=(100, len(stars)))
            boot.extend((1000*kval[ix].sum(1)/nval[ix].sum(1)).tolist())
    out = dict(list=name, input_sha256=hashes, group_content_sha256=digest.hexdigest(), files=files,
               star_sectors=len(ok), recovered_star_sectors=len(recss), stars=len({t for t, s in ok}),
               status=dict(Counter(m['status'] for m in meta)), events=arm(E), veto=arm([e for e in E if e['p1_veto']]),
               recovered_events=arm(rec), recovered_tier1=arm([e for e in rec if e['tier'] in T1]),
               tiers={k: arm([e for e in E if e['tier'] == k]) for k in ('1A', '1L', '1B', '2', '3')},
               s2=dict(events=sum(kb.values()), exposure=len(recss), stars=len(stars), event_stars=len(kb),
                       per1000=1000*sum(kb.values())/len(recss) if recss else None,
                       bootstrap95=np.percentile(boot, [2.5, 97.5]).tolist() if boot else None,
                       resamples=10000, seed=20261114, star_order='sorted identifier'))
    if write:
        dest = OUT / name
        dump(dest / 'summary.json', out)
        with (dest / 'counts.csv').open('w', encoding='utf-8', newline='') as f:
            w = csv.writer(f); w.writerow(('dimension', 'bin', 'light', 'arm', 'tier', 'bar', 'count'))
            for dim, bins in (('all', ['all']), ('period', [str(i) for i in range(5)]+['missing/outside']), ('tmag', [str(i) for i in range(3)]+['missing/outside'])):
                for key in itertools.product([dim], bins, ['recovered', 'kept'], ['real', 'flip'], ['1A','1L','1B','2','3'], BARS):
                    w.writerow((*key, counts[key]))
        with (dest / 'exposures.csv').open('w', encoding='utf-8', newline='') as f:
            w = csv.writer(f); w.writerow(('dimension','bin','star_sectors','stars','recovered_star_sectors','recovered_stars'))
            for dim, field, edges in [('period','pbin',PBINS),('tmag','tmag',TBINS)]:
                for b in [str(i) for i in range(len(edges)-1)]+['missing/outside']:
                    visits = [key for key in ok if (PERIOD_LABELS.get(labels[key[0]][field], 'missing/outside') if field=='pbin' else binof(num(labels[key[0]][field]),edges))==b]
                    recovered = [key for key in visits if key in recss]
                    w.writerow((dim,b,len(visits),len({t for t,s in visits}),len(recovered),len({t for t,s in recovered})))
        if name == 'g1':
            leads = [e for e in E if e['kind'] == 'real' and e['tier'] in T1 and e['snr'] >= 7]
            fields = ['tic','sector','center','dur_h','depth_ppm','snr','recovered','flip_ge_snr_same_period_bin']
            with (dest / 'leads_private.csv').open('w', encoding='utf-8', newline='') as f:
                w = csv.DictWriter(f, fieldnames=fields); w.writeheader()
                for e in leads:
                    row = {k: e.get(k) for k in fields[:-1]}
                    row[fields[-1]] = sum(q['kind']=='flip' and q['tier'] in T1 and q['pb']==e['pb'] and q['snr']>=e['snr'] for q in E)
                    w.writerow(row)
            out['private_lead_rows'] = len(leads); dump(dest / 'summary.json', out)
    return out, E


def completed():
    log = ROOT / 'data/stage3/g1_run_log.txt'
    return log.is_file() and any(line.strip() == 'SEARCH DONE' for line in log.read_text(encoding='utf-8').splitlines())


def verify(name, out, E):
    text = (ROOT / f'research/stage3/R1-RESULT-{name}.txt').read_text(encoding='utf-8')
    checks = []
    def check(label, actual, expected):
        checks.append(dict(check=label, actual=actual, expected=expected, passed=actual == expected))
    m = re.search(r'best product ok\): (\d+).*?recovered light: (\d+); stars: (\d+)', text)
    check('exposure', [out[k] for k in ('star_sectors','recovered_star_sectors','stars')], list(map(int, m.groups())))
    m = re.search(r'group files: search (\d+) of (\d+), raw-light twins (\d+) of (\d+)', text)
    check('files and planned counts', [out['files']['groups']]*2+[out['files']['groups_sap']]*2, list(map(int,m.groups())))
    import ast
    check('all statuses', out['status'], ast.literal_eval(re.search(r'files by status: (\{.*?\})', text)[1]))
    for key, pattern in [('events', r'primary events: real (\d+), upside-down (\d+)'), ('veto', r'veto: real (\d+), upside-down (\d+)'), ('recovered_events', r'events in recovered light: real (\d+), upside-down (\d+)'), ('recovered_tier1', r'; tier-1: real (\d+), upside-down (\d+)')]:
        check(key, list(out[key].values()), list(map(int,re.search(pattern,text).groups())))
    for light, section in [('recovered',text.split('The unweighted test')[1].split('CONTROL')[0]), ('kept',text.split('CONTROL')[1].split('S1 AS WRITTEN')[0])]:
        for m in re.finditer(r'bar\s+(\d+): sealed\s+(\d+) /\s+(\d+)',section):
            bar, r, f = map(int,m.groups())
            actual = [sum(e['kind']==arm and e['tier'] in T1 and e['seen_by']!='SAP only' and e['rec']==(light=='recovered') and e['snr']>=bar for e in E) for arm in ('real','flip')]
            check(f'{light} PDCSAP bar {bar}',actual,[r,f])
    for m in re.finditer(r'bar\s+(\d+): sealed real.*?per bin sealed real/upside-down: ([\d/ ]+)',text):
        bar = int(m[1]); expected = [list(map(int,p.split('/'))) for p in m[2].split()]
        actual = [[sum(e['kind']==arm and e['rec'] and e['tier'] in T1 and e['seen_by']!='SAP only' and e['snr']>=bar and e['pb']==str(i) for e in E) for arm in ('real','flip')] for i in range(5)]
        check(f'period bins bar {bar}',actual,expected)
    missing = re.search(r'events without a binary period: real (\d+), upside-down (\d+)',text)
    check('missing periods', [sum(e['rec'] and e['tier'] in T1 and e['seen_by']!='SAP only' and e['kind']==a and not math.isfinite(num(e.get('p1_P'))) for e in E) for a in ('real','flip')],list(map(int,missing.groups())))
    s3 = text.split('SPLIT BY BINARY PERIOD')[1].split('S2.')[0]
    expected = [list(map(int,m)) for m in re.findall(r'd: real\s+(\d+), upside-down\s+(\d+)',s3)]
    actual = [[sum(e['rec'] and e['tier'] in T1 and e['seen_by']!='SAP only' and e['snr']>=7 and e['pb']==str(i) and e['kind']==a for e in E) for a in ('real','flip')] for i in range(5)]
    check('S3 period rows', actual, expected)
    m = re.search(r'SAP-only half.*?real (\d+), upside-down (\d+)',text)
    check('SAP-only recovered tier1', [sum(e['rec'] and e['kind']==a and e['tier'] in T1 and e['seen_by']=='SAP only' for e in E) for a in ('real','flip')],list(map(int,m.groups())))
    m = re.search(r'upside-down tier-1 (\d+) in (\d+) star-sectors',text)
    check('S2 numerator and denominator',[out['s2']['events'],out['s2']['exposure']],list(map(int,m.groups())))
    dump(OUT / name / 'verification.json', checks)
    assert all(c['passed'] for c in checks), 'Reference count mismatch; inspect private verification'
    return len(checks)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--verify', action='store_true'); ap.add_argument('--g1', action='store_true'); ap.add_argument('--wait-g1', action='store_true'); args = ap.parse_args()
    print(f'ROOT={ROOT}; OUTPUT={OUT}; one process; no project imports', flush=True)
    if args.verify:
        baseline, baseline_events = None, None
        for name in ('g2','g3'):
            out, E = recount(name)
            n = verify(name, out, E)
            print(f'{name}: {n} aggregate comparisons passed; tiers={out["tiers"]}; S2={out["s2"]}', flush=True)
            if name == 'g2':
                baseline, baseline_events = out, E
        # Drop a group from a private temporary copy; retain original inputs unchanged.
        E = baseline_events
        root = ROOT / 'data/stage3_g2/r1_g2_unseen_bcd29c7aabb0/groups'
        chosen = next(e for e in E if e['tier'] in T1 and e['seen_by']=='PDCSAP only')
        drop = next(p for p in root.glob('*.json') if any(all(q[k]==chosen[k] for k in ('tic','sector','product','kind','center')) for q in json.loads(p.read_text(encoding='utf-8'))['events']))
        temp = OUT / ('mutation-copy-' + str(time.time_ns()))
        temp.mkdir(parents=True)
        for folder in ('groups','groups_sap'):
            shutil.copytree(root.parent / folder, temp / folder)
        shutil.copyfile(root.parent / 'v7.json',temp / 'v7.json')
        (temp / 'groups' / drop.name).unlink()
        mutated, _ = recount('g2', write=False, run_override=temp)
        proof = dict(method='drop one search group from a private temporary copy; source unchanged', baseline_tiers=baseline['tiers'], mutated_tiers=mutated['tiers'], changed=baseline['tiers']!=mutated['tiers'])
        dump(OUT / 'mutation.json', proof); assert proof['changed'], 'Mutation did not change final tiers'
        print('Final-tier mutation detected', flush=True)
    if args.wait_g1:
        deadline = time.time() + 7200
        dump(OUT / 'progress.json', dict(status='waiting', expected_finish_epoch=deadline, check_seconds=600))
        while not completed() and time.time() < deadline:
            time.sleep(min(600, max(0, deadline-time.time())))
        args.g1 = True
    if args.g1:
        if not completed():
            dump(OUT / 'g1-availability.json', dict(search_done=False, folder_read=False))
            dump(OUT / 'progress.json', dict(status='timed_out', folder_read=False))
            raise SystemExit('G1 not finished; no folder read')
        out, _ = recount('g1'); print(json.dumps(out), flush=True)
        dump(OUT / 'progress.json', dict(status='complete', folder_read=True))


if __name__ == '__main__':
    main()
