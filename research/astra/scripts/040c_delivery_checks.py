"""Scalar/set recount of delivery headroom, context changes and all P points."""
import csv
from fractions import Fraction
import json
from pathlib import Path

ROOT = Path('D:/second-sun-astra')
OUT = ROOT/'data/astra/040c'


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def main():
    delivered = read(OUT/'delivery.json')
    with (ROOT/'targets/host_radii_g2_g3.csv').open(encoding='utf-8-sig') as f:
        radii = {(r['set'], int(r['tic'])): float(r['radius_rsun']) for r in csv.DictReader(f)
                 if r['radius_rsun'] and float(r['radius_rsun']) > 0}
    records = {}
    for c in ('g2', 'g3'):
        for path in (ROOT/'data/astra/006').glob(f'planet-*-*-*-{c}/results.jsonl'):
            for line in path.read_text(encoding='utf-8').splitlines():
                r = json.loads(line)
                if r['observed']:
                    records[c, r['trial']] = r
    possible = {k for k, r in records.items() if (k[0], r['star']) not in radii
                or r['depth_ppm'] <= 1e6*min(1., (.2009/radii[k[0], r['star']])**2)}
    assert len(possible) == 968 and len(records) == 1098
    caught, changed = {}, set()
    for mode in ('V0', 'V2', 'D2'):
        for c in ('g2', 'g3'):
            doc = read(OUT/f'choosing-{c}-{mode}.json')
            for r in doc['rows']:
                key = c, r['trial']
                for j, name in enumerate(doc['configs']):
                    for arm in ('real', 'flip'):
                        if r[arm][j] != r[arm+'_full'][j]:
                            changed.add((key, arm))
                        for suffix in ('', '_full'):
                            pool = caught.setdefault((mode+'/'+name, arm, suffix), set())
                            if r[arm+suffix][j]:
                                pool.add(key)
    checks = 0
    for pop, keys in [('possible', possible), ('observed', set(records))]:
        bins = [{k for k in keys if records[k]['bin'] == b} for b in range(5)]
        def score(pool):
            return float(sum((Fraction(len(pool & b), len(b)) for b in bins), Fraction())*20)
        for label, row in delivered['analyses'][pop]['rows'].items():
            for a, arm in enumerate(('real', 'flip')):
                for c, suffix in enumerate(('', '_full')):
                    here = caught[label, arm, suffix] & keys
                    proposal = caught[delivered['proposal'], arm, suffix] & keys
                    baseline = caught['V0/B', arm, suffix] & keys
                    assert abs(score(here)-row['P'][a][c]) < 1e-10
                    assert len(here-proposal) == row['extra_counts'][a][c]
                    assert len(proposal-here) == row['lost_counts'][a][c]
                    assert len((here & proposal)-baseline) == row['overlap_counts'][a][c]
                    if pop == 'possible':
                        assert abs(score(here-proposal)-row['exclusive_headroom'][a][c]) < 1e-10
                    checks += 1
    assert len(changed) == 1
    print('PASS:', checks, 'population/configuration/arm/context scalar-set comparisons; one changed planet-arm pair')


if __name__ == '__main__':
    main()
