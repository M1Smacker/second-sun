"""Sequential, one-process proof of the supported 055 input census only."""
import ast
import json
from pathlib import Path
import re
import runpy
import shutil

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'data/astra/055'
api = runpy.run_path(str(ROOT / 'research/astra/scripts/055_recount.py'))
census = api['census']


def main():
    checks = []
    for label in ('g2', 'g3'):
        run = ROOT / f'data/stage3_{label}/r1_{label}_unseen_bcd29c7aabb0'
        dest = OUT / label / 'input-audit.json'
        if label == 'g3':
            result = census(run)
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(json.dumps(result, indent=2, sort_keys=True) + '\n', encoding='utf-8')
        else:
            result = json.loads(dest.read_text(encoding='utf-8'))
        report = (ROOT / f'research/stage3/R1-RESULT-{label}.txt').read_text(encoding='utf-8')
        match = re.search(r'group files: search (\d+) of (\d+), raw-light twins (\d+) of (\d+)', report)
        actual = [result['folders'][folder]['counts']['group_files'] for folder in ('groups', 'groups_sap')]
        expected = [int(match[1]), int(match[3])]
        status = ast.literal_eval(re.search(r'files by status: (\{[^\n]+?\});', report)[1])
        got_status = {}
        for folder in result['folders'].values():
            for key, value in folder['status'].items():
                got_status[key] = got_status.get(key, 0) + value
        checks.append(dict(dataset=label, group_files_actual=actual, group_files_expected=expected,
                           group_files_match=actual == expected, statuses_actual=got_status,
                           statuses_expected=status, statuses_match=got_status == status,
                           excluded='Primary, final-tier, per-bin and S2 counts cannot be verified.'))
    # Minimal temporary copy, not a counterfeit finished full run. Mutation proves
    # sensitivity of raw totals only, never sensitivity of unimplemented final tiers.
    fixture = OUT / 'mutation-fixture'
    if fixture.exists():
        raise RuntimeError('Refuse to overwrite existing mutation fixture')
    (fixture / 'groups').mkdir(parents=True)
    (fixture / 'groups_sap').mkdir()
    run = ROOT / 'data/stage3_g2/r1_g2_unseen_bcd29c7aabb0'
    shutil.copyfile(run / 'v7.json', fixture / 'v7.json')
    for path in sorted((run / 'groups').glob('*.json')):
        g = json.loads(path.read_text(encoding='utf-8'))
        if g['events']:
            shutil.copyfile(path, fixture / 'groups/one-group.json')
            break
    else:
        raise RuntimeError('No nonempty group for mutation')
    before = census(fixture)
    (fixture / 'groups/one-group.json').unlink()
    after = census(fixture)
    before_counts = before['folders']['groups']['counts']
    after_counts = after['folders']['groups']['counts']
    mutation = {'scope': 'One-group temporary copy; raw census only',
                'before': before_counts, 'after': after_counts,
                'detected': before_counts['group_files'] == 1 and
                    after_counts.get('group_files', 0) == 0 and
                    before_counts['event_rows_all_products'] > 0 and
                    after_counts.get('event_rows_all_products', 0) == 0}
    summary = dict(reference_checks=checks, mutation=mutation,
                   final_recount='BLOCKED: required primary assignment not in permitted input')
    (OUT / 'verification.json').write_text(json.dumps(summary, indent=2, sort_keys=True) + '\n', encoding='utf-8')
    print(json.dumps(summary, sort_keys=True))
    assert all(c['group_files_match'] and c['statuses_match'] for c in checks)
    assert mutation['detected']


if __name__ == '__main__':
    main()
