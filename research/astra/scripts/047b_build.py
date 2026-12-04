"""Continue the private truth draft without opening any light curves.

Run: project venv python -B research/astra/scripts/047b_build.py
This is extraction and evidence bookkeeping, not a sealed scoring key.
"""
import copy
import hashlib
import json
import re
from decimal import Decimal
from pathlib import Path
from bs4 import BeautifulSoup

ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'data/astra/047b'
PAPERS=OUT/'papers'
SUMMARY=ROOT/'research/astra/047b-TRUTH-LIST-SUMMARY.md'
FULL_NEW={'2105.08614','2310.07527','2001.02840','1904.07255'}
FULL_INHERITED={'2004.07783','2404.18415'}
DISCOVERY={
    'Kepler-16':'1109.3432','Kepler-34':'1204.3955','Kepler-35':'1204.3955',
    'Kepler-38':'1208.3712','Kepler-47':'1208.5489','Kepler-413':'1401.7275',
    'Kepler-453':'1409.1605','Kepler-1647':'1512.00189','Kepler-1661':'2001.02840',
    'PH1':'1210.3612','TOI-1338':'2004.07783','2021 TESS system':'2105.08614'}

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(name,obj):
    (OUT/name).write_text(json.dumps(obj,indent=2,ensure_ascii=True)+'\n',encoding='utf-8',newline='\n')
def article(pid):
    a=BeautifulSoup((PAPERS/f'{pid}.html').read_bytes(),'html.parser').find('article')
    assert a is not None
    for m in a.find_all('math'): m.replace_with(m.get('alttext',m.get_text(' ',strip=True)))
    return a
def rows(pid,ident):
    return [(i,[c.get_text(' ',strip=True) for c in tr.find_all(['td','th'])])
            for i,tr in enumerate(article(pid).find(id=ident).find_all('tr'),1)]
def pair(cell):
    match=re.fullmatch(r'\s*([-+]?\d+(?:\.\d+)?)\s*\\pm\s*(\d+(?:\.\d+)?)\s*',cell)
    if not match: return None
    return tuple(Decimal(x) for x in match.groups())
def metadata_matches(rec,meta):
    found=[]
    for obs in meta[rec['system']]['observations']:
        if obs.get('t_min') is None or obs.get('t_max') is None: continue
        # MJD catalogue envelopes only, never claim a barycentric cadence match.
        lo=obs['t_min']-56999.5; hi=obs['t_max']-56999.5
        sig=rec.get('sigma_d') or 0
        if rec['btjd']+sig>=lo and rec['btjd']-sig<=hi:
            found.append(dict(sector=obs['sector'],product=obs['provenance_name'],
                              obsid=obs['obsid'],date_envelope_only=True,
                              centre_inside=lo<=rec['btjd']<=hi,
                              boundary_margin_d=min(rec['btjd']-lo,hi-rec['btjd'])))
    return found

def forecast_claims(meta):
    specs=[('2105.08614','S5.T7','2021 TESS system'),
           ('2004.07783','S6.T6','TOI-1338'),
           ('1904.07255','S7.T10','Kepler-47')]
    claims=[]
    for pid,ident,system in specs:
        family=None; planet='b'
        for rownum,cells in rows(pid,ident):
            if not cells: continue
            joined=' '.join(c for c in cells if c).strip()
            if re.fullmatch(r'Family [1-6]',joined): family=int(joined[-1]); continue
            if joined in ['Inner Planet','Middle Planet','Outer Planet']:
                planet={'Inner Planet':'b','Middle Planet':'d','Outer Planet':'c'}[joined]; continue
            timecol=1 if pid=='2105.08614' else 0
            if len(cells)<=timecol or not (v:=pair(cells[timecol])): continue
            t,s=v; component=cells[0] if pid=='2105.08614' else 'primary'
            rec=dict(system=system,planet=planet,host_component=component,
                     classification='PREDICTED',btjd=float(t-Decimal(2000)),sigma_d=float(s),
                     source_time_basis='BJD - 2455000',source_value=str(t),source_uncertainty=str(s),
                     conversion_subtract_days='2000',source='https://arxiv.org/html/'+pid+'#'+ident,
                     source_row=rownum,source_cells=cells,source_sha256=sha(PAPERS/f'{pid}.html'),
                     source_full_text_read=pid in FULL_NEW|FULL_INHERITED,
                     family=family,scoring_eligible=False,scoring_window=None,
                     acceptance='SOURCE_CLAIM_ONLY_PENDING_RECONCILIATION',
                     uncertainty_window_btjd=[float(t-2000-s),float(t-2000+s)])
            rec['metadata_envelope_matches']=metadata_matches(rec,meta)
            rec['caveats']=[]
            if family:
                assert family in range(1,7)
                rec['caveats'].append('Alternative orbital family, not an additional observed event')
                rec['caveats'].append('2023 RV follow-up gives different orbital parameters; no preferred transit forecast adopted here')
            if pid=='1904.07255':
                rec['caveats'].append('2019 timing source read in full; 2012 discovery and later follow-up inventory incomplete')
                d=pair(cells[-1]); assert d is not None
                rec['duration_h']=float(d[0]); rec['duration_sigma_h']=float(d[1])
                rec['source_sentence']='The uncertainties on these quantities were estimated using sets of initial conditions drawn from the posterior samples of solutions found from the DE-MCMC run, and are given in Table 10.'
            claims.append(rec)
    return claims

