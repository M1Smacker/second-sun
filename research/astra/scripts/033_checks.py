"""Bounded producer tests; intentionally corrupt inputs to verify rejection."""
import importlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
P = importlib.import_module('033_policy')
H = importlib.import_module('033_harness')


def main():
    checks = []
    assert P.depth_cap([None, float('nan'), -1, 0]) is None
    assert P.depth_cap([2., 1.]) == P.depth_cap([1.])
    assert P.depth_cap([.01]) == 1e6
    assert abs(P.depth_cap([1.]) - 1e6*(2*69911/695700)**2) < 1e-8
    checks.append('cap missing, smallest positive radius, saturation, independent arithmetic')
    table = [dict(threshold=t, real=174, flip=79) for t in P.LADDER]
    assert P.choose(table) == 6.
    table[-1]['flip'] = 80
    assert P.choose(table) == 6.25
    for row in table:
        row['real'] = 175
    assert P.choose(table) == 7.
    checks.append('both alarm bounds, lowest eligible, top fallback')
    draws = [dict(campaign='synthetic', trial=i, star=0, bin=i%5, loaded_times=[] if i == 3 else [1.]) for i in range(11)]
    records = [r for r in draws if r['loaded_times']]
    score = [dict(r, real=[True], flip=[False]) for r in records]
    summary = P.paired_summary(records, {'B': score, 'D2': score})
    assert summary['B']['n'] == summary['D2']['n'] == 10
    assert sum(summary['B']['by_bin']) == 10
    for bad in (score[:-1], score+[score[0]], score+[dict(draws[3], real=[True], flip=[False])]):
        try:
            P.paired_summary(records, {'B': score, 'D2': bad})
        except AssertionError:
            pass
        else:
            raise AssertionError('Eligibility mutation survived through summary')
    checks.append('planted empty-span draw through paired summary; missing, duplicate and reintroduced excluded rows rejected')
    # Run the actual copied frozen detector with an explicit threshold wrapper.
    import os
    os.environ.update(SS_SET='g2', VESPER_OPTS='c6,p1', NUMBA_NUM_THREADS='2')
    guard = H.Guard()
    guard.start()
    guard.allow_machine_inputs('g2')
    import numpy as np
    import stage2_search as S2
    original = S2.Prod.events
    fake = object.__new__(S2.Prod)
    fake.med, fake.meds = 1., {}
    fake.scores = lambda duration: (np.array([0., 10.]), np.array([7.2, 6.6]), np.array([.99, .99]))
    expected = original(fake)
    for floor in P.LADDER:
        wrapped = lambda self, thr=None: original(self, floor if thr is None else thr)
        result = wrapped(fake)
        assert result == original(fake, floor)
        assert wrapped(fake, 8.) == original(fake, 8.)
        assert len(result) == (1 if floor > 6.6 else 2)
    assert original(fake, 7.) == expected
    checks.append('actual frozen detector default identity and ladder boundary behavior')
    radii = importlib.import_module('033_radii')
    counts = {c: sum(v is not None for v in radii.load(guard, c).values()) for c in ('g2','g3')}
    result = dict(status='passed', checks=checks, usable_caps_by_campaign=counts, scope='producer unit checks, not full raw-light identity or independent review')
    (H.OUT/'checks.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
    print(json.dumps(result))


if __name__ == '__main__':
    main()
