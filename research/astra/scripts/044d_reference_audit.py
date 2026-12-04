"""Independent reference-denominator audit, no pipeline or scorer imports.

Uses only the locked clean trial metadata and clean 042d scoring receipts.
Never opens original mixed-population event journals or any new photometry.
Alternative denominator arithmetic is diagnostic, not a new scientific verdict.
"""
from collections import Counter
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'data/astra/044d'


def main():
    print('ROOT='+str(ROOT))
    print('OUTPUT='+str(OUT))
    files={}
    def read(relative):
        raw=(ROOT/relative).read_bytes()
        files[relative]=hashlib.sha256(raw).hexdigest()
        return json.loads(raw)
    package=read('data/astra/044b/package.json')
    locked=read('data/astra/044b/planets-trials.json')['trials']
    assert files['data/astra/044b/planets-trials.json']==package['artifacts']['planets-trials.json']
    keys=lambda r:(r['campaign'],r['trial'])
    planned={keys(r):r for r in locked}
    assert len(planned)==len(locked)==1237
    scored={}
    for campaign in ('g2','g3'):
        doc=read('data/astra/042d/planets-'+campaign+'-V0.json')
        assert doc['configs'][0]=='B'
        for r in doc['rows']:
            key=keys(r)
            assert key not in scored and key in planned
            assert r['star']==planned[key]['star'] and r['bin']==planned[key]['bin']
            scored[key]=r
    assert len(scored)==1086
    counts=Counter(r['bin'] for r in scored.values())
    attempts=Counter(r['bin'] for r in planned.values())
    hits=Counter(r['bin'] for r in scored.values() if r['real'][0])
    assert sum(hits.values())==521
    conditional=20*sum(hits[b]/counts[b] for b in range(5))
    all_attempts=20*sum(hits[b]/attempts[b] for b in range(5))
    reference=read('data/astra/042d/frozen-gate.json')
    assert abs(conditional-reference['results']['planets']['equal_bin_real_percent'])<1e-12
    missing=set(planned)-set(scored)
    history={h:dict(locked=sum(r['history']==h for r in planned.values()),
                   scored=sum(planned[k]['history']==h for k in scored),
                   absent=sum(planned[k]['history']==h for k in missing))
             for h in ('fresh','pilot')}
    result=dict(status='STOP_REFERENCE_DENOMINATOR_REQUIRES_REVIEW',
        locked_trials=len(planned),scored_reference_trials=len(scored),
        absent_reference_trials=len(missing),real_caught=sum(hits.values()),
        conditional_reference_percent=conditional,
        diagnostic_missing_as_failure_percent=all_attempts,
        relative_decrease_percent=100*(conditional-all_attempts)/conditional,
        history=history,
        bins=[dict(bin=b,locked=attempts[b],scored=counts[b],caught=hits[b],
                   absent=attempts[b]-counts[b]) for b in range(5)],
        reason='PREREG retains 1237 reference trials and says neither availability nor pilot history filters these denominators; archived recipe B scores only 1086. Do not silently drop 151 or count them as failed detections.',
        limitation='No missing outcome was invented. Missing-as-failure arithmetic is diagnostic only. Does not re-interpret the historical P verdict.',
        input_sha256=files)
    (OUT/'reference-audit.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k!='input_sha256'},indent=2))


if __name__=='__main__':main()
