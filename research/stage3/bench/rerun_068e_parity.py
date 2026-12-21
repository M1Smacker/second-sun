"""Match check: the fresh stock extraction inside the +10 arm must equal the saved 1.8 events, group by group. Counts only, no scores opened."""
import json, sys, collections
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
R = Path(r'D:\second-sun-astra\data\astra'); B = R/'059p18'; C = R/'068e'/(sys.argv[1] if len(sys.argv) > 1 else 'challenger_mask0')
key = lambda e: (e['product'], e['kind'], e['center'], e['dur_h'])
def one(j):
    c, r, s = j; t = f"generated-B-{c}/T156_new/trial-{r['trial']}/{s}/groups"; n = f"{r['star']}_{r['sector']}.json"; p, q = B/t/n, C/t/'stock_extract'/n
    if not q.exists(): return None
    if not p.exists(): return c, 'saved file missing'
    a, b = (json.loads(x.read_text(encoding='utf-8')) for x in (p, q))
    return c, 'same' if collections.Counter(map(key, a['events'])) == collections.Counter(map(key, b['events'])) else 'DIFFERENT'
J = [(c, r, s) for c in ('g2', 'g3') for r in json.loads((B/f'records/T156_new-{c}.json').read_text(encoding='utf-8')) for s in (1, -1)]
with ThreadPoolExecutor(6) as ex: print(len(J), dict(collections.Counter(x for x in ex.map(one, J) if x)))
