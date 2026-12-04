"""Extract a deliberately incomplete, non-scoring truth draft from saved sources.
Run with project venv and -B. No network, science packages or pipeline imports.
"""
import hashlib
import json
import re
from decimal import Decimal
from pathlib import Path
from bs4 import BeautifulSoup

ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'data/astra/047'
SUMMARY=ROOT/'research/astra/047-TRUTH-LIST-SUMMARY.md'
SYSTEMS=['Kepler-16','Kepler-34','Kepler-35','Kepler-38','Kepler-47',
         'Kepler-413','Kepler-453','Kepler-1647','Kepler-1661','PH1',
         'TOI-1338','2021 TESS system']
DISCOVERY=['1109.3432','1204.3955','1204.3955','1208.3712','1208.5489',
           '1401.7275','1409.1605','1512.00189','2001.02840','1210.3612',
           '2004.07783','2105.08614']

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(name,obj):
    (OUT/name).write_text(json.dumps(obj,indent=2,ensure_ascii=True)+'\n',encoding='utf-8',newline='\n')

def article(pid):
    soup=BeautifulSoup((OUT/f'papers/{pid}.html').read_text(encoding='utf-8'),'html.parser')
    for m in soup.find_all('math'): m.replace_with(m.get('alttext',''))
    return soup.find('article')

def value(cell):
    text=cell.get_text(' ',strip=True)
    nums=re.findall(r'[-+]?\d+(?:\.\d+)?',text)
    if not nums: return None
    assert len(nums)==2, 'Expected value and uncertainty'
    return Decimal(nums[0]),Decimal(nums[1])

