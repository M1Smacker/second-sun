"""Earn new qualification flags only from successful runs over current bytes."""
import importlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
P = importlib.import_module('048l_preflight')


def main():
    path = P.OUT/'execution-seal.json'
    seal = P.read(path)
    assert seal['status']=='INCOMPLETE_NO_SEED'
    cli = P.read(P.OUT/'cli-rehearsal.json')
    tests = P.read(P.OUT/'authority-checks.json')
    isolation = P.read(P.OUT/'isolation.json')
    validation = P.read(P.OUT/'validation.json')
    raw = P.read(P.OUT/'production-probe/measurement.json')
    assert all(r['status']=='passed' for r in (cli,tests,isolation,validation,raw))
    fixture = P.read(P.ROOT/cli['fixture_output']/'fixture-seal.json')
    # Source/evidence identity is required at sealing, not merely at rehearsal.
    for name,expected in seal['sources'].items():
        assert P.digest(P.ROOT/name)==expected
    for name,expected in fixture['sources'].items():
        assert P.digest(P.ROOT/name)==expected, 'Rehearsed source changed'
    assert validation['execution_source_hashes']==seal['sources']
    for name,expected in seal['qualification_evidence'].items():
        assert P.digest(P.ROOT/name)==expected
    assert raw['exit_codes']==[0]*7 and raw['workers']==7 and raw['numba_threads']==1
    assert raw['counts']['new_visits']==raw['planned_visits']
    flags = dict(
        cli_rehearsal=cli['successful_cli_receipts']==31 and cli['original_collect_and_inference'],
        all_worker_modes=set(cli['worker_modes'])=={'background','trials','summary'} and cli['workers']==7,
        killed_worker_resume=cli['killed_worker_resume'] and cli['completed_markers_preserved']>0
            and cli['seed_and_plan_byte_identity'],
        refusal_mutations=tests['authority_cases']>=14 and tests['mutation_failed_tests']==1
            and tests['actual_candidate_worker_refused'] is True,
        rehearsal_isolation=isolation['cli_production_output_refused']
            and isolation['real_seed_callback_refused'] and isolation['mutation_red'])
    assert all(flags.values()) and set(flags)==set(P.NEW_REQUIRED)
    assert all(seal['qualification'][k] is True for k in P.REQUIRED)
    # A realistic planning inventory, not a promise from a synthetic speedup.
    inherited = P.read(P.ROOT/'data/astra/048j/throughput.json')
    rate = raw['counts']['new_visits']/raw['wall_seconds']
    background = inherited['available_background_visits']/rate/3600
    upper = inherited['raw_work_inventory_upper_visits']/rate/3600
    forecast = dict(status='UNCERTAIN_BOUNDED_SAMPLE_EXTRAPOLATION',
        measured_raw_visit_rate_per_second=rate,
        measured_synthetic_resume_seconds=cli['durations_seconds'][1],
        background_hours_at_new_sample_rate=background,
        upper_raw_inventory_hours_at_new_sample_rate=upper,
        inherited_upper_raw_hours=inherited['raw_work_inventory_upper_hours_at_sample_rate'],
        can_exceed_96_hours=upper>96 or inherited['raw_work_inventory_upper_hours_at_sample_rate']>96,
        expected_hours=f'{background:.1f} background only to {upper:.1f} raw-inventory scenario, plus unmeasured trial context and contention',
        peak_measured_raw_worker_tree_rss_gib=raw['peak_worker_tree_rss_gib'],
        peak_measured_raw_worker_tree_private_gib=raw['peak_worker_tree_private_gib'],
        minimum_measured_free_gib=raw['minimum_free_gib'],
        production_peak_memory='NOT ESTABLISHED: full-context trial baselines can be larger than bounded raw sample',
        exclusions=raw['excludes']+['Repeated full preflights in every production child',
            'Unknown geometry-dependent visit count and parent replay count',
            'Sample is warm and small; no full-run timing or probabilistic interval'])
    (P.OUT/'forecast.json').write_text(json.dumps(forecast,indent=2)+'\n',encoding='utf-8')
    names = ['cli-rehearsal.json','authority-checks.json','isolation.json','validation.json',
             'production-probe/measurement.json','forecast.json','eol-restoration.json',
             'static-verification.json']
    seal['qualification_evidence'].update({
        'data/astra/048l2/'+n:P.digest(P.OUT/n) for n in names})
    seal['qualification'].update(flags)
    seal['status']='QUALIFIED_AWAITING_CLAUDE_MERGE'
    seal['limitations']=['Producer verification, independent review and merged source check outstanding',
        'Full trial-context peak RAM and full-run time remain unmeasured',
        '96-hour limit can be exceeded by the planning inventory',
        'Synthetic services substitute light, catalogues and scoring only during rehearsal']
    seal['evidence_scope']='Inherited bounded science plus current CLI, refusal and raw adapter qualification'
    path.write_text(json.dumps(seal,indent=2)+'\n',encoding='utf-8',newline='\n')
    delivery = dict(status=seal['status'],execution_seal_sha256=P.digest(path),new_flags=flags,
        source_pins=len(seal['sources']),general_pins=len(seal['sha256']),
        evidence_files=len(seal['qualification_evidence']),dump_only_references=len(seal['dump-only-references']),
        seed_accessed=False,production_launched=False,independent_review=False,
        forecast=forecast)
    (P.OUT/'delivery.json').write_text(json.dumps(delivery,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(delivery),flush=True)


if __name__=='__main__':
    main()
