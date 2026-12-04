"""Independent synthetic handoff: never imports or executes 044e."""
from collections import Counter
import hashlib,json,re

def digest(x):return hashlib.sha256(x).hexdigest()
def classify(expected, raw_artifacts, receipt, results):
    # expected keys are validated source/geometry combinations, not discovered filenames.
    if len(expected)!=len(set(expected)):raise ValueError('ambiguous expectation')
    lock=receipt['artifacts']
    if set(expected)!=set(lock) or set(expected)!=set(raw_artifacts):
        return 'UNVERIFIED_PAIRED_ARTIFACTS'
    if any(not re.fullmatch('[0-9a-f]{64}',lock[k]) or digest(raw_artifacts[k])!=lock[k] for k in expected):
        return 'UNVERIFIED_PAIRED_ARTIFACTS'
    if not results.get('score_materialized') or not results.get('reference_comparison_complete'):
        return 'UNVERIFIED_SCORES'
    if type(results.get('historical_stock_differences')) is not int or results['historical_stock_differences'] != 0:
        return 'REFERENCE_MISMATCH'
    if any(not results.get(k) for k in ('short_matrix_complete','population_alarm_checks_complete','phase_analysis_complete')):
        return 'PAIRED_BENCHMARK_ONLY'
    # No scientific adopt/killed verdict is inferred even with complete checks:
    # the owner compares the actual fixed metrics and gates.
    return 'READY_FOR_HUMAN_VERDICT'

def fixture():
    keys=[(v,a,8,k) for v in ('stock','lane') for a in (1,-1) for k in ('groups','groups_sap')]
    actual={k:repr(k).encode() for k in keys}
    seal={'artifacts':{k:digest(v) for k,v in actual.items()}}
    ready={k:True for k in ('score_materialized','reference_comparison_complete','short_matrix_complete','population_alarm_checks_complete','phase_analysis_complete')}
    ready['historical_stock_differences']=0
    tests=0
    def ck(inp,ans):
        nonlocal tests
        assert classify(*inp)==ans
        tests+=1
    ck((keys,actual,seal,ready),'READY_FOR_HUMAN_VERDICT')
    for k in keys:
        removed={i:v for i,v in actual.items() if i!=k}
        ck((keys,removed,seal,ready),'UNVERIFIED_PAIRED_ARTIFACTS')
    changed=dict(actual)
    changed[keys[0]]+=b'\n'
    ck((keys,changed,seal,ready),'UNVERIFIED_PAIRED_ARTIFACTS')
    ck((keys,actual,seal,{**ready,'score_materialized':False}),'UNVERIFIED_SCORES')
    ck((keys,actual,seal,{**ready,'reference_comparison_complete':False}),'UNVERIFIED_SCORES')
    for r in (1,None,False,-1):
        ck((keys,actual,seal,{**ready,'historical_stock_differences':r}),'REFERENCE_MISMATCH')
    for k in ('short_matrix_complete','population_alarm_checks_complete','phase_analysis_complete'):
        ck((keys,actual,seal,{**ready,k:False}),'PAIRED_BENCHMARK_ONLY')
    print(json.dumps(dict(synthetic_cases=tests,live_checks=0)))
if __name__=='__main__': fixture()