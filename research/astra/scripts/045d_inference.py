"""Joint-host inference and explicit protected/descriptive strata.

Pure result processing. No light, seed generation, or adoption authorization.
"""
import importlib
import math


def contrast(rows, hosts, weights, bins=(0, 1, 2, 3, 4)):
    import numpy as np
    if len(hosts) != 696 or len(set(hosts)) != 696 or weights.shape != (10000, 696):
        raise ValueError('Wrong joint host population')
    if np.any(weights < 0) or not np.all(weights.sum(axis=1) == 696):
        raise ValueError('Wrong joint host weights')
    index = {h:i for i, h in enumerate(hosts)}
    counts = np.zeros((696, len(bins), 2))
    seen = set()
    for row in rows:
        identity = row['population'], row['campaign'], row['trial']
        if identity in seen:
            raise ValueError('Duplicate trial')
        seen.add(identity)
        if row['bin'] not in bins:
            continue
        host = row['campaign'], row['star']
        delta = sum(sign*(int(row[arm]['K'])-int(row[arm]['B']))
                    for arm, sign in (('real', 1), ('flip', -1)))
        counts[index[host], bins.index(row['bin'])] += (1, delta)
    totals = counts.sum(axis=0)
    result = dict(n=int(totals[:, 0].sum()), change=None, interval=None,
                  dropped_replicates=10000, status='NOT ESTABLISHED')
    if np.any(totals[:, 0] == 0):
        return result
    result['change'] = float(100*np.mean(totals[:, 1]/totals[:, 0]))
    samples = np.einsum('rh,hbc->rbc', weights, counts, optimize=True)
    good = np.all(samples[:, :, 0] > 0, axis=1)
    result['dropped_replicates'] = int((~good).sum())
    if good.any():
        delta = 100*np.mean(samples[good, :, 1]/samples[good, :, 0], axis=1)
        result.update(interval=np.percentile(delta, [2.5, 97.5]).tolist(), status='computed')
    return result


def report(rows, hosts, weights):
    I = importlib.import_module('045c_inference')
    base = I.populations(rows, hosts, weights)
    official = [r for r in rows if r['population'] == 'possible' and r['observed']]
    slices = {f'bin{b}':([r for r in official if r['bin'] == b], (b,)) for b in range(5)}
    def faint(row):
        v = row.get('tmag')
        return v is not None and math.isfinite(v) and v >= 12
    slices['faint'] = ([r for r in official if faint(r)], tuple(range(5)))
    slices['unknown_tmag'] = ([r for r in official if r.get('tmag') is None
                              or not math.isfinite(r['tmag'])], tuple(range(5)))
    for name, key in (('era', 'eras'), ('product', 'products'), ('radii', 'radius_pattern')):
        values = set()
        for r in official:
            value = r.get(key, [])
            values.update([value] if isinstance(value, str) else value)
        for value in sorted(values):
            selected = [r for r in official if (r.get(key) == value if isinstance(r.get(key), str)
                                               else value in r.get(key, []))]
            slices[name+':'+value] = (selected, tuple(range(5)))
    for name in ('binding', 'nonbinding', 'no_cap'):
        slices['cap:'+name] = ([r for r in official if r.get('cap_status') == name], tuple(range(5)))
    diagnostic = {}
    for name, (selected, bins) in slices.items():
        diagnostic[name] = {arm:I.paired(selected, hosts, weights, arm, bins) for arm in ('real', 'flip')}
        diagnostic[name]['real_minus_flip_gain'] = contrast(selected, hosts, weights, bins)
    base.update(strata=diagnostic, fairness_review='NOT ESTABLISHED: independent review required',
                descriptive_strata_overlap=True,
                missing_radius_provenance=sum('radius_pattern' not in r for r in official),
                missing_era_product_provenance=sum(not r.get('eras') or not r.get('products') for r in official))
    return base
