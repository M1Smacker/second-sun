"""Independent maximum-cardinality, minimum-time-distance event diagnostic.

The official rule remains any product-independent prior match. A diagnostic
assignment maximizes paired events first, then minimizes total time distance.
"""
from collections import defaultdict
import numpy as np
from scipy.optimize import linear_sum_assignment


def key(e):
    return tuple(e[k] for k in ('campaign', 'tic', 'sector', 'kind'))


def compatible(a, b):
    return key(a) == key(b) and abs(a['center']-b['center']) <= .1+max(a['dur_h'], b['dur_h'])/48


def new_indices(events, reference, one_to_one=False):
    old = defaultdict(list)
    new = defaultdict(list)
    for b in reference:
        old[key(b)].append(b)
    for i,a in enumerate(events):
        new[key(a)].append((i,a))
    unmatched = set(range(len(events)))
    for group, entries in new.items():
        prior = old[group]
        if not prior:
            continue
        if not one_to_one:
            unmatched.difference_update(i for i,a in entries if any(compatible(a,b) for b in prior))
            continue
        n,m = len(entries),len(prior)
        distances = np.array([[abs(a['center']-b['center']) for b in prior] for _,a in entries])
        valid = np.array([[compatible(a,b) for b in prior] for _,a in entries])
        # Losing one match costs more than every possible difference in distances.
        penalty = (n+1)*(float(distances[valid].max())+1) if valid.any() else 1.
        cost = np.full((n,m+n), penalty)
        cost[:,:m] = np.where(valid, distances, penalty*(n+2))
        rows,cols = linear_sum_assignment(cost)
        unmatched.difference_update(entries[i][0] for i,j in zip(rows,cols) if j<m and valid[i,j])
    return unmatched


def checks():
    base = dict(campaign='toy',tic=0,sector=0,kind='real',center=0.,dur_h=0.,product='a')
    events = [dict(base,center=.01),dict(base,center=.03,product='b')]
    assert len(new_indices(events,[base])) == 0
    assert new_indices(events,[base],True) == {1}
    # Greedy nearest matching fails here: the first event must use the far old event.
    events = [dict(base,center=.04),dict(base,center=-.09)]
    assert not new_indices(events,[base,dict(base,center=.13)],True)
    assert new_indices([dict(base,kind='flip')],[base],True) == {0}
    assert new_indices([dict(base,sector=1)],[base],True) == {0}
    assert not new_indices([dict(base,product='other')],[base],True)
    return ['reuse detected', 'maximum cardinality beats greedy', 'time tie-break', 'arm and sector separation', 'product independence']


if __name__ == '__main__':
    print(checks())
