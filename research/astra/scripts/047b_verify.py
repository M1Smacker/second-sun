"""Independent source-table arithmetic and refusal checks, counts-only stdout.
Run with project venv python -B. No pipeline, light or network access.
"""
import copy
import hashlib
import json
import re
from decimal import Decimal
from html import unescape
from pathlib import Path

ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'data/astra/047b'

def raw_rows(pid,ident):
    raw=(OUT/f'papers/{pid}.html').read_text(encoding='utf-8')
    figure=re.search(r'<figure\b[^>]*\bid="'+re.escape(ident)+r'"[\s\S]*?</figure>',raw).group()
    result=[]
    for n,tr in enumerate(re.findall(r'<tr\b[^>]*>([\s\S]*?)</tr>',figure),1):
        cells=[]
        for cell in re.findall(r'<t[dh]\b[^>]*>([\s\S]*?)</t[dh]>',tr):
            # A cell can contain plain digits with only the plus/minus in MathML.
            # Keep text outside each math element as well as its alttext.
            cell=re.sub(r'<math\b[^>]*\balttext="([^"]*)"[^>]*>[\s\S]*?</math>',lambda m:unescape(m[1]),cell)
            cells.append(unescape(re.sub('<[^>]+>','',cell)).strip())
        result.append((n,cells))
    return result

def pair(text):
    p=text.split(r'\pm')
    if len(p)!=2: return None
    try: return tuple(Decimal(x.strip()) for x in p)
    except Exception: return None

def verify(t):
    # Raw source regex, independent of producer BeautifulSoup extraction.
    raw=(OUT/'papers/2310.07527.html').read_text(encoding='utf-8')
    p=next(p for p in re.findall(r'<p\b[^>]*>[\s\S]*?</p>',raw)
           if 'We run the analysis on' in p and 'mid-times' in p)
    equations=[unescape(x) for x in re.findall(r'<math\b[^>]*\balttext="([^"]*)"',p)]
    pairs=[pair(x.replace(r'\,','')) for x in equations]
    pairs=[x for x in pairs if x and x[0]>Decimal(2400000)]
    assert len(pairs)==2
    actual=[r for r in t['transits'] if r['system']=='2021 TESS system']
    assert len(actual)==2
    for r,(jd,sigma) in zip(actual,pairs):
        assert Decimal(str(r['btjd']))+Decimal(2457000)==jd
        assert Decimal(str(r['sigma_d']))==sigma
        assert r['source_sha256']==hashlib.sha256((OUT/'papers/2310.07527.html').read_bytes()).hexdigest()
    specs=[('2105.08614','S5.T7','2021 TESS system',1),
           ('2004.07783','S6.T6','TOI-1338',0),('1904.07255','S7.T10','Kepler-47',0)]
    for pid,ident,system,column in specs:
        wanted={}; family=None; planet='b'
        for number,cells in raw_rows(pid,ident):
            joined=' '.join(c for c in cells if c).strip()
            m=re.fullmatch(r'Family\s+([1-6])',joined)
            if m: family=int(m[1])
            if joined=='Inner Planet': planet='b'
            if joined=='Middle Planet': planet='d'
            if joined=='Outer Planet': planet='c'
            if len(cells)>column and (v:=pair(cells[column])):
                wanted[number]=(v,planet,family)
        claims=[r for r in t['additional_published_forecast_claims'] if r['system']==system]
        assert len(claims)==len(wanted)
        for r in claims:
            (time,error),planet,family=wanted[r['source_row']]
            assert Decimal(str(r['btjd']))+Decimal(2457000)==time+Decimal(2455000)
            assert Decimal(str(r['sigma_d']))==error
            assert r['planet']==planet and r['family']==family
        if system=='Kepler-47':
            assert {p:sum(r['planet']==p for r in claims) for p in ['b','c','d']}=={'b':61,'c':10,'d':16}
        if system=='2021 TESS system':
            assert {f:sum(r['family']==f for r in claims) for f in range(1,7)}=={1:8,2:10,3:10,4:10,5:8,6:8}
    # Independent inherited Wang/Liu table checks.
    rows={int(c[0]):pair(c[1]) for _,c in raw_rows('2404.18415','S2.T1')
          if c and c[0].isdigit() and pair(c[1])}
    measured=[r for r in t['transits'] if r['system']=='TOI-1338' and r['classification']=='MEASURED']
    assert len(measured)==len(rows)==9
    for r in measured:
        time,error=rows[r['sector']]
        assert Decimal(str(r['btjd']))==time and Decimal(str(r['sigma_d']))==error
    forecasts=[pair(c[0]) for _,c in raw_rows('2404.18415','S5.T3') if c and pair(c[0])]
    actual=[r for r in t['transits'] if r['system']=='TOI-1338' and r['classification']=='PREDICTED']+t['published_forecasts_outside_metadata_envelopes']
    assert len(forecasts)==len(actual)==27
    assert {(Decimal(str(r['btjd']))+Decimal(2000),Decimal(str(r['sigma_d']))) for r in actual}==set(forecasts)
    assert len({(r['system'],r['planet'],r['btjd']) for r in t['transits']})==len(t['transits'])

