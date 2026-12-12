"""Engine-independent, event-attributed review grader. No science IO or imports.

Times are days, widths are FULL widths in hours. A stack is ONE review item,
with multiple evidence events. Engines supply vetted candidates without truth.
See 056-README.md for the adapter contract and qualification limits.
"""
from dataclasses import dataclass
import math


@dataclass(frozen=True)
class Event:
    visit: str
    center: float
    width_h: float

    def __post_init__(self):
        if not self.visit or not math.isfinite(self.center) or not math.isfinite(self.width_h) or self.width_h <= 0:
            raise ValueError('Invalid event support')


@dataclass(frozen=True)
class Plant:
    key: str
    event: Event
    amplitude: float

    def __post_init__(self):
        if not self.key or not math.isfinite(self.amplitude) or self.amplitude < 0:
            raise ValueError('Invalid plant')


@dataclass(frozen=True)
class Alert:
    host: str
    sign: str
    lane: str
    key: str
    score: float
    evidence: tuple[Event, ...]
    vetted: bool
    aliases: int = 0

    def __post_init__(self):
        if self.sign not in ('native', 'flipped') or self.lane not in ('stock', 'stack'):
            raise ValueError('Unknown signed lane')
        if not self.host or not self.key or not math.isfinite(self.score) or not self.evidence:
            raise ValueError('Invalid alert')
        if type(self.vetted) is not bool or type(self.aliases) is not int or self.aliases < 0:
            raise ValueError('Invalid vet or alias receipt')
        if not isinstance(self.evidence,tuple) or not all(isinstance(e,Event) for e in self.evidence):
            raise ValueError('Evidence must be an immutable event tuple')
        if len(set(self.evidence)) != len(self.evidence):
            raise ValueError('Duplicated evidence')
        if self.lane=='stack' and (len(self.evidence)<2 or self.evidence[0].center>=self.evidence[1].center):
            raise ValueError('A stack requires two chronological anchors first')


def match(event, plant):
    # Tolerance is half the planted FULL width, never the fitted alert width.
    return (plant.amplitude > 0 and event.visit == plant.event.visit
            and abs(event.center - plant.event.center) <= plant.event.width_h / 48)


def attribute(alert, plants, require_stack_pair=True):
    """Maximum one-to-one evidence/truth assignment, never host-level credit.

    For a stack, its FIRST TWO evidence entries are the early anchors. Both
    must match distinct true events. Later support earns credit only where
    it matches another distinct true event; an alias prediction is not data.
    """
    if not alert.vetted:
        return frozenset()
    plants = tuple(plants)
    if len({p.key for p in plants}) != len(plants):
        raise ValueError('Duplicate truth keys')
    adjacency = [[j for j, p in enumerate(plants) if match(e, p)] for e in alert.evidence]
    matched = {}

    def augment(i, seen):
        for j in adjacency[i]:
            if j in seen:
                continue
            seen.add(j)
            if j not in matched or augment(matched[j], seen):
                matched[j] = i
                return True
        return False

    if alert.lane == 'stack' and require_stack_pair:
        if len(adjacency) < 2 or not augment(0, set()) or not augment(1, set()):
            return frozenset()
        start = 2
    else:
        start = 0
    for i in range(start, len(adjacency)):
        augment(i, set())
    return frozenset(plants[j].key for j in matched)


def credit(alerts, truth, host, sign):
    credited, rows = set(), []
    for a in alerts:
        if a.host != host or a.sign != sign:
            raise ValueError('Mixed host or sign in attribution')
        keys = attribute(a, truth)
        credited.update(keys)
        if keys:
            rows.append(dict(alert=a.key, lane=a.lane, plants=sorted(keys), aliases=a.aliases))
    return dict(events=len(credited), host=bool(credited), keys=sorted(credited), alerts=rows)


def strict_cut(scores, budget):
    """Cut fitted ONLY on unplanted DEV controls, before any planted grading.

    Keep scores strictly greater than cut, so boundary ties reduce workload.
    No maximum-per-host selection and no truncation on a test panel.
    """
    if type(budget) is not int or budget < 0:
        raise ValueError('Invalid budget')
    values = sorted(scores, reverse=True)
    if not all(math.isfinite(s) for s in values):
        raise ValueError('Invalid calibration score')
    if not values:
        return math.inf
    return values[budget] if budget < len(values) else -math.inf


def lane_tail(score, controls):
    """Conservative empirical upper tail with one pseudo-observation."""
    if not math.isfinite(score) or not controls or not all(math.isfinite(s) for s in controls):
        raise ValueError('Empty or invalid calibration lane')
    return (1 + sum(s >= score for s in controls)) / (1 + len(controls))


def binomial_upper(k, n, confidence=.95):
    """Exact one-sided Clopper-Pearson bound, independent bisection, no scipy."""
    if type(k) is not int or type(n) is not int or n <= 0 or not 0 <= k <= n or not 0 < confidence < 1:
        raise ValueError('Invalid complete-host denominator')
    if k == n:
        return 1.
    if k == 0:
        return -math.expm1(math.log1p(-confidence) / n)

    def cdf(p):
        logs = [math.lgamma(n+1)-math.lgamma(j+1)-math.lgamma(n-j+1)
                + j*math.log(p)+(n-j)*math.log1p(-p) for j in range(k+1)]
        top = max(logs)
        return math.exp(top)*sum(math.exp(x-top) for x in logs)
    lo, hi = 0., 1.
    for _ in range(80):
        mid = (lo+hi)/2
        if cdf(mid) > 1-confidence:
            lo = mid
        else:
            hi = mid
    return (lo+hi)/2


def alarm_gate(stock_hosts, combined_hosts, complete_hosts, planned_hosts):
    complete_hosts, planned_hosts = set(complete_hosts), set(planned_hosts)
    stock_hosts, combined_hosts = set(stock_hosts), set(combined_hosts)
    if not (stock_hosts | combined_hosts) <= complete_hosts or not complete_hosts <= planned_hosts:
        raise ValueError('Alert or completed host outside declared panel')
    added = combined_hosts-stock_hosts
    complete = complete_hosts == planned_hosts and bool(planned_hosts)
    upper = binomial_upper(len(added), len(complete_hosts)) if complete_hosts else None
    return dict(n=len(complete_hosts), planned=len(planned_hosts), added=len(added),
                lost=len(stock_hosts-combined_hosts), upper95=upper, complete=complete,
                passed=bool(complete and upper < .02))


def bin_label(x, edges):
    if x is None or not math.isfinite(x):
        return 'missing'
    for lo, hi in zip((-math.inf, *edges), (*edges, math.inf)):
        if lo <= x < hi:
            return f'[{lo},{hi})'
    raise AssertionError('Unreachable bin')
