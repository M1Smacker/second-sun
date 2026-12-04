"""Confirmation orchestration draft. NOT QUALIFIED, execution remains refused.

The build entry point deliberately withholds science authorization until the
complete driver, raw replay, attribution and inference have been qualified.
This module contains deterministic task planning only, and never creates or
opens a confirmation seed. The caller supplies stream coordinates explicitly.
"""
from collections import Counter, defaultdict
import math

EDGES = (5., 10., 14., 20., 27.4, float('inf'))


def period_bin(period):
    for i in range(5):
        if EDGES[i] <= period < EDGES[i+1]:
            return i
    raise ValueError('Host outside fixed period bins')


def plan(hosts, visits, digest_order, uniform):
    """Build all fixed attempts without opening light or drawing a seed.

    digest_order takes a domain-separated JSON coordinate array and returns
    the complete SHA256 bytes. uniform takes the same coordinate convention
    and returns the lock's [0,1) float. Neither callback is invoked in this task.
    """
    if len(hosts) != 696 or len({h['tic'] for h in hosts}) != 696:
        raise ValueError('Expected the complete clean host population')
    available = defaultdict(set)
    for item in visits:
        if item['available']:
            available[item['campaign'], item['tic']].add(int(item['sector']))
    plans = []
    capacities = {}
    for population, per_bin, host_cap in (('possible', 400, 9), ('T156', 400, 9), ('reference', 80, 2)):
        for b in range(5):
            eligible = [h for h in hosts if period_bin(float(h['period'])) == b
                        and available[h['campaign'], h['tic']]
                        and (population != 'possible' or h['possible_input_eligible'])]
            capacities[population+':'+str(b)] = min(per_bin, host_cap*len(eligible))
            if capacities[population+':'+str(b)] != per_bin:
                raise RuntimeError('Locked host capacity shortfall; no refill permitted')
            domain = 'hosts' if population == 'possible' else population+'-hosts'
            eligible.sort(key=lambda h:(digest_order([domain, b, h['campaign'], h['tic']]),
                                        h['campaign'], int(h['tic'])))
            n = 0
            for cycle in range(host_cap):
                for host in eligible:
                    if n >= per_bin:
                        break
                    campaign, tic = host['campaign'], host['tic']
                    slots = sorted(available[campaign, tic])
                    u = [uniform([population, b, campaign, tic, cycle, coordinate]) for coordinate in range(4)]
                    if any(not 0 <= x < 1 for x in u):
                        raise ValueError('Uniform outside the sealed interval')
                    row = dict(population=population, bin=b, campaign=campaign,
                               star=int(tic), slot=cycle, trial=b*per_bin+n,
                               original_radius=host['original_radius'], tmag=host['tmag'])
                    if population == 'possible':
                        period = float(host['period'])*4*2**u[0]
                        cap = host['original_cap_ppm']
                        upper = 6000. if cap is None else min(6000., cap)
                        if upper < 3000:
                            raise RuntimeError('Eligibility/depth-cap contradiction')
                        row.update(binary_period=float(host['period']), binary_epoch=host['binary_epoch'],
                                   planet_period=period, planet_epoch=u[1]*period,
                                   depth_ppm=3000*(upper/3000)**u[2],
                                   parent_depth_ppm=3000*2**u[2], sectors=slots)
                    else:
                        row.update(sector=slots[min(len(slots)-1, math.floor(len(slots)*u[0]))],
                                   phase_fraction=u[1],
                                   depth_ppm=1000*10**u[2] if population == 'T156' else 3000.,
                                   duration_h=3*6**u[3] if population == 'T156' else 10.)
                    plans.append(row)
                    n += 1
                if n >= per_bin:
                    break
            if n != per_bin:
                raise RuntimeError('Locked attempt count not achieved')
    if Counter(r['population'] for r in plans) != dict(possible=2000, T156=2000, reference=400):
        raise RuntimeError('Attempt denominator mismatch')
    return dict(attempts=plans, capacities=capacities,
                status='planned_not_scored', replacements_allowed=False)
