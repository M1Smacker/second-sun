"""Independent saved-record recount of the amendment-2 refusal.

No pipeline/scorer imports, no light, no new scoring, no seed. Print counts
only. Distinct-host counts are reconstructed with plain Python sets.
"""
import ast
from collections import Counter
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT/'data/astra/045e'


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def save(name, value):
    (OUT/name).write_text(json.dumps(value, indent=2, sort_keys=True)+'\n', encoding='utf-8')


def main():
    tree = ast.parse((ROOT/'pipeline/stage3_core.py').read_text(encoding='utf-8'))
    # Read the literal frozen window, never choose a replacement value.
    node = next(n for n in tree.body if isinstance(n, ast.Assign)
                and any(isinstance(t, ast.Tuple) and any(isinstance(x, ast.Name)
                        and x.id == 'COMMON_D' for x in t.elts) for t in n.targets))
    window = ast.literal_eval(node.value.elts[0])
    summary = {}
    for campaign in ('g2', 'g3'):
        path = OUT/f'unexplained-identity-{campaign}.json'
        failure = read(path)
        record = failure['record']
        before, after = failure['full_before'], failure['full_after']
        star = record['star']
        event = failure['after']
        def neighbors(rows):
            return {e['tic'] for e in rows if e['primary'] and e['sector'] == event['sector']
                    and e['camera'] == event['camera'] and abs(e['center']-event['center']) < window
                    and e['tic'] != event['tic']}
        a, b = neighbors(before), neighbors(after)
        assert len(a) == failure['before']['common_n']
        assert len(b) == event['common_n']
        assert star in a and star not in b
        assert a-b == {star} and not b-a
        assert len(b) == len(a)-1
        # Actual both-sign primary pool, without truth/recovery restrictions.
        assert not any(e['tic'] == star and e['primary']
            and e['sector'] == event['sector'] and e['camera'] == event['camera']
            and abs(e['center']-event['center']) < window for e in after)
        progress_path = OUT/f'choosing-reproduction-{campaign}.json'
        prefix = read(progress_path) if progress_path.exists() else dict(status='stopped', rows=[])
        completed = prefix['rows']
        b_mismatches = sum(r[arm]['B'] != r[arm+'_expected']['B']
                          for r in completed for arm in ('real', 'flip'))
        k_mismatches = sum(r[arm]['K'] != r[arm+'_expected']['K']
                          for r in completed for arm in ('real', 'flip'))
        explained = read(OUT/f'explained-differences-{campaign}.json') if (
            OUT/f'explained-differences-{campaign}.json').exists() else []
        breakdown = Counter((e['plant_arm'], recipe) for e in explained for recipe in ('B', 'K'))
        summary[campaign] = dict(status='stopped', completed_trials=len(completed),
            completed_recipe_sign_comparisons=4*len(completed), B_mismatches=b_mismatches,
            K_mismatches=k_mismatches, explained_neighbor_event_differences=len(explained),
            explained_by_plant_arm_and_recipe={f'{a}:{r}':breakdown[a,r]
                                             for a in ('real','flip') for r in ('B','K')},
            first_unexplained_differences=1, failed_plant_arm=failure['arm'],
            distinct_neighbor_count_before=len(a), distinct_neighbor_count_after=len(b),
            only_removed_contributor_is_planted_host=True, new_contributors=0,
            planted_host_events_in_after_common_window=0,
            independent_count_reproduces_saved_common_n=True,
            first_unexplained_changes_B_acceptance=failure['before']['accepted']['B'] != event['accepted']['B'],
            first_unexplained_changes_K_acceptance=failure['before']['accepted']['K'] != event['accepted']['K'],
            input_sha256=hashlib.sha256(path.read_bytes()).hexdigest(), seed_accessed=False)
        save(f'choosing-reproduction-{campaign}.json', dict(prefix, status='stopped',
             failure='amendment_2_missing_after_common_window_witness', seed_accessed=False))
    result = dict(status='BLOCKED', campaigns=summary,
        cause='Planting removes a contributing host event from the neighbour window; no after witness exists',
        interpretation='Amendment 2 requires an after witness, so this remains unexplained under its rule',
        complete_reproduction=False, execution_seal_ready=False, seed_accessed=False)
    save('blocker-recount.json', result)
    print(json.dumps(result, sort_keys=True))


if __name__ == '__main__':
    main()
