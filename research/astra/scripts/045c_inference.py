"""Whole-host paired inference utilities, with explicit undefined populations.

Caller supplies deterministic host multiplicities for the locked 10,000 joint
replicates. No random source, seed access, data loading, or pipeline import.
"""
import math


def host_weights(hosts, uniform, replicates=10000):
    import numpy as np
    if len(hosts) != 696 or len(set(hosts)) != 696 or list(hosts) != sorted(hosts):
        raise ValueError('Expected all 696 clean hosts in sorted order')
    if replicates != 10000:
        raise ValueError('The lock requires exactly 10000 joint host replicates')
    counts = np.zeros((replicates, 696), dtype=np.int16)
    for rep in range(replicates):
        for draw in range(696):
            u = uniform(['bootstrap', rep, draw])
            if not 0 <= u < 1:
                raise ValueError('Host bootstrap uniform outside [0,1)')
            counts[rep, math.floor(696*u)] += 1
    return counts


def paired(rows, hosts, weights, arm='real', bins=(0, 1, 2, 3, 4)):
    """Five-bin P or one protected slice, always unweighted across bins."""
    import numpy as np
    positions = {host:i for i, host in enumerate(hosts)}
    if len(positions) != 696 or weights.shape != (10000, 696):
        raise ValueError('Joint bootstrap population/shape mismatch')
    if not np.all(weights.sum(axis=1) == 696) or np.any(weights < 0):
        raise ValueError('Invalid host multiplicities')
    counts = np.zeros((696, len(bins), 3), dtype=float)
    host_counts = {}
    wins = losses = 0
    seen = set()
    for row in rows:
        identity = (row['population'], row['campaign'], row['trial'])
        if identity in seen:
            raise ValueError('Duplicate attempted trial')
        seen.add(identity)
        if row['bin'] not in bins:
            continue
        host = (row['campaign'], int(row['star']))
        if host not in positions:
            raise ValueError('Trial outside locked host population')
        j = bins.index(row['bin'])
        b, k = bool(row[arm]['B']), bool(row[arm]['K'])
        counts[positions[host], j] += (1, int(b), int(k))
        host_counts[host] = host_counts.get(host, 0)+1
        wins += int(k and not b)
        losses += int(b and not k)
    totals = counts.sum(axis=0)
    denominators = totals[:, 0]
    result = dict(n=int(denominators.sum()), denominators=denominators.astype(int).tolist(),
                  distinct_hosts=len(host_counts), max_host_contribution=max(host_counts.values(), default=0),
                  wins=wins, losses=losses, change=None, interval=None,
                  dropped_replicates=10000, status='NOT ESTABLISHED')
    if np.any(denominators == 0):
        return result
    samples = np.einsum('rh,hbc->rbc', weights, counts, optimize=True)
    valid = np.all(samples[:, :, 0] > 0, axis=1)
    result['dropped_replicates'] = int((~valid).sum())
    result['B'] = float(100*np.mean(totals[:, 1]/denominators))
    result['K'] = float(100*np.mean(totals[:, 2]/denominators))
    result['change'] = result['K']-result['B']
    if not valid.any():
        return result
    good = samples[valid]
    differences = 100*np.mean((good[:, :, 2]-good[:, :, 1])/good[:, :, 0], axis=1)
    result['interval'] = np.percentile(differences, [2.5, 97.5]).tolist()
    result['status'] = 'computed'
    return result


def populations(rows, hosts, weights):
    """Named official, diagnostic, intention-to-test and protected populations."""
    official = [r for r in rows if r['population'] == 'possible' and r['observed']]
    attempted = [r for r in rows if r['population'] == 'possible']
    parent = [r for r in rows if r['population'] == 'parent' and r['observed']]
    grid = [r for r in rows if r['population'] == 'T156']
    reference = [r for r in grid if 3000 <= r['depth_ppm'] <= 6000
                 and 6 <= r['duration_h'] <= 12 and r['original_possible']]
    fixed = [r for r in rows if r['population'] == 'reference']
    definitions = dict(possible=official, intention_to_test=attempted,
                       parent_all_observed=parent, parent_possible=[r for r in parent if r['original_possible']],
                       t156_grid=grid, t156_reference=reference, raw_time_reference=fixed)
    output = {name:{arm:paired(group, hosts, weights, arm) for arm in ('real', 'flip')}
              for name, group in definitions.items()}
    protected = {f'bin{b}':paired(official, hosts, weights, bins=(b,)) for b in range(5)}
    faint = [r for r in official if r.get('tmag') is not None and math.isfinite(r['tmag']) and r['tmag'] >= 12]
    protected['faint'] = paired(faint, hosts, weights)
    output['protected_recovery'] = protected
    output['unknown_tmag'] = sum(r.get('tmag') is None or not math.isfinite(r['tmag']) for r in official)
    output['possible_attempts_per_bin'] = [sum(r['bin'] == b for r in attempted) for b in range(5)]
    output['unobserved_per_bin'] = [sum(r['bin'] == b and not r['observed'] for r in attempted) for b in range(5)]
    return output
