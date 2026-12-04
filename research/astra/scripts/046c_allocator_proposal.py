"""Unapproved host-cap allocator proposal. Synthetic-only CLI, no real draw.

Caller supplies a fixed randomized item order and excluded practice hosts.
Integer flow reserves A/B slots jointly, then takes items in supplied order.
This is a feasible randomized allocation, not a uniform subset sampler.
Claude must review the changed allocation procedure before real use.
"""
from collections import Counter, defaultdict, deque
from itertools import combinations
import random


def allocate(items, quota, excluded=frozenset(), cap=3):
    """Items are unique (host, arm, token) triples, already ordered."""
    if len({x[2] for x in items}) != len(items):
        raise ValueError('Duplicate candidate')
    if quota < 0 or cap < 1 or any(x[1] not in ('A', 'B') for x in items):
        raise ValueError('Invalid inputs')
    counts = defaultdict(Counter)
    for host, arm, _ in items:
        if host not in excluded:
            counts[host][arm] += 1
    edges = defaultdict(dict)
    def edge(a, b, capacity):
        edges[a][b] = capacity
        edges[b][a] = 0
    for host, arms in counts.items():
        node = ('host', host)
        edge('source', node, cap)
        for arm, count in arms.items():
            edge(node, arm, min(cap, count))
    for arm in ('A', 'B'):
        edge(arm, 'sink', quota)
    total = 0
    while total < 2 * quota:
        parent = {'source': None}
        queue = deque(['source'])
        while queue and 'sink' not in parent:
            a = queue.popleft()
            for b, capacity in edges[a].items():
                if capacity > 0 and b not in parent:
                    parent[b] = a
                    queue.append(b)
        if 'sink' not in parent:
            raise ValueError('Insufficient constrained pool')
        b, amount = 'sink', 2 * quota - total
        while parent[b] is not None:
            a = parent[b]
            amount = min(amount, edges[a][b])
            b = a
        b = 'sink'
        while parent[b] is not None:
            a = parent[b]
            edges[a][b] -= amount
            edges[b][a] += amount
            b = a
        total += amount
    slots = {(host, arm): edges[arm].get(('host', host), 0)
             for host in counts for arm in ('A', 'B')}
    selected = []
    for item in items:
        host, arm, _ = item
        if slots.get((host, arm), 0):
            selected.append(item)
            slots[host, arm] -= 1
    assert Counter(x[1] for x in selected) == Counter(A=quota, B=quota)
    assert max(Counter(x[0] for x in selected).values(), default=0) <= cap
    assert not set(x[0] for x in selected) & set(excluded)
    return selected


def selftest():
    # A greedy B-first draw consumes all shared slots and loses the A quota.
    scarce = [(0, 'B', 'b0'), (0, 'B', 'b1'), (0, 'B', 'b2'),
              (0, 'A', 'a0'), (0, 'A', 'a1'), (0, 'A', 'a2'),
              (1, 'B', 'b3'), (1, 'B', 'b4'), (1, 'B', 'b5')]
    greedy, hosts, arms = [], Counter(), Counter()
    for item in scarce:
        h, a, _ = item
        if hosts[h] < 3 and arms[a] < 3:
            greedy.append(item); hosts[h] += 1; arms[a] += 1
    assert arms['A'] == 0
    assert len(allocate(scarce, 3)) == 6
    assert allocate(scarce, 3) == allocate(scarce, 3)
    # Brute force is independent of the flow algorithm and can contradict it.
    rng = random.Random(194046)
    for _ in range(300):
        items = [(rng.randrange(4), rng.choice(('A', 'B')), i)
                 for i in range(rng.randrange(1, 11))]
        quota, cap = rng.randrange(1, 4), rng.randrange(1, 4)
        excluded = {rng.randrange(4)}
        possible = any(
            Counter(x[1] for x in sub) == dict(A=quota, B=quota)
            and max(Counter(x[0] for x in sub).values(), default=0) <= cap
            and not {x[0] for x in sub} & excluded
            for sub in combinations(items, 2 * quota))
        try:
            chosen = allocate(items, quota, excluded, cap)
        except ValueError:
            assert not possible
        else:
            assert possible and len(chosen) == 2 * quota
    for bad in (scarce[:1], scarce + [scarce[0]]):
        try:
            allocate(bad, 3)
        except ValueError:
            pass
        else:
            raise AssertionError('Invalid pool accepted')
    print('PASS: scarce overlap regression; deterministic allocation; 300 brute-force comparisons; short/duplicate pools refused. Synthetic only, NOT APPROVED for real draw.')


if __name__ == '__main__':
    selftest()
