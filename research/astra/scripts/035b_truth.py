"""Freeze catalogue-side coverage before any real-light finder result exists."""
import importlib
import math
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parent))
C = importlib.import_module('035b_common')
np = C.np


def covered_cycles(period, epoch, spans):
    """Primary midpoint intersects at least one quality-zero cadence exposure.

    Each span is (sorted times, exposure in days). Unite cycle labels across
    sectors so overlapping exposures never count an eclipse twice. Flux is
    never read here. Internal data gaps and quality-rejected points do not count.
    """
    cycles = set()
    for t, dt in spans:
        if not len(t):
            continue
        lo = math.ceil((t[0]-dt/2-epoch)/period)
        hi = math.floor((t[-1]+dt/2-epoch)/period)
        for k in range(lo, hi+1):
            center = epoch+k*period
            at = int(np.searchsorted(t, center))
            nearest = t[max(0, at-1):min(len(t), at+1)]
            if len(nearest) and np.min(abs(nearest-center)) <= dt/2:
                cycles.add(k)
    return sorted(cycles)


def main():
    selected = C.sample()
    allowed = {int(r['tic']) for r in selected}
    acquisition = C.read(C.OUT/'acquisition.json')
    manifest = {int(x['tic']): x for x in acquisition['manifest']}
    truthpath = C.OUT/'truth_counts.json'
    if truthpath.exists():
        truth = C.read(truthpath)
        assert truth['acquisition_sha256'] == C.digest(C.OUT/'acquisition.json')
        assert truth['sample_sha256'] == C.digest(C.OLD/'sample.json')
        return truth
    if list((C.OUT/'results').glob('*.json')):
        raise RuntimeError('Finder results exist before truth freeze')
    records = []
    for row in selected:
        star = int(row['tic'])
        files = manifest[star]['files']
        entry = dict(tic=star, band=int(row['band']), file_count=len(files),
                     count=None, reason=None, input_hashes={})
        spans = []
        for item in files:
            spans.append(C.load(item, star, allowed, flux=False))
            entry['input_hashes'][item['path']] = C.digest(C.input_path(item, star, allowed))
        try:
            period, epoch = float(row['p_bin_d']), float(row['t0_btjd'])
            valid = math.isfinite(period) and period > 0 and math.isfinite(epoch)
        except (ValueError, TypeError):
            valid = False
        if not files:
            entry['reason'] = 'no_light'
        elif not valid:
            entry['reason'] = 'missing_catalogue_ephemeris'
        else:
            cycles = covered_cycles(period, epoch, spans)
            entry.update(count=len(cycles), cycles=cycles)
        records.append(entry)
    truth = dict(records=records, sample_sha256=C.digest(C.OLD/'sample.json'),
                 acquisition_sha256=C.digest(C.OUT/'acquisition.json'),
                 definition='Catalogue primary center within a quality-zero exposure; union of cycles; no flux read',
                 finder_outputs_before_freeze=0)
    C.write(truthpath, truth)
    print('Truth frozen:', [sum(r['band'] == b and r['count'] is not None and r['count'] >= 3
                                for r in records) for b in range(3)], flush=True)
    return truth


if __name__ == '__main__':
    main()
