"""Independent plain-set SAP-burst recount, no pipeline/scorer imports."""
import ast
from collections import Counter
import hashlib
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT/'data/astra/045f'


def read(name):
    return json.loads((OUT/name).read_text(encoding='utf-8'))


def equal(a, b):
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(equal(a[k], b[k]) for k in a)
    try:
        if math.isnan(a) and math.isnan(b):
            return True
    except (TypeError, ValueError):
        pass
    return a == b


def main():
    failure = read('unexplained-identity-g2.json')
    context = read('sap-blocker-context.json')
    tree = ast.parse((ROOT/'pipeline/stage3_report.py').read_text(encoding='utf-8'))
    assignment = next(n for n in tree.body if isinstance(n, ast.Assign)
        and isinstance(n.targets[0], ast.Tuple)
        and any(isinstance(x, ast.Name) and x.id == 'SAP_BURST_D' for x in n.targets[0].elts))
    window = ast.literal_eval(assignment.value.elts[0])
    def count(rows, target):
        return {e['tic'] for e in rows if e['product'].endswith('-SAP') and e['kind'] == 'flip'
                and e['sector'] == target['sector'] and e['camera'] == target['camera']
                and abs(e['center']-target['center']) < window and e['tic'] != target['tic']}
    old, new = failure['before'], failure['after']
    a, b = count(context['before'], old), count(context['after'], new)
    assert len(a) == old['sap_burst_n'] and len(b) == new['sap_burst_n']
    star = context['record']['star']
    assert a ^ b == {star}
    assert failure['fields'] == ['sap_burst_n']
    assert old['common_n'] == new['common_n']
    assert old['accepted'] == new['accepted']
    unchanged = [k for k in old if not equal(old[k], failure['counterfactual'][k])]
    assert unchanged == ['sap_burst_n']
    campaigns = {}
    for c in ('g2', 'g3'):
        progress = read(f'choosing-reproduction-{c}.json')
        rows = progress['rows']
        explained = read(f'explained-differences-{c}.json')
        breakdown = Counter((e['plant_arm'], r) for e in explained for r in ('B', 'K'))
        campaigns[c] = dict(status=progress['status'], completed_trials=len(rows),
            recipe_sign_comparisons=4*len(rows),
            disagreements=sum(r[a][k] != r[a+'_expected'][k] for r in rows
                              for a in ('real', 'flip') for k in ('B', 'K')),
            explained_event_differences=len(explained),
            explained_per_arm_recipe={f'{a}:{r}':breakdown[a,r] for a in ('real', 'flip') for r in ('B', 'K')},
            unexplained_differences_before_stop=1 if c == 'g2' else 0)
    result = dict(status='BLOCKED', campaigns=campaigns, blocker_field='sap_burst_n',
        independent_sap_count_before=len(a), independent_sap_count_after=len(b),
        changed_contributor_is_only_planted_host=True,
        restored_common_does_not_restore_sap_count=True, common_count_unchanged=True,
        B_K_acceptance_unchanged=True, seed_accessed=False, gate_relaxed=False,
        evidence_sha256={n:hashlib.sha256((OUT/n).read_bytes()).hexdigest()
                         for n in ('sap-blocker-context.json', 'unexplained-identity-g2.json')})
    (OUT/'blocker-recount.json').write_text(json.dumps(result, indent=2, sort_keys=True)+'\n', encoding='utf-8')
    print(json.dumps(result, sort_keys=True))


if __name__ == '__main__':
    main()
