"""Validate saved aggregate conservation and private lead sheet, counts only."""
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'data/astra/055b'
checks = {}
for name in ('g1','g2','g3'):
    folder = OUT / name
    summary = json.loads((folder / 'summary.json').read_text(encoding='utf-8'))
    with (folder / 'counts.csv').open(encoding='utf-8', newline='') as f:
        counts = list(csv.DictReader(f))
    with (folder / 'exposures.csv').open(encoding='utf-8', newline='') as f:
        exposure = list(csv.DictReader(f))
    assert all(hashlib.sha256((ROOT / p).read_bytes()).hexdigest()==digest for p,digest in summary['input_sha256'].items())
    assert all(sum(v[a] for v in summary['tiers'].values())==summary['events'][a] for a in ('real','flip'))
    assert len(counts)==(1+6+4)*2*2*5*4
    for light in ('recovered','kept'):
        for arm in ('real','flip'):
            for tier in ('1A','1L','1B','2','3'):
                previous = None
                for bar in ('7','8','10','12'):
                    subset = [r for r in counts if (r['light'],r['arm'],r['tier'],r['bar'])==(light,arm,tier,bar)]
                    total = sum(int(r['count']) for r in subset if r['dimension']=='all')
                    assert all(sum(int(r['count']) for r in subset if r['dimension']==d)==total for d in ('period','tmag'))
                    assert previous is None or total<=previous
                    previous = total
    for dimension in ('period','tmag'):
        assert sum(int(r['star_sectors']) for r in exposure if r['dimension']==dimension)==summary['star_sectors']
        assert sum(int(r['recovered_star_sectors']) for r in exposure if r['dimension']==dimension)==summary['recovered_star_sectors']
    checks[name] = dict(input_pins_current=True, counts_rows=len(counts), conservation=True, snr_monotonic=True, exposure_conservation=True)
    print(name, 'tier1 real/flip by bar and light:')
    for bar in ('7','8','10','12'):
        print(bar, {light:[sum(int(r['count']) for r in counts if r['dimension']=='all' and r['light']==light and r['arm']==a and r['tier'] in ('1A','1L','1B') and r['bar']==bar) for a in ('real','flip')] for light in ('recovered','kept')})
    if name=='g1':
        with (folder / 'leads_private.csv').open(encoding='utf-8',newline='') as f:
            leads = list(csv.DictReader(f))
        expected = sum(int(r['count']) for r in counts if r['dimension']=='all' and r['arm']=='real' and r['tier'] in ('1A','1L','1B') and r['bar']=='7')
        assert len(leads)==expected==summary['private_lead_rows']
        assert all(float(r['snr'])>=7 and int(r['flip_ge_snr_same_period_bin'])>=0 for r in leads)
        assert len({(r['tic'],r['sector'],r['center'],r['dur_h']) for r in leads})==len(leads)
        checks[name]['private_rows_validated']=len(leads)
(OUT / 'output-validation.json').write_text(json.dumps(checks,indent=2)+'\n',encoding='utf-8')
print('Saved outputs validated; no identifiers printed')