def build():
    print('Workspace:',ROOT); print('Outputs:',OUT)
    metadata=json.loads((OUT/'metadata-all.json').read_text(encoding='utf-8'))
    meta={r['system']:r for r in metadata['systems']}
    assert set(meta)==set(SYSTEMS), 'Incomplete host metadata'
    assert all(r['status']=='COMPLETE' for r in meta.values()), 'Metadata request failed'
    soup=article('2404.18415')
    records=[]; missing=[]
    for rownum,row in enumerate(soup.find(id='S2.T1').find_all('tr'),1):
        cells=row.find_all(['td','th'])
        if not cells or not cells[0].get_text(strip=True).isdigit(): continue
        sector=int(cells[0].get_text(strip=True))
        v=value(cells[1])
        if v is None:
            missing.append(dict(system='TOI-1338',planet='b',sector=sector,
                status='UNRESOLVED',reason='Paper reports transit but omits measured timing due to damaged egress',
                source='https://arxiv.org/html/2404.18415#S2.T1',source_row=rownum))
            continue
        t,sigma=v; d,ds=value(cells[2])
        records.append(dict(system='TOI-1338',planet='b',host_component='primary',
            classification='MEASURED',btjd=float(t),sigma_d=float(sigma),duration_h=float(d),
            duration_sigma_h=float(ds),source_time_basis='BJD - 2457000',
            source_value=str(t),source_uncertainty=str(sigma),conversion_subtract_days='0',
            source='https://arxiv.org/html/2404.18415#S2.T1',source_row=rownum,
            source_row_key=f'sector {sector}',source_cells=[c.get_text(' ',strip=True) for c in cells],
            sector=sector,source_sha256=sha(OUT/'papers/2404.18415.html'),
            caveats=['Published direct-fit timing; Section III.4 discusses bias in sectors 62,65,68'] if sector in [62,65,68] else [],
            scoring_window=None,scoring_eligible=False))
    assert len(records)==9 and len(missing)==1
    forecasts=[]
    for rownum,row in enumerate(soup.find(id='S5.T3').find_all('tr'),1):
        cells=row.find_all(['td','th'])
        if not cells: continue
        if not re.match(r'^\d{4}\.\d+',cells[0].get_text(strip=True)): continue
        t,sigma=value(cells[0]); duration,duration_sigma=value(cells[3])
        btjd=t-Decimal(2000)
        forecasts.append(dict(system='TOI-1338',planet='b',host_component='primary',
            classification='PREDICTED',btjd=float(btjd),sigma_d=float(sigma),
            duration_h=float(duration),duration_sigma_h=float(duration_sigma),
            uncertainty_window_btjd=[float(btjd-sigma),float(btjd+sigma)],
            uncertainty_window_definition='Published plus/minus one sigma, not a scoring window',
            source_time_basis='BJD - 2455000',source_value=str(t),source_uncertainty=str(sigma),
            conversion_subtract_days='2000',source='https://arxiv.org/html/2404.18415#S5.T3',
            source_row=rownum,source_row_key=cells[1].get_text(' ',strip=True),
            source_cells=[c.get_text(' ',strip=True) for c in cells],
            source_sha256=sha(OUT/'papers/2404.18415.html'),scoring_window=None,scoring_eligible=False))
    assert len(forecasts)==27
    # Date-envelope membership only. CAOM MJD is not target-barycentric BJD.
    # No cadence, gap, core/flank or eclipse clearance is inferred here.
    def matches(rec):
        result=[]
        for obs in meta[rec['system']]['observations']:
            if obs.get('t_min') is None or obs.get('t_max') is None: continue
            lo=obs['t_min']-56999.5; hi=obs['t_max']-56999.5
            if lo<=rec['btjd']<=hi:
                result.append(dict(sector=obs['sector'],product=obs['provenance_name'],
                    obsid=obs['obsid'],date_envelope_only=True,
                    boundary_margin_d=min(rec['btjd']-lo,hi-rec['btjd'])))
        return result
    for rec in records+forecasts: rec['metadata_envelope_matches']=matches(rec)
    in_tess=[r for r in forecasts if r['metadata_envelope_matches']]
    outside=[r for r in forecasts if not r['metadata_envelope_matches']]
    systems=[]
    for name,pid in zip(SYSTEMS,DISCOVERY):
        systems.append(dict(system=name,planets=['b','c','d'] if name=='Kepler-47' else ['b'],
            status='INCOMPLETE',measured=sum(r['system']==name for r in records),
            predicted=sum(r['system']==name for r in in_tess),none_in_tess_established=False,
            discovery_source='https://arxiv.org/abs/'+pid,
            discovery_full_text_read=pid=='2004.07783',
            followup_search_complete=False,
            unresolved_reason='Full literature inventory, sector coverage and decoys not completed',
            mast_sectors=meta[name]['sectors'],mast_products=meta[name]['products']))
    truth=dict(schema_version=1,status='PARTIAL_NOT_SEALED',ready_for_scoring=False,
        never_show_to='Donnie before eye answers sealed',tree_node='3.2',
        scope='Brief 047, metadata and literature only',systems=systems,
        transits=records+in_tess,published_forecasts_outside_metadata_envelopes=outside,
        unresolved_published_transits=missing,decoys=[],decoy_status='DEFERRED',
        decoy_protocol_sha256=sha(ROOT/'research/astra/047-PROTOCOL.md'),
        limitations=['Only TOI-1338 discovery and Wang/Liu 2024 full paper text read',
            'No other system has a certified timing inventory; zero means not inventoried',
            'Metadata envelopes are not exact barycentric or cadence coverage',
            'No scoring window, binary eclipse exclusion or internal gap clearance available',
            'Measured source labels do not establish unbiased or exact timings',
            'No light curves opened; no orbit integrations; no independent reviewer'],
        full_text_read_sources=[dict(source='https://arxiv.org/html/2004.07783',
            coverage='Sections I to VI, Tables 1 to 6, references, captions and notes; images not inspected'),
            dict(source='https://arxiv.org/html/2404.18415',
            coverage='Sections I to V, Appendices A and B, Tables 1 to 3, references, captions and notes; images not inspected')])
    dump('truth-list.json',truth)
    lines=['# Known-planet truth draft, 047 / AS-047, node 3.2','',
        '**PARTIAL. Not sealed and not usable for scoring. Keep this package from Donnie.**','',
        'Counts below describe extracted entries, not the total number of transits in TESS.',
        'Zero entries never means NONE IN TESS. All twelve systems remain incomplete.','',
        '| System | MEASURED entries | PREDICTED entries in metadata date envelope | NONE IN TESS established |',
        '|---|---:|---:|---|']
    for r in systems: lines.append(f"| {r['system']} | {r['measured']} | {r['predicted']} | No |")
    lines+=['','## MAST metadata snapshot','',
        'CONFIRMED as returned catalogue rows. TESS and HLSP timeseries searched within 2 arcsec.',
        'Only single-light-curve file URLs counted; validation reports and multi-sector DVTs excluded.',
        'These are downloadable catalogue products, not an inventory of locally held files.',
        'Date envelopes do not establish observing cadence, gap clearance or usable light.','']
    for name in SYSTEMS:
        m=meta[name]
        lines.append(f"- {name}: sectors {', '.join(map(str,m['sectors']))}; products {', '.join(m['products'])}; {len(m['observations'])} light-curve metadata rows.")
    lines+=['','## Sources and confidence','',
        'Read in full as text, tables, notes and captions: Kostov et al. 2020, [TOI-1338 discovery](https://arxiv.org/html/2004.07783), Sections I to VI and Tables 1 to 6; Wang and Liu 2024, [TOI-1338 follow-up](https://arxiv.org/html/2404.18415), Sections I to V, Appendices A and B and Tables 1 to 3. Figures were not visually inspected.',
        'CONFIRMED: nine measured entries from Wang/Liu Table 1. One additional reported transit has no measured centre there. Section III.4 discusses timing bias in three measured entries. Predicted entries come from Table 3, with the published uncertainty retained. No scoring tolerance was chosen.',
        'UNCERTAIN: completeness for every system and suitability of all extracted windows. Other downloaded papers remain FETCHED_NOT_READ. The report lists the discovery sources and follow-up leads explicitly.',
        '','## Decoys and seal','',
        'Zero certified decoys. The fixed rule is in 047-PROTOCOL.md. Internal gaps, binary eclipse exclusions and the final core/flank scoring rule are missing. Generation is deferred, not silently weakened.',
        'Claude must check sources and complete the remaining evidence before a seal.',
        'Private source rows, errors, conversions and metadata matches are in data/astra/047/truth-list.json.',
        'Hashes establish identity only; the separate receipt file holds the truth and summary SHA256 values.','']
    SUMMARY.write_text('\n'.join(lines),encoding='utf-8',newline='\n')
    dump('hashes.json',dict(truth_list_sha256=sha(OUT/'truth-list.json'),summary_sha256=sha(SUMMARY),
        metadata_sha256=sha(OUT/'metadata-all.json'),protocol_sha256=sha(ROOT/'research/astra/047-PROTOCOL.md')))
    print('Measured',len(records),'predicted in envelopes',len(in_tess),'forecast outside envelopes',len(outside),'decoys',0)
    print('Metadata hosts',len(meta),'rows',sum(len(r['observations']) for r in meta.values()))
    print((OUT/'hashes.json').read_text(encoding='utf-8'))

if __name__=='__main__': build()
