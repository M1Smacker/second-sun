"""How does the 035b period finder miss on real stars? (Claude, 30 Nov 2026, committed 3:37 am; exploratory, after the verdict; counts only.)
Reads the saved results and the sample; the 0.1% mark is 035b's own. Run: .venv/Scripts/python.exe -I -B research/stage3/census_union/misses_035b.py"""
import collections, glob, json, math
D = 'D:/second-sun/data/'
s = {int(x['tic']): x for x in json.load(open(D + 'astra/035/sample.json'))['selected']}
truth = {int(r['tic']): r for r in json.load(open(D + 'astra/035b/truth_counts.json'))['records']}
no = [t for t, r in truth.items() if not r['file_count']]
print('stars without light', len(no), dict(collections.Counter((s[t]['source'], s[t]['band']) for t in no)))
c, q_by = collections.Counter(), collections.defaultdict(collections.Counter)
for f in glob.glob(D + 'astra/035b/results/*.json'):
    r = json.load(open(f)); t = int(r['tic'])
    if truth[t]['count'] is None or truth[t]['count'] < 3:
        continue
    n = r['normal'] or {}
    p = n.get('period')
    if p is None or not math.isfinite(float(p)):
        k = 'no period given'
    else:
        q = float(p) / float(s[t]['p_bin_d'])
        if abs(q - 1) <= 1e-3:
            k = 'right, within 0.1%'
        elif abs(q - 1) <= 0.02:
            k = 'near, 0.1 to 2%'
        else:
            hit = [x for x in (0.5, 2, 1 / 3, 3, 0.25, 4, 1.5, 2 / 3) if abs(q / x - 1) <= 0.02]
            k = f'multiple: about {hit[0]:.3g} times' if hit else 'unrelated'
    c[k] += 1
    q_by[k][n.get('quality')] += 1
print('eligible stars', sum(c.values()))
for k, v in c.most_common():
    print(f'  {k}: {v}; quality {dict(q_by[k])}')
