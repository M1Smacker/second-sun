"""Check complete historical B scores against archived outcomes, counts and P."""
import csv
import json
import math
from pathlib import Path

ROOT = Path(r'D:\second-sun-astra')
OUT = ROOT/'data/astra/033'


def main():
    read = lambda p: json.loads(p.read_text(encoding='utf-8'))
    radii = {}
    with (ROOT/'targets/host_radii_g2_g3.csv').open(encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            try:
                value = float(r['radius_rsun'])
            except ValueError:
                continue
            if math.isfinite(value) and value > 0:
                radii[r['set'], int(r['tic'])] = value
    results = {}
    for bench in ('planets', 'T156'):
        rows, background, records = [], [], {}
        for c in ('g2', 'g3'):
            name = f'baseline-{bench}-{c}-V0.json'
            doc, old = read(OUT/name), read(OUT.with_name('030')/name)
            fields = ('trial', 'star', 'bin', 'campaign', 'real', 'flip')
            canon = lambda d: sorted(tuple(json.dumps(r[k], sort_keys=True) for k in fields) for r in d['rows'])
            assert canon(doc) == canon(old), 'Historical row identity failed'
            assert doc['background'] == old['background'], 'Historical background identity failed'
            rows.extend(doc['rows']); background.extend(doc['background'])
            if bench == 'planets':
                for p in (OUT.with_name('006')).glob(f'planet-*-*-*-{c}/results.jsonl'):
                    for line in p.read_text(encoding='utf-8').splitlines():
                        r = json.loads(line)
                        records[c, r['trial']] = r
        def rate(items):
            return 20*sum(sum(r['real'][0] for r in items if r['bin'] == b)/sum(r['bin'] == b for r in items) for b in range(5))
        if bench == 'planets':
            assert len(rows) == 1098 and round(rate(rows), 3) == 48.105
            possible = []
            for row in rows:
                record = records[row['campaign'], row['trial']]
                radius = radii.get((row['campaign'], row['star']))
                if radius is None or record['depth_ppm'] <= 1e6*min(1., (.2009/radius)**2):
                    possible.append(row)
            assert len(possible) == 968 and round(rate(possible), 3) == 48.404
            alarms = [sum(e['kind'] == arm and e['options'][0] for e in background) for arm in ('real','flip')]
            assert alarms == [174,79]
            results['choosing'] = dict(total=len(rows), possible=len(possible), P=rate(possible), background=alarms)
        else:
            assert len(rows) == 2000
            ref = [r for r in rows if 3000 <= r['depth_ppm'] <= 6000 and 6 <= r['duration_h'] <= 12]
            assert round(rate(ref), 3) == 34.207
            results['old_T156'] = dict(total=len(rows), reference=len(ref), R=rate(ref))
    (OUT/'identity-checks.json').write_text(json.dumps(dict(status='passed', results=results,
        scope='cap disabled, threshold 7, historical pre-tier replay; raw replay identity is additionally required before the ladder'), indent=2), encoding='utf-8')
    print(json.dumps(results))


if __name__ == '__main__':
    main()
