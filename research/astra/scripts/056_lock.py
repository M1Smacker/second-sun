"""Seal the executable plan after synthetic checks, before any real brightness."""
import hashlib
import json
from pathlib import Path
from datetime import datetime,timezone

HERE=Path(__file__).resolve().parent
OUT=HERE.parents[2]/'data/astra/056'


def read(p):
    return json.loads(p.read_text(encoding='utf-8'))


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    if (OUT/'started.json').exists() or (OUT/'runs').exists():
        raise RuntimeError('No reseal after brightness')
    checks=read(OUT/'grader-checks.json')
    assert checks['failures']==checks['errors']==0
    synthetic=read(OUT/'synthetic-qualification.json')
    assert all(a['credited']==1 and a['matching_score']>=12 and a['zero_raw_prep_and_box_identity'] for a in synthetic['arms'])
    assert synthetic['no_real_light_opened'] and synthetic['alias_true_period_recovered']
    split=read(OUT/'split-sha256.json')
    assert sha(OUT/'split.json')==split['sha256']
    files=list(HERE.glob('056*.py'))+[HERE/'056-README.md',HERE/'056_launch.ps1']
    sources={str(p.relative_to(HERE)):sha(p) for p in files}
    # Include all exact copied source bytes; no write after this seal.
    sources.update({str(p.relative_to(HERE)):sha(p) for p in (HERE/'056_engine').glob('*.py')})
    plan=dict(version='056-v1',utc=datetime.now(timezone.utc).isoformat(),split_sha256=split['sha256'],sources=sources,
              evidence={n:sha(OUT/n) for n in ('source-pins.json','scope.json','preparation.json','grader-checks.json','synthetic-qualification.json')},
              nominal_review_rate='3/35 per sign, vetted event items, same ceiling for stock and combined',
              easy_gate='six first DEV hosts, both signs, single 3h nominal20 plant, matching stock score >=12 at frozen cut',
              trial_order=['DEV controls','DEV easy gate','DEV weak plants','CHECK controls','CHECK weak plants'],
              comparison='047 scoped-stock plus fixed automatic event vetting; not full production Tier 1',
              generator_difference='Independent 047B circular primary timings, but boxes of 3 to24h instead of disk-overlap profiles',
              forecast_difference='Predictions persisted before held reads in one process, not separate original CLI processes',
              workload=dict(processes=1,numba_threads=2,priority='BELOW_NORMAL',ram_floor_gib=3),
              protected_inputs='No known-system light, G1, Fence B, K or key files')
    with (OUT/'plan.json').open('x',encoding='utf-8') as f:
        json.dump(plan,f,sort_keys=True,indent=2,allow_nan=False)
    print(json.dumps(dict(plan_sha256=sha(OUT/'plan.json'),split_sha256=split['sha256'],sources=len(sources)),sort_keys=True))


if __name__=='__main__':
    main()
