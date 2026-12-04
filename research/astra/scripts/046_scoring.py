"""T194 scoring core. CLI runs synthetic tests ONLY, never reads a key.

Not an authorized real-scoring entry point. A later sealed driver must verify
the merge seal, committed answer bytes, completeness and private key linkage.
Rows: id, star (private cluster token), truth (A/B), kept (bool), score (0..100),
period_bin, brightness, product, era. No pipeline imports or file writes.
Bootstrap resamples stars with all their items and recalibrates the cut in
each replicate. The draw must record the bootstrap seed before real scoring.
"""
import math
import sys
import numpy as np

STRATA = ('period_bin', 'brightness', 'product', 'era')
FIELDS = {'id', 'star', 'truth', 'kept', 'score', *STRATA}


def validate(rows):
    if not rows or len({r['id'] for r in rows}) != len(rows):
        raise ValueError('Empty or duplicate items')
    for r in rows:
        if set(r) != FIELDS or r['truth'] not in ('A', 'B'):
            raise ValueError('Invalid schema or truth')
        if type(r['kept']) is not bool or type(r['score']) not in (int, float):
            raise ValueError('Invalid kept or score type')
        if not math.isfinite(r['score']) or not 0 <= r['score'] <= 100:
            raise ValueError('Score outside 0..100')
        if any(not isinstance(r[k], str) or not r[k] for k in ('id', 'star', *STRATA)):
            raise ValueError('Missing identity or stratum')


def at_budget(a, kept, scores, weights):
    budget = int(np.sum(weights[(~a) & kept]))
    # Strictly exceed the next forbidden B score. Entire tied groups stay out.
    b = np.flatnonzero((~a) & (weights > 0))
    b = b[np.argsort(-scores[b], kind='stable')]
    cutoff = -1.0
    if len(b) and int(np.sum(weights[b])) > budget:
        cumulative = np.cumsum(weights[b])
        forbidden_score = float(scores[b[np.searchsorted(cumulative, budget, side='right')]])
        cutoff = float(np.nextafter(forbidden_score, np.inf))
    selected = scores >= cutoff
    planets = int(np.sum(weights[a & selected]))
    baseline = int(np.sum(weights[a & kept]))
    fakes = int(np.sum(weights[(~a) & selected]))
    return dict(cut=cutoff, fake_budget=budget, fakes=fakes,
                planets=planets, petrova_planets=baseline, margin=planets-baseline), selected


def score(rows, *, bootstrap_seed, resamples=10000):
    validate(rows)
    if resamples != 10000 or type(bootstrap_seed) is not int or bootstrap_seed < 0:
        raise ValueError('Requires 10000 resamples and a recorded nonnegative seed')
    a = np.array([r['truth'] == 'A' for r in rows])
    kept = np.array([r['kept'] for r in rows])
    scores = np.array([r['score'] for r in rows], float)
    if not a.any() or a.all():
        raise ValueError('Both arms required')
    stars = sorted({r['star'] for r in rows})
    lookup = {s: i for i, s in enumerate(stars)}
    clusters = np.array([lookup[r['star']] for r in rows])
    point, selected = at_budget(a, kept, scores, np.ones(len(rows), dtype=int))
    rng = np.random.default_rng(bootstrap_seed)
    margins = []
    for _ in range(resamples):
        multiplicity = np.bincount(rng.integers(len(stars), size=len(stars)), minlength=len(stars))
        result, _ = at_budget(a, kept, scores, multiplicity[clusters])
        margins.append(result['margin'])
    lo, hi = np.quantile(margins, [.025, .975])
    point.update(interval95=[float(lo), float(hi)],
                 verdict='PASS' if point['margin'] > 0 and lo > 0 else 'FAIL',
                 bootstrap_seed=bootstrap_seed, resamples=resamples,
                 bootstrap_cut='recalibrated per whole-star resample')
    point['strata'] = {}
    for field in STRATA:
        point['strata'][field] = {}
        for value in sorted({r[field] for r in rows}):
            mask = np.array([r[field] == value for r in rows])
            point['strata'][field][value] = dict(
                A=int(np.sum(mask & a)), B=int(np.sum(mask & ~a)),
                margin=int(np.sum(mask & a & selected)-np.sum(mask & a & kept)),
                fakes=int(np.sum(mask & ~a & selected)),
                petrova_fakes=int(np.sum(mask & ~a & kept)))
    point['curve'] = [dict(cut=float(c), planets=int(np.sum(a & (scores >= c))),
                           fakes=int(np.sum((~a) & (scores >= c))))
                      for c in [float(np.nextafter(100., np.inf)), *sorted(set(scores), reverse=True)]]
    # Private output only. The caller must never print these lists publicly.
    point['donnie_only'] = [r['id'] for i, r in enumerate(rows) if selected[i] and not kept[i]]
    point['petrova_only'] = [r['id'] for i, r in enumerate(rows) if kept[i] and not selected[i]]
    return point


def selftest():
    a = np.array([True, True, False, False, False])
    kept = np.array([False, True, True, False, False])
    scores = np.array([95., 70., 80., 80., 10.])
    result, _ = at_budget(a, kept, scores, np.ones(5, dtype=int))
    assert (result['fake_budget'], result['fakes'], result['margin']) == (1, 0, 0)
    # Independent exhaustive threshold enumeration, including weighted stars.
    rng = np.random.default_rng(46)
    for _ in range(100):
        s = rng.integers(0, 101, 12)
        aa = np.arange(12) % 2 == 0
        kk = rng.integers(0, 2, 12).astype(bool)
        w = rng.integers(0, 4, 12)
        got, selected = at_budget(aa, kk, s, w)
        budget = sum(int(w[i]) for i in range(12) if not aa[i] and kk[i])
        options = []
        for cut in [101, *range(100, -1, -1)]:
            fp = sum(int(w[i]) for i in range(12) if not aa[i] and s[i] >= cut)
            tp = sum(int(w[i]) for i in range(12) if aa[i] and s[i] >= cut)
            if fp <= budget:
                options.append((tp, fp))
        assert (got['planets'], got['fakes']) == max(options)
        assert got['fakes'] <= budget
    rows = [dict(id=f'madeup{i}', star=f'cluster{i//2}', truth='A' if i % 2 == 0 else 'B',
                 kept=False, score=100 if i % 2 == 0 else 0,
                 period_bin='synthetic', brightness='synthetic', product='synthetic', era='synthetic')
            for i in range(20)]
    out = score(rows, bootstrap_seed=46)
    assert out['verdict'] == 'PASS' and out['interval95'] == [10., 10.]
    assert score([dict(r, score=0) for r in rows], bootstrap_seed=46)['verdict'] == 'FAIL'
    refused = 0
    for bad in ([rows[0], rows[0]], [dict(rows[0], score=float('nan'))],
                [dict(rows[0], score=True)], [dict(rows[0], kept=1)]):
        try:
            validate(bad)
        except ValueError:
            refused += 1
    assert refused == 4
    print('PASS: ties; 100 weighted exhaustive comparisons; whole-star PASS and FAIL; four malformed inputs refused')


if __name__ == '__main__':
    if sys.argv[1:] != ['selftest']:
        raise SystemExit('Only selftest is enabled; real scoring requires a sealed driver')
    selftest()
