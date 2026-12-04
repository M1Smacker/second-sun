"""Scarce overlapping-pool regression against the actual assembler chooser."""
import importlib
from collections import Counter
from unittest.mock import patch
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))

def main(module):
    draw = importlib.import_module(module)
    rows = []
    def add(host, arm, n):
        for i in range(n):
            rows.append(dict(candidate=dict(star=host, truth=arm, n=i)))
    for i in range(100):
        add('practice'+str(i), 'A' if i < 50 else 'B', 1)
    for i in range(100):
        add('shared'+str(i), 'B', 3)
        add('shared'+str(i), 'A', 3)
    for i in range(100):
        add('B-only'+str(i), 'B', 3)
    class FixedOrder:
        def __init__(self, seed): pass
        def shuffle(self, items): pass
    # Only randomness is replaced, so both assemblers receive the same order.
    with patch.object(draw.random, 'Random', FixedOrder):
        chosen = draw.choose(rows, 'synthetic')
        again = draw.choose(rows, 'synthetic')
    assert chosen == again
    hosts = Counter(r['candidate']['star'] for part in chosen.values() for r in part)
    assert max(hosts.values()) <= 3
    assert not {r['candidate']['star'] for r in chosen['practice']} & {
        r['candidate']['star'] for r in chosen['scored']}
    for part, quota in (('practice', 50), ('scored', 300)):
        assert Counter(r['candidate']['truth'] for r in chosen[part]) == dict(A=quota, B=quota)
    print('PASS: actual assembler scarce-overlap 50/50 practice, 300/300 scored; cap 3; disjoint hosts; deterministic')

if __name__ == '__main__': main(sys.argv[1])
