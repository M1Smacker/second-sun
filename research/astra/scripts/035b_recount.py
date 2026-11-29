"""Second-method producer recount, with no finder or judge imports.

Recounts truth by testing each exposure against its nearest catalogue cycle,
instead of enumerating predicted events and searching for nearest observations.
"""
import importlib
import math
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parent))
C = importlib.import_module('035b_common')
np = C.np


def main():
    sample = C.sample()
    allowed = {int(x['tic']) for x in sample}
    truthdoc = C.read(C.OUT/'truth_counts.json')
    truth = {int(x['tic']): x for x in truthdoc['records']}
    manifest = {int(x['tic']): x for x in C.read(C.OUT/'acquisition.json')['manifest']}
    machine = C.read(C.OUT/'validation.json')
    records = [C.read(C.OUT/'results'/f'{i:03d}.json') for i in range(150)]
    assert len({r['tic'] for r in records}) == 150
    results = {r['tic']: r for r in records}
    checked_truth = 0
    bins = []
    for band in range(3):
        counts = dict(selected=0, eligible=0, singles=0, correct=0, aliases=0,
                      broken_aliases=0, single_flags=0, single_periods=0,
                      unavailable=0, failed=0, pending=0)
        for row in sample:
            if int(row['band']) != band:
                continue
            counts['selected'] += 1
            star = int(row['tic'])
            result = results[star]
            counts['failed'] += bool(result.get('error'))
            assert result['truth_sha256'] == C.digest(C.OUT/'truth_counts.json')
            count = truth[star]['count']
            if count is None:
                counts['unavailable'] += 1
            else:
                p, e = float(row['p_bin_d']), float(row['t0_btjd'])
                cycles = set()
                for item in manifest[star]['files']:
                    times, duration = C.load(item, star, allowed, flux=False)
                    nearest_cycle = np.rint((times-e)/p).astype(np.int64)
                    covered = abs(times-(e+nearest_cycle*p)) <= duration/2
                    cycles.update(map(int, nearest_cycle[covered]))
                assert len(cycles) == count and sorted(cycles) == truth[star]['cycles']
                checked_truth += 1
            normal = result.get('normal', {})
            if count is not None and count >= 3:
                counts['eligible'] += 1
                p = float(row['p_bin_d'])
                found = normal.get('period')
                if found is not None and abs(found-p) <= .001*p:
                    counts['correct'] += 1
                for arm, key in (('normal', 'aliases'), ('broken', 'broken_aliases')):
                    found = result.get(arm, {}).get('period')
                    if found is not None and (abs(found-p/2) <= .001*p/2 or abs(found-2*p) <= .002*p):
                        counts[key] += 1
            if count == 1:
                counts['singles'] += 1
                counts['single_periods'] += normal.get('period') is not None
                counts['single_flags'] += normal.get('period') is None and normal.get('quality') == 'single_eclipse'
        assert counts == machine['bands'][band]['counts']
        n = counts['eligible']
        gates = dict(accuracy=n > 0 and counts['correct'] >= math.ceil(.85*n),
                     aliases=n > 0 and counts['aliases'] < .05*n,
                     singles=counts['single_flags'] == counts['singles'] and counts['single_periods'] == 0)
        assert gates == machine['bands'][band]['gates']
        verdict = 'PARTIAL' if counts['unavailable'] else ('PASS' if all(gates.values()) else 'FAIL')
        assert verdict == machine['bands'][band]['verdict']
        bins.append(dict(band=band, counts=counts, verdict=verdict))
    output = dict(truth_counts_recomputed=checked_truth, bands=bins,
                  count_and_gate_agreement=True, independent_review=False,
                  explanation='Second computation by producer; same guarded FITS loader')
    C.write(C.OUT/'recount.json', output)
    print('Recount agrees, truth tracks:', checked_truth, flush=True)
    return output


if __name__ == '__main__':
    main()
