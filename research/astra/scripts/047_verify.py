"""Independent raw-HTML table extraction and draft safety checks, counts only."""
import copy
import hashlib
import json
import re
from decimal import Decimal
from html import unescape
from pathlib import Path

ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'data/astra/047'

def raw_table(pid,ident):
    raw=(OUT/f'papers/{pid}.html').read_text(encoding='utf-8')
    figure=re.search(r'<figure\b[^>]*\bid="'+re.escape(ident)+r'"[\s\S]*?</figure>',raw).group()
    rows=[]
    for tr in re.findall(r'<tr\b[^>]*>([\s\S]*?)</tr>',figure):
        cells=re.findall(r'<t[dh]\b[^>]*>([\s\S]*?)</t[dh]>',tr)
        parsed=[]
        for cell in cells:
            maths=re.findall(r'<math\b[^>]*\balttext="([^"]*)"',cell)
            parsed.append(unescape(maths[0]) if maths else unescape(re.sub('<[^>]+>','',cell)).strip())
        rows.append(parsed)
    return rows

def pair(text):
    parts=text.split(r'\pm')
    if len(parts)!=2: return None
    return tuple(Decimal(x.strip()) for x in parts)

def verify_rows(truth):
    measured={int(row[0]):pair(row[1]) for row in raw_table('2404.18415','S2.T1')
              if row and row[0].isdigit() and pair(row[1])}
    actual=[r for r in truth['transits'] if r['classification']=='MEASURED']
    assert len(actual)==len(measured)==9
    for r in actual:
        t,sigma=measured[r['sector']]
        assert Decimal(str(r['btjd']))==t
        assert Decimal(str(r['sigma_d']))==sigma
    predicted=[pair(row[0]) for row in raw_table('2404.18415','S5.T3') if row and pair(row[0])]
    actual=[r for r in truth['transits'] if r['classification']=='PREDICTED']+truth['published_forecasts_outside_metadata_envelopes']
    assert len(actual)==len(predicted)==27
    wanted={(t+Decimal(2455000)-Decimal(2457000),s) for t,s in predicted}
    assert {(Decimal(str(r['btjd'])),Decimal(str(r['sigma_d']))) for r in actual}==wanted
    assert len({(r['system'],r['planet'],r['btjd']) for r in truth['transits']})==len(truth['transits'])

def require_scoring_ready(truth):
    if truth.get('status')!='SEALED' or not truth.get('ready_for_scoring'):
        raise ValueError('Unsealed truth draft')
    if not truth['transits'] or len(truth['decoys'])!=len(truth['transits']):
        raise ValueError('Missing paired decoys')
    if any(r['status']=='INCOMPLETE' for r in truth['systems']):
        raise ValueError('Incomplete system inventory')
    if any(not r.get('scoring_eligible') or not r.get('scoring_window') for r in truth['transits']):
        raise ValueError('Undefined scoring windows')

def main():
    truth=json.loads((OUT/'truth-list.json').read_text(encoding='utf-8'))
    verify_rows(truth)
    checks=['Independent raw HTML matches nine measured timings and uncertainties',
            'Independent JD arithmetic matches 27 published forecasts',
            'No duplicate system/planet/centre entries']
    mutant=copy.deepcopy(truth); mutant['transits'][0]['btjd']+=1
    try: verify_rows(mutant)
    except AssertionError: checks.append('Wrong transit centre mutation refused')
    else: raise AssertionError('Mutation survived')
    mutant=copy.deepcopy(truth); mutant['transits'][0]['sigma_d']*=2
    try: verify_rows(mutant)
    except AssertionError: checks.append('Wrong uncertainty mutation refused')
    else: raise AssertionError('Mutation survived')
    for name,obj in [('current draft',truth),('false seal',dict(truth,status='SEALED',ready_for_scoring=True))]:
        try: require_scoring_ready(obj)
        except ValueError: checks.append('Scoring gate refuses '+name)
        else: raise AssertionError('Incomplete truth accepted')
    hashes=json.loads((OUT/'hashes.json').read_text(encoding='utf-8'))
    for key,path in [('truth_list_sha256',OUT/'truth-list.json'),
                     ('summary_sha256',ROOT/'research/astra/047-TRUTH-LIST-SUMMARY.md'),
                     ('metadata_sha256',OUT/'metadata-all.json'),
                     ('protocol_sha256',ROOT/'research/astra/047-PROTOCOL.md')]:
        assert hashlib.sha256(path.read_bytes()).hexdigest()==hashes[key]
    checks.append('Four artifact hashes match')
    metadata=json.loads((OUT/'metadata-all.json').read_text(encoding='utf-8'))
    assert len(metadata['systems'])==12
    assert all(r['status']=='COMPLETE' for r in metadata['systems'])
    assert all(not r['unresolved_sector_rows'] for r in metadata['systems'])
    checks.append('Twelve completed metadata queries and no unresolved sector tokens')
    result=dict(status='PASS_FOR_PARTIAL_DRAFT_ONLY',checks=checks,
                measured=9,forecasts_total=27,decoys=0,scoring_refused=True,
                exclusions=['No science runtime tests','No independent human or agent review',
                            'No complete literature review','No cadence coverage certification'])
    (OUT/'verification.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8',newline='\n')
    print(json.dumps(result,indent=2))

if __name__=='__main__': main()
