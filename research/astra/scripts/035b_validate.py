"""Fixed per-band judge and checkpointed one-worker 035b validation.

The estimator is called with only light arrays and sector/product metadata.
Catalogue ephemerides only enter 035b_truth and this separate judge.
"""
import importlib
import math
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parent))
C = importlib.import_module('035b_common')
P = importlib.import_module('035_period')


def judge(results, selected, truth):
    bands = []
    for b in range(3):
        rows = [r for r in selected if int(r['band']) == b]
        eligible = [r for r in rows if truth[int(r['tic'])]['count'] is not None
                    and truth[int(r['tic'])]['count'] >= 3]
        singles = [r for r in rows if truth[int(r['tic'])]['count'] == 1]
        count = dict(selected=len(rows), eligible=len(eligible), singles=len(singles),
                     correct=0, aliases=0, broken_aliases=0, single_flags=0,
                     single_periods=0, unavailable=0, failed=0, pending=0)
        for row in rows:
            star = int(row['tic'])
            if truth[star]['count'] is None:
                count['unavailable'] += 1
            result = results.get(star)
            if result is None:
                count['pending'] += 1
                continue
            count['failed'] += result.get('error') is not None
            normal = result.get('normal', {})
            broken = result.get('broken', {})
            if row in eligible:
                p = float(row['p_bin_d'])
                value = normal.get('period')
                count['correct'] += value is not None and abs(value/p-1) <= .001
                for arm, key in ((normal, 'aliases'), (broken, 'broken_aliases')):
                    value = arm.get('period')
                    count[key] += value is not None and any(abs(value/(p*a)-1) <= .001 for a in (.5, 2))
            if row in singles:
                count['single_flags'] += normal.get('quality') == 'single_eclipse' and normal.get('period') is None
                count['single_periods'] += normal.get('period') is not None
        n = count['eligible']
        gates = dict(accuracy=n > 0 and count['correct']*100 >= n*85,
                     aliases=n > 0 and count['aliases']*100 < n*5,
                     singles=count['single_flags'] == count['singles'] and count['single_periods'] == 0)
        incomplete = count['pending'] > 0 or count['unavailable'] > 0
        verdict = 'PARTIAL' if incomplete else ('PASS' if all(gates.values()) else 'FAIL')
        bands.append(dict(band=b, counts=count, gates=gates, verdict=verdict,
                          accuracy_rate=count['correct']/n if n else None,
                          alias_rate=count['aliases']/n if n else None,
                          single_gate_vacuous=count['singles'] == 0))
    return dict(bands=bands, mutation_half_double_rate_rises=
                sum(b['counts']['broken_aliases'] for b in bands) > sum(b['counts']['aliases'] for b in bands))


def main(progress=lambda **kwargs: None):
    selected = C.sample()
    allowed = {int(x['tic']) for x in selected}
    truthdoc = C.read(C.OUT/'truth_counts.json')
    assert truthdoc['sample_sha256'] == C.digest(C.OLD/'sample.json')
    assert truthdoc['acquisition_sha256'] == C.digest(C.OUT/'acquisition.json')
    manifest = {int(x['tic']): x for x in C.read(C.OUT/'acquisition.json')['manifest']}
    truth = {int(x['tic']): x for x in truthdoc['records']}
    results = {}
    for index, row in enumerate(selected):
        star = int(row['tic'])
        checkpoint = C.OUT/'results'/f'{index:03d}.json'
        if checkpoint.exists():
            record = C.read(checkpoint)
            assert record['tic'] == star and record['truth_sha256'] == C.digest(C.OUT/'truth_counts.json')
        else:
            record = dict(tic=star, truth_sha256=C.digest(C.OUT/'truth_counts.json'), error=None)
            try:
                raw = []
                for item in manifest[star]['files']:
                    path = C.input_path(item, star, allowed)
                    if C.digest(path) != truth[star]['input_hashes'][item['path']]:
                        raise RuntimeError('Input changed after truth freeze')
                    t, f, dt = C.load(item, star, allowed, flux=True)
                    raw.append((item['sector'], 0, 'SPOC', t, f))
                record['normal'] = P.find_period(raw)
                record['broken'] = P.find_period(raw, mutate_alias=True)
                for arm in ('normal', 'broken'):
                    r = record[arm]
                    if r['period'] is not None and r['n_eclipses'] < 3:
                        raise AssertionError('Period with fewer than three measured eclipses')
            except (PermissionError, AssertionError):
                raise
            except Exception as exc:
                record['error'] = type(exc).__name__+': '+str(exc)
            C.write(checkpoint, record)
        results[star] = record
        progress(stage='validation', completed=index+1, total=len(selected))
    verdict = judge(results, selected, truth)
    C.write(C.OUT/'validation.json', verdict)
    print('Validation', [b['verdict'] for b in verdict['bands']], flush=True)
    return verdict


if __name__ == '__main__':
    main()
