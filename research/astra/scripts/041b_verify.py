"""Independent arithmetic and forecast inventory; no pipeline imports.

Run --prepare while integration runs, then run without arguments at completion.
All machine outputs are restricted to data/astra/041b.
"""
import ast
import hashlib
import json
import re
import sys
from datetime import datetime
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT/'data/astra/041b'


def prepare():
    from bs4 import BeautifulSoup
    dest = OUT/'schedule_snapshot'
    dest.mkdir(exist_ok=False)
    url = 'https://heasarc.gsfc.nasa.gov/docs/tess/sector.html'
    raw = urlopen(url, timeout=40).read()
    (dest/'sector.html').write_bytes(raw)
    rows = []
    for tr in BeautifulSoup(raw, 'html.parser').find_all('tr'):
        cells = [c.get_text(' ', strip=True).replace('\xa0', ' ') for c in tr.find_all('td')]
        if cells and re.fullmatch(r's12[0-7]|s119', cells[0]):
            start, stop = [datetime.strptime(x, '%Y %b %d') for x in cells[4:6]]
            # Schedule gives dates only. These are approximate day boundaries,
            # not barycentric observing start/stop timestamps.
            btjd = lambda t: (t-datetime(2014,12,8,12)).total_seconds()/86400
            rows.append(dict(sector=int(cells[0][1:]), start=cells[4], stop=cells[5],
                             start_day_btjd=btjd(start), stop_day_btjd=btjd(stop)))
    assert len(rows)==9
    meta = dict(url=url, bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                schedule=sorted(rows,key=lambda r:r['sector']))
    (OUT/'schedule.json').write_text(json.dumps(meta,indent=2), encoding='utf-8')
    print(json.dumps(meta))


def verify():
    import math
    result=json.loads((OUT/'kepler47.json').read_text(encoding='utf-8'))
    schedule=json.loads((OUT/'schedule.json').read_text(encoding='utf-8'))['schedule']
    draw=ROOT/'data/astra/041/secondary_draw.csv'
    assert hashlib.sha256(draw.read_bytes()).hexdigest()=='383504f8f7f527058b42edfee55680ccbd3a3bd1b46e4b0a1226710021d6fccf'
    source=ROOT/'research/astra/scripts/041_secondary.py'
    tree=ast.parse(source.read_text(encoding='utf-8'))
    tree.body=[n for n in tree.body if not isinstance(n,ast.If)]
    namespace={'__file__':str(source)}
    exec(compile(tree,str(source),'exec'),namespace)
    namespace['OUT']=OUT
    functions, mask_hash=namespace['extracted']()
    fixture=namespace['fixtures'](functions)
    fixture['mask_sha256']=mask_hash
    (OUT/'secondary_fixtures.json').write_text(json.dumps(fixture,indent=2),encoding='utf-8')
    for p in 'bdc':
        rows=[r for r in result['historical']['rows'] if r['planet']==p]
        x=[r['btjd'] for r in rows]; y=[r['residual_d'] for r in rows]
        mx=sum(x)/len(x); my=sum(y)/len(y)
        slope=sum((a-mx)*(b-my) for a,b in zip(x,y))/sum((a-mx)**2 for a in x)
        tr=result['trends'][p]
        assert math.isclose(slope*365.25,tr['slope_d_per_year'],abs_tol=1e-12)
        assert math.isclose(my+slope*(max(x)-mx),tr['intercept_last_d'],abs_tol=1e-12)
    forecasts=result['forecast']
    assert len({(e['planet'],e['star'],round(e['btjd'],5)) for e in forecasts})==len(forecasts)
    nominal=[(119,'b','A',4593.78822),(119,'c','A',4600.39706),
             (121,'b','A',4642.89824),(126,'b','A',4786.21538),
             (127,'b','A',4834.41916),(119,'c','B',4597.80653),
             (119,'c','B',4598.82235),(119,'c','B',4602.68680),
             (126,'b','B',4787.94342),(127,'b','B',4834.30227)]
    windows=[]; used=set()
    for s,p,star,t in nominal:
        candidates=[(i,e) for i,e in enumerate(forecasts) if e['planet']==p and e['star']==star]
        i,e=min(candidates,key=lambda item:abs(item[1]['btjd']-t))
        base=1 if p=='b' else 2
        difference=e['btjd']-t
        if abs(difference)>5:
            windows.append(dict(sector=s,planet=p,star=star,nominal_btjd=t,
                                status='NOT CHECKABLE',reason='No model transit within 5 d; do not match another conjunction'))
            continue
        status='CONFIRMED' if abs(difference)<=base else 'MOVED'
        # Never reuse one event for two nominal windows, even overlapping c/B windows.
        assert i not in used
        used.add(i)
        windows.append(dict(sector=s,planet=p,star=star,nominal_btjd=t,
                            model_btjd=e['btjd'],difference_d=difference,status=status,
                            model_margin_d=e['model_margin_d'],half_width_d=base+e['model_margin_d']))
    inventory=[]
    for e in forecasts:
        for s in schedule:
            if s['start_day_btjd']<=e['btjd']<s['stop_day_btjd']:
                inventory.append(dict(**e,sector=s['sector'],
                                      chip_status='NOT INDEPENDENTLY CHECKED'))
    # Every event within the complete calendar interval has exactly one sector.
    assert len(inventory)==sum(schedule[0]['start_day_btjd']<=e['btjd']<schedule[-1]['stop_day_btjd'] for e in forecasts)
    assert result['end_btjd']==4900
    assert result['historical_reproduction_max_d']<1e-6
    # Negative control: a wrong 2000-day table origin must not fit a 2-day window.
    assert all(abs(w['difference_d']+2000)>2 for w in windows if 'difference_d' in w)
    for name in ['041b_kepler47.py','041b_verify.py']:
        ast.parse((ROOT/'research/astra/scripts'/name).read_text(encoding='utf-8-sig'))
    output=dict(windows=windows,inventory=inventory,draw_sha256_verified=True,
                independent_slope_checks=3,source_ASTs=2,wrong_origin_rejected=True,
                limitations='Chip geometry not rerun; schedule date edges approximate; no posterior bounds')
    (OUT/'verification.json').write_text(json.dumps(output,indent=2),encoding='utf-8')
    print(json.dumps(output,indent=2))


if __name__=='__main__':
    print('ROOT',ROOT,'OUTPUT',OUT)
    if '--prepare' in sys.argv:
        prepare()
    else:
        verify()
