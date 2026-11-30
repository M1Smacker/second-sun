"""Claude, 30 Nov 2026: the dump reference must be the frozen code's own star, and readable ONLY for dump times.

Run before launch: python -I -B 033_reference_checks.py g2 (then g3). Prints counts only, no stars."""
import csv
import importlib
import os
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
D = importlib.import_module('033_inputs')
H = D.H


def main(campaign):
    os.environ.update(SS_SET=campaign, VESPER_OPTS='c6,p1', NUMBA_NUM_THREADS='2')
    guard = H.Guard()
    guard.start()
    guard.allow_machine_inputs(campaign)
    import pandas as pd
    import stage2_search as S2
    import stage3_core as C
    C.use_grid(S2, C.GRID_V5)
    S2.S['dumps'] = {}
    D.frozen_dump_references(guard, campaign, S2, pd.read_csv(C.MANIFEST))
    # 1. Same star as the frozen rule, worked out again here with csv instead of pandas.
    expected, files = {}, set()
    with (H.DATA / campaign / 'manifest.csv').open(encoding='utf-8-sig', newline='') as f:
        for r in csv.DictReader(f):
            if r['file'] in files:
                continue
            files.add(r['file'])
            if r['author'] == 'SPOC':
                expected.setdefault(int(r['file'].split('-s')[1][:4]), (r['tic'], r['file']))
    got = {sec: (Path(p).parent.name, Path(p).name) for sec, p in S2.S['spoc_by_sector'].items()}
    assert got == expected, 'Reference differs from the frozen first-row rule'
    fenced = [sec for sec, (tic, _) in sorted(got.items()) if tic not in guard.seen[campaign]]
    if not fenced:
        print(campaign, 'reference rule passed for', len(got), 'sectors; every reference is a design star, so the access checks are NOT TESTED here')
        return
    # 2. A fenced reference opens only inside dumps_for.
    def blocked(path):
        try:
            open(path, 'rb').close()
        except PermissionError:
            return True
        return False
    for sec in fenced[:5]:
        path = S2.S['spoc_by_sector'][sec]
        assert blocked(path), 'Readable before dumps_for'
        assert len(S2.dumps_for(sec)) > 0, 'No dump times'
        assert blocked(path), 'Still readable after dumps_for'
    # 3. An error inside must not leave the file readable.
    sec = fenced[5]
    path = S2.S['spoc_by_sector'][sec]
    real, S2.lk.read = S2.lk.read, lambda *a, **k: 1 / 0
    try:
        S2.dumps_for(sec)
        raise AssertionError('The broken reader did not raise')
    except ZeroDivisionError:
        pass
    finally:
        S2.lk.read = real
    assert blocked(path), 'Readable after an error'
    print(campaign, 'reference checks passed: sectors', len(got), 'fenced references', len(fenced), 'opened for dump times only: 5 tested')


if __name__ == '__main__':
    main(sys.argv[1])
