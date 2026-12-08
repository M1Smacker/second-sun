"""Rebuild the NASA TESS-SPOC call list (8 Dec 2026, Claude, Ahmed's request).

Rule written before ranking: binaries of 7 d or more only (all known Kepler
circumbinary planets orbit 7.4 to 40 d binaries; Martin, Mazeh and Fabrycky 2015).
Pool: our own R1 hosts (targets/r1_targets.csv, catalogue columns only, no light)
plus Donnie's public 7 d+ binaries. Drop: scene-quarantined TICs, Tmag > 13.5,
TIC contamination ratio >= 0.5, no on-chip sector 97 to 134 (15 px rim).
Rank: tier 1 = 7 to 40 d, tier 2 = 40 to 100 d, tier 3 = 100 d or more;
then brighter (amended 12:49 pm after the first run piled 97 stars into one CCD: sector-count ranking favoured the pole zones). At least 2 on-chip sectors required.
"""
import json, csv, sys, collections
import numpy as np
import tess_stars2px as tp

D = 'data/nasa-call-rebuild-2026-12-08/'
PTG = 'D:/second-sun-donnie/data/nasa-tess-call-2026-12-05/pointing-override.txt'
N = int(sys.argv[1]) if len(sys.argv) > 1 else 300

j = json.load(open(D + 'tic-coords.json'))
pool = {}
for o in j['tic']:
    h = j['hosts'][o['tic']]
    pool[o['tic']] = dict(tic=o['tic'], ra=o['ra'], dec=o['dec'], tmag=o['tmag'], p=h['p'],
                          src='ours-' + h['list'], cr=o['contratio'])
for r in csv.DictReader(open('D:/second-sun-donnie/work/nasa-tess-call-2026/target-rank-audit.csv', encoding='utf-8')):
    if float(r['pbin_days']) >= 7 and r['tic'] not in pool:
        pool[r['tic']] = dict(tic=r['tic'], ra=float(r['ra_deg']), dec=float(r['dec_deg']), tmag=float(r['tmag']),
                              p=float(r['pbin_days']), src='public-' + r['source'], cr=float(r['contamination_ratio'] or 0))
quar = {l.split(',')[0].strip() for l in open('research/astra/tools/fence_catalog/scene_quarantine_2026-12-03.csv') if l[:1].isdigit()}

ids = list(pool)
o = tp.tess_stars2px_function_entry(np.array([int(t) for t in ids]), [pool[t]['ra'] for t in ids],
                                    [pool[t]['dec'] for t in ids], sectorOverrideFile=PTG)
tid, sec, cam, ccd, col, row = o[0], o[3], o[4], o[5], o[6], o[7]
vis = collections.defaultdict(set)
geo = []
for t, s, c, d, x, y in zip(tid, sec, cam, ccd, col, row):
    if 97 <= s <= 134 and 60 <= x <= 2077 and 15 <= y <= 2033:
        vis[str(int(t))].add(int(s)); geo.append((str(int(t)), int(s), int(c), int(d)))

keep = []
for t, v in pool.items():
    if t in quar or v['tmag'] > 13.5 or (v['cr'] is not None and v['cr'] >= 0.5) or len(vis[t]) < 2:
        continue
    v = dict(v, tier=1 if v['p'] < 40 else (2 if v['p'] < 100 else 3), nsec=len(vis[t]),
             sectors=';'.join(map(str, sorted(vis[t]))))
    keep.append(v)
keep.sort(key=lambda v: (v['tier'], v['tmag']))
top = keep[:N]
S = {v['tic'] for v in top}
per = collections.Counter((s, c, d) for t, s, c, d in geo if t in S)

with open(D + 'NASA-TESS-SUBMIT-v2.csv', 'w', newline='') as f:
    f.write('TIC\n' + ''.join(v['tic'] + '\n' for v in top))
with open(D + 'rank-audit-v2.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=['rank', 'tic', 'p', 'tmag', 'tier', 'nsec', 'sectors', 'src', 'cr', 'ra', 'dec'])
    w.writeheader()
    for i, v in enumerate(top, 1):
        w.writerow(dict(rank=i, **{k: v[k] for k in w.fieldnames if k != 'rank'}))
summ = dict(pool=len(pool), eligible=len(keep), selected=len(top),
            tiers=dict(collections.Counter(v['tier'] for v in top)),
            p_7_40=sum(v['p'] < 40 for v in top), p_ge_10=sum(v['p'] >= 10 for v in top),
            tmag_le_12=sum(v['tmag'] <= 12 for v in top), median_nsec=float(np.median([v['nsec'] for v in top])),
            opportunities=sum(v['nsec'] for v in top), max_per_ccd_sector=max(per.values()),
            sources=dict(collections.Counter(v['src'] for v in top)))
json.dump(summ, open(D + 'summary-v2.json', 'w'), indent=1)
print(json.dumps(summ))