def measured_pair(meta):
    pid='2310.07527'; a=article(pid)
    # Exact source paragraph, with time values read only from private paper text.
    paragraph=next(p.get_text(' ',strip=True) for p in a.find_all('p')
                   if 'We run the analysis on' in p.get_text() and 'mid-times' in p.get_text())
    matches=re.findall(r'(2\\,\d{3}\\,\d{3}\.\d+)\\pm\s*(0\.\d+)',paragraph)
    assert len(matches)==2
    records=[]
    for index,(raw,sigma) in enumerate(matches,1):
        t=Decimal(raw.replace('\\,','')); s=Decimal(sigma)
        r=dict(system='2021 TESS system',planet='b',host_component=['primary','secondary'][index-1],
               classification='MEASURED',btjd=float(t-Decimal(2457000)),sigma_d=float(s),sector=21,
               source_time_basis='BJD',source_value=str(t),source_uncertainty=str(s),
               source_time_scale='BJD as printed; TDB versus UTC not explicitly stated in the cited paragraph',
               conversion_subtract_days='2457000',source='https://arxiv.org/html/'+pid+'#S4.SS4',
               source_row_key=f'Section 4.4, paragraph beginning We run the analysis, time {index}',
               source_sentence=paragraph,source_sha256=sha(PAPERS/f'{pid}.html'),
               scoring_eligible=False,scoring_window=None,
               caveats=['Published ELC fit and posterior one-sigma error, footnote 5',
                        'Both entries belong to one conjunction, not two orbital cycles'])
        r['metadata_envelope_matches']=metadata_matches(r,meta)
        assert any(m['sector']==21 and m['centre_inside'] for m in r['metadata_envelope_matches'])
        records.append(r)
    return records

