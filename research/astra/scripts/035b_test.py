"""Synthetic unit tests for coverage, fixed gates, error model and access guards."""
import ast
import copy
import importlib
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parent))
C = importlib.import_module('035b_common')
T = importlib.import_module('035b_truth')
V = importlib.import_module('035b_validate')
P = V.P
np = C.np


def main():
    checks = []
    # A brute force exposure-overlap oracle, distinct from the nearest-point code.
    rng = np.random.default_rng(3502)
    for period in (1., 4., 5., 10., 14., 20., 27.4, 30.):
        t = np.arange(0., 91., .07)
        t = t[rng.random(len(t)) > .2]
        spans = [(t[t < 40], .07), (t[t > 60], .07), (t[t < 40], .07)]
        epoch = .31
        brute = sorted(k for k in range(-3, 100) if any(
            any(a-dt/2 <= epoch+k*period <= a+dt/2 for a in times)
            for times, dt in spans))
        assert T.covered_cycles(period, epoch, spans) == brute
    assert T.covered_cycles(4, 1, [(np.array([1., 5., 13.]), .01)]) == [0, 1, 3]
    assert T.covered_cycles(4, 1, []) == []
    checks.append('coverage agrees with brute force over eight periods, gaps and overlaps')
    # Judge must include fit failures, and strict <5% must reject equality.
    selected = [dict(tic=i, band=0, p_bin_d='4') for i in range(20)]
    truth = {i: dict(count=3) for i in range(20)}
    results = {i: dict(normal=dict(period=4., quality='candidate'),
                       broken=dict(period=2.), error=None) for i in range(17)}
    for i in range(17, 20):
        results[i] = dict(normal=dict(period=None), broken=dict(period=None), error='fit failure')
    b = V.judge(results, selected, truth)['bands'][0]
    assert b['counts']['eligible'] == 20 and b['gates']['accuracy']
    results[17]['normal']['period'] = 2.
    b = V.judge(results, selected, truth)['bands'][0]
    assert not b['gates']['aliases'] and b['alias_rate'] == .05
    results[16]['normal']['period'] = None
    assert not V.judge(results, selected, truth)['bands'][0]['gates']['accuracy']
    truth[19]['count'] = 1
    results[19] = dict(normal=dict(period=None, quality='two_eclipses'), broken={}, error=None)
    assert not V.judge(results, selected, truth)['bands'][0]['gates']['singles']
    results[19]['normal']['quality'] = 'single_eclipse'
    assert V.judge(results, selected, truth)['bands'][0]['gates']['singles']
    checks.append('fixed judge includes failed fits; rejects 5% aliases and missed single flag')
    # Independent unweighted line solution when all formal errors are equal.
    n = np.arange(10)
    times = 100+4*n+np.array([.001, -.001, .002, -.002, 0, .001, -.001, .002, -.002, 0])
    events = [dict(cycle=int(k), time=float(t), error=.01, sector=1+int(k >= 5))
              for k, t in zip(n, times)]
    fit = P.TIMING['fit_track'](events, 3.99, 100, .24)
    independent = np.sum((n-n.mean())*(times-times.mean()))/np.sum((n-n.mean())**2)
    assert abs(fit['period']-independent) < 1e-12
    assert fit['n'] == 10
    checks.append('unchanged error model period matches independent covariance/variance slope')
    rejected = 0
    probes = [lambda: C.write(C.ROOT/'forbidden.json', {}),
              lambda: C.input_path(dict(path='data/astra/035b/outside.fits'), 1, {1}),
              lambda: C.input_path(dict(path='data/astra/035b/lc/1/a.fits'), 2, {1})]
    for probe in probes:
        try:
            probe()
        except PermissionError:
            rejected += 1
        else:
            raise AssertionError('Access guard did not reject')
    checks.append('three write/input/fence rejection probes before any file open')
    # Mutation of an inherited measurement function is caught by the actual loader.
    original = ast.dump
    target = 'measure'
    def altered(node, *args, **kwargs):
        value = original(node, *args, **kwargs)
        if isinstance(node, ast.FunctionDef) and node.name == target and not getattr(altered, 'done', False):
            altered.done = True
            return value+'mutation'
        return value
    try:
        ast.dump = altered
        try:
            P.inherited()
        except RuntimeError:
            pass
        else:
            raise AssertionError('AST mutation was not detected')
    finally:
        ast.dump = original
    checks.append('measurement AST mutation is rejected')
    paths = [*Path(__file__).parent.glob('035b_*.py'), Path(__file__).with_name('035_period.py'),
             Path(__file__).with_name('035_test.py')]
    for path in paths:
        ast.parse(path.read_text(encoding='utf-8'))
    selected = C.sample()
    assert len(selected) == 150
    C.write(C.OUT/'unit-tests.json', dict(checks=checks, rejected_paths=rejected,
                                        source_parse_count=len(paths), selected_stars=len(selected),
                                        independent_review=False))
    print('PASS:', len(checks), 'unit groups;', len(paths), 'source files parsed; 150 sample entries rechecked')


if __name__ == '__main__':
    main()