def scoring_gate(t):
    if t.get('status')!='SEALED' or not t.get('ready_for_scoring'): raise ValueError('Unsealed')
    if any(s['status']!='COMPLETE' for s in t['systems']): raise ValueError('Incomplete literature inventory')
    if not t['transits'] or len(t['decoys'])!=len(t['transits']): raise ValueError('Missing paired decoys')
    if any(not r.get('scoring_eligible') or not r.get('scoring_window') for r in t['transits']): raise ValueError('Undefined windows')

def main():
    print('Private output:',OUT)
    t=json.loads((OUT/'truth-list.json').read_text(encoding='utf-8'))
    verify(t)
    checks=['Raw source independently matches two new measured centres and uncertainties',
            'Raw tables and JD arithmetic independently match 180 additional forecast claims',
            'Planet and alternative-family assignments independently match raw table headings',
            'Nine inherited measured and 27 inherited forecast values match raw Wang/Liu tables',
            'Extracted transit list has no duplicate system/planet/centre entries']
    for label,key in [('wrong measured centre','btjd'),('wrong measured uncertainty','sigma_d'),('wrong source hash','source_sha256')]:
        mutant=copy.deepcopy(t); rec=next(r for r in mutant['transits'] if r['system']=='2021 TESS system')
        rec[key]=rec[key]+1 if key!='source_sha256' else 'wrong'
        try: verify(mutant)
        except AssertionError: checks.append('Mutation refused: '+label)
        else: raise AssertionError('Mutation survived: '+label)
    mutant=copy.deepcopy(t); next(r for r in mutant['additional_published_forecast_claims'] if r['system']=='Kepler-47')['planet']='c'
    try: verify(mutant)
    except AssertionError: checks.append('Mutation refused: wrong planet assignment')
    else: raise AssertionError('Planet mutation survived')
    mutant=copy.deepcopy(t); next(r for r in mutant['additional_published_forecast_claims'] if r['system']=='2021 TESS system')['family']=None
    try: verify(mutant)
    except AssertionError: checks.append('Mutation refused: missing orbital family')
    else: raise AssertionError('Family mutation survived')
    for label,obj in [('current draft',t),('false seal',dict(t,status='SEALED',ready_for_scoring=True))]:
        try: scoring_gate(obj)
        except ValueError: checks.append('Scoring gate refuses '+label)
        else: raise AssertionError('Incomplete truth accepted')
    hashes=json.loads((OUT/'hashes.json').read_text(encoding='utf-8'))
    for name,h in hashes.items(): assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==h
    checks.append('Seven artifact hashes match')
    m=json.loads((OUT/'inherited-metadata-all.json').read_text(encoding='utf-8'))
    assert len(m['systems'])==12 and all(s['status']=='COMPLETE' and not s['unresolved_sector_rows'] for s in m['systems'])
    assert sum(len(s['observations']) for s in m['systems'])==659
    # Confirm the source-model absence interval brackets every saved observing envelope.
    s=next(s for s in m['systems'] if s['system']=='Kepler-1661')
    assert all(57023.5<r['t_min']<=r['t_max']<67852 for r in s['observations']) # Conservative MJD bounds inside the source's non-transiting interval.
    checks.append('Metadata: twelve COMPLETE queries, 659 rows, no unresolved sectors; absence interval brackets saved dates')
    assert all(not s['none_in_tess_established'] for s in t['systems'])
    result=dict(status='PASS_FOR_PARTIAL_DRAFT_ONLY',checks=checks,
                measured=11,predicted=10,additional_source_claims=180,decoys=0,
                scoring_refused=True,exclusions=['No complete literature census','No cadence or scene certification',
                    'No independent reviewer','No detector or science runtime tests'])
    (OUT/'verification.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8',newline='\n')
    print(json.dumps(result,indent=2))

if __name__=='__main__': main()