def build():
    print('Workspace:',ROOT,'\nPrivate output:',OUT)
    meta0=json.loads((OUT/'inherited-metadata-all.json').read_text(encoding='utf-8'))
    meta={r['system']:r for r in meta0['systems']}
    truth=json.loads((OUT/'inherited-truth-list.json').read_text(encoding='utf-8'))
    truth['schema_version']=2
    truth['scope']='047b continuation; metadata and literature only; incomplete inventory'
    truth['transits'] += measured_pair(meta)
    claims=forecast_claims(meta)
    k47=[copy.deepcopy(r) for r in claims if r['system']=='Kepler-47' and r['metadata_envelope_matches']]
    for r in k47:
        r['acceptance']='EXTRACTED_PUBLISHED_PREDICTION_ONLY_NOT_SCORING_READY'
        r['caveats'].append('One-sigma centre envelope intersection, not certified full event or flank coverage')
    truth['transits'] += k47
    truth['additional_published_forecast_claims']=claims
    truth['source_claims_are_not_additional_unique_truth_windows']=True
    # Preserve rather than silently revise the inherited source measurements.
    truth['inherited_truth_sha256']=sha(OUT/'inherited-truth-list.json')
    truth['metadata_sha256']=sha(OUT/'inherited-metadata-all.json')
    truth['decoy_protocol_sha256']=sha(ROOT/'research/astra/047-PROTOCOL.md')
    truth['ready_for_scoring']=False; truth['status']='PARTIAL_NOT_SEALED'
    truth['decoy_status']='DEFERRED_MISSING_GAPS_ECLIPSE_EXCLUSIONS_SCORING_CONTRACT'
    truth['decoys']=[]
    # This is affirmative source-model evidence, not an empirical observation of absence.
    text=article('2001.02840').get_text(' ',strip=True)
    sentence='Thus no transits are expected during the TESS Primary Mission.'
    assert sentence in text
    absence=dict(system='Kepler-1661',planet='b',classification='NONE IN TESS',
        evidence_level='PREDICTED_BY_DISCOVERY_MODEL_NOT_EMPIRICALLY_MEASURED',
        source='https://arxiv.org/html/2001.02840#S5',source_sentence=sentence,
        source_sha256=sha(PAPERS/'2001.02840.html'),
        source_scope='Primary Mission explicitly; extrapolation to archived extensions is conditional on published transitability interval',
        next_transit_cycle_year=2045,last_transit_cycle_year=2014,
        table='Table 5 and Section IV.2.2',
        literature_complete=False,scoring_eligible=False)
    truth['source_supported_absences']=[absence]
    # Preserve all relevant table rows so an independent reviewer can audit the interval.
    dump('kepler1661-prediction-table.json',rows('2001.02840','S5.T5'))
    for s in truth['systems']:
        name=s['system']; pid=DISCOVERY[name]
        s['measured']=sum(r['system']==name and r['classification']=='MEASURED' for r in truth['transits'])
        s['predicted']=sum(r['system']==name and r['classification']=='PREDICTED' for r in truth['transits'])
        s['discovery_full_text_read']=pid in FULL_NEW|FULL_INHERITED
        s['discovery_read_provenance']='047b' if pid in FULL_NEW else ('inherited 047 ledger' if pid in FULL_INHERITED else 'NOT_COMPLETED')
        s['additional_forecast_claims']=sum(r['system']==name for r in claims)
        s['additional_forecast_claims_in_envelopes']=sum(r['system']==name and bool(r['metadata_envelope_matches']) for r in claims)
        s['source_supported_none_in_tess']=name=='Kepler-1661'
        s['none_in_tess_established']=False # Comprehensive current-literature certificate remains absent.
        s['status']='INCOMPLETE'; s['followup_search_complete']=False
        s['unresolved_reason']='Literature completeness and/or reconciliation, cadence windows and decoys not certified'
    truth['full_text_read_sources'] += [dict(source='https://arxiv.org/html/'+pid,
        coverage={'2105.08614':'Entire article Sections I to V, Tables 1 to 25, references, captions, notes and appendix tables; figure images not inspected',
                  '2310.07527':'Entire article Sections 1 to 5, Tables 1 and 2, Appendix A, references, captions and footnotes; figure images not inspected',
                  '1904.07255':'Entire article Sections I to VII, Tables 1 to 11, Appendix A, references, captions and notes; figure images not inspected',
                  '2001.02840':'Entire article Sections I to V, Appendix A, Tables 1 to 5, references, captions and notes; figure images not inspected'}[pid],
        provenance='047b producer reading, not independent review') for pid in sorted(FULL_NEW)]
    truth['limitations']=[
        'Twelve systems are still INCOMPLETE; no comprehensive NONE IN TESS certification',
        'Two 047 full readings inherited; four additional full text readings in 047b',
        'Full reading and current follow-up searches not completed for every system',
        'Additional source claims include obsolete or alternative forecasts and possible duplicates of measured events',
        'Metadata date envelopes do not certify target-barycentric times, gaps, flags, cadence or scoring coverage',
        'No new light curve, FITS, orbit integration, threshold tuning or search performed',
        'No certified decoys, final scoring windows or independent scientific review']
    dump('truth-list.json',truth)
    # Full table inventory for every successfully fetched paper, including sources not yet read.
    inventory=[]
    table_inventory=[]
    for path in sorted(PAPERS.glob('*.html')):
        pid=path.stem; a=article(pid)
        status='READ_IN_FULL_THIS_CONTINUATION' if pid in FULL_NEW else ('INHERITED_FULL_READ_047' if pid in FULL_INHERITED else 'FETCHED_NOT_READ_IN_FULL')
        if pid=='2111.08235': status='PARTIAL_TRUNCATED_DISPLAY_NOT_FULL'
        inventory.append(dict(paper=pid,url='https://arxiv.org/html/'+pid,sha256=sha(path),
                              bytes=path.stat().st_size,read_status=status,
                              headings=[h.get_text(' ',strip=True) for h in a.select('.ltx_title')]))
        for table in a.select('figure.ltx_table'):
            caption=table.find('figcaption')
            if caption and 'transit' in caption.get_text().lower():
                table_inventory.append(dict(paper=pid,id=table.get('id'),caption=caption.get_text(' ',strip=True),
                    read_status=status,rows=[[c.get_text(' ',strip=True) for c in tr.find_all(['td','th'])] for tr in table.find_all('tr')]))
    dump('source-inventory.json',inventory); dump('transit-table-inventory.json',table_inventory)
    lines=['# Known-planet truth draft, 047b / AS-047b, node 3.2','',
        '**PARTIAL. Do not seal or score. Keep from Donnie until eye answers are sealed.**','',
        'These are extracted entries, not a complete inventory of all TESS transits.',
        'Zero entries mean UNRESOLVED. One source-model absence is recorded separately.',
        'MEASURED means a published fitted centre, not guaranteed unbiased timing.','',
        '| System | MEASURED | PREDICTED entries | Additional forecast claims / envelope overlaps | Source-model NONE IN TESS |',
        '|---|---:|---:|---:|---|']
    for s in truth['systems']:
        lines.append(f"| {s['system']} | {s['measured']} | {s['predicted']} | {s['additional_forecast_claims']} / {s['additional_forecast_claims_in_envelopes']} | {'Conditional' if s['source_supported_none_in_tess'] else 'Not established'} |")
    lines += ['', '## Metadata availability', '',
              'Inherited MAST catalogue snapshot, not a local file inventory or cadence coverage test.']
    for s in truth['systems']:
        m=meta[s['system']]
        lines.append(f"- {s['system']}: sectors {', '.join(map(str,m['sectors']))}; products {', '.join(m['products'])}; {len(m['observations'])} metadata rows.")
    lines += ['', '## Full readings', '']
    for src in truth['full_text_read_sources']:
        lines.append(f"- [{src['source'].rsplit('/',1)[-1]}]({src['source']}): {src['coverage']}. {'Inherited from 047.' if 'provenance' not in src else 'Read during 047b.'}")
    lines += ['', '## Limits', '',
        'All twelve literature inventories remain incomplete. Other fetched papers and exact read states are recorded privately. The Kepler-16 discovery HTML returns 404.',
        'The 2021 TESS system has two precise measured timings in the 2023 follow-up. Its older forecasts are alternative family claims, and the follow-up reports different orbital parameters. They are not independent truth events.',
        'Kepler-1661 has affirmative published model evidence against present-era TESS transits. This is conditional on that source model and an incomplete follow-up search.',
        'Additional TOI-1338 forecasts may duplicate measured or newer predicted events; they remain source claims pending reconciliation.',
        'Six Kepler-47 predictions are represented in both the source-claim ledger and the extracted transit list. Count them once. Their source is read in full; coverage and current-literature completeness remain unresolved.',
        'Zero certified decoys: internal gaps, binary eclipse exclusions and a final core/flank scoring contract are missing. The fixed 047 rule is unchanged.',
        'Private times, exact source passages, tables, row keys, uncertainties and conflicts are only under data/astra/047b/.',
        'Hashes prove byte identity only. Claude must independently review the science before any seal.', '']
    SUMMARY.write_text('\n'.join(lines),encoding='utf-8',newline='\n')
    hashes={str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in [OUT/'truth-list.json',OUT/'inherited-metadata-all.json',OUT/'source-inventory.json',OUT/'transit-table-inventory.json',OUT/'kepler1661-prediction-table.json',SUMMARY,ROOT/'research/astra/047-PROTOCOL.md']}
    dump('hashes.json',hashes)
    print('Metadata systems',len(meta),'rows',sum(len(m['observations']) for m in meta.values()))
    print('Measured',sum(s['measured'] for s in truth['systems']),'predicted',sum(s['predicted'] for s in truth['systems']),'decoys',len(truth['decoys']))
    for s in truth['systems']: print(s['system'],s['measured'],s['predicted'],s['additional_forecast_claims'],s['additional_forecast_claims_in_envelopes'])

if __name__=='__main__': build()
