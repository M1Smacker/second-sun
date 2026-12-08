"""Recount saved replay evidence. No pipeline imports, light, or seed reads."""
import ast
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'data/astra/048j'


def read(path):
    raw = path.read_bytes()
    return json.loads(raw.decode('utf-8')), hashlib.sha256(raw).hexdigest()


def compare(rows, selected, expected, campaign):
    if len(rows) != len(selected):
        raise RuntimeError('Incomplete or duplicate trial population')
    counts = {recipe: {arm: 0 for arm in ('real', 'flip')} for recipe in ('B', 'K')}
    for row, record in zip(rows, selected):
        if (row['trial'], row['star'], row['campaign'], row['bin']) != (
                record['trial'], record['star'], campaign, record['bin']):
            raise RuntimeError('Trial membership differs')
        for arm in ('real', 'flip'):
            for recipe, index in (('B', 0), ('K', 12)):
                target = bool(expected[record['trial']][arm][index])
                if row[arm + '_expected'][recipe] != target:
                    raise RuntimeError('Saved expected value differs from original')
                counts[recipe][arm] += row[arm][recipe] != target
    return counts


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    print('ROOT=' + str(ROOT))
    print('OUTPUT=' + str(OUT))
    liveness, liveness_hash = read(ROOT / 'data/astra/048b/liveness-check-claude.json')
    if (liveness.get('checked_by'), liveness.get('pattern'), liveness.get('alive_processes')) != ('Claude', '048b_resume', 0):
        raise RuntimeError('Supplied predecessor liveness evidence differs')
    hosts, _ = read(ROOT / 'data/astra/045/hosts.json')
    clean = {int(host['tic']) for host in hosts}
    campaigns = {}
    for campaign, required in (('g2', 732), ('g3', 354)):
        records, records_hash = read(ROOT / f'data/astra/033/records/choosing-{campaign}.json')
        selected = sorted((r for r in records if r['observed'] and int(r['star']) in clean),
                          key=lambda r: r['trial'])
        original, original_hash = read(ROOT / f'data/astra/040c/choosing-{campaign}-V0.json')
        expected = {r['trial']: r for r in original['rows'] if int(r['star']) in clean}
        path = ROOT / f'data/astra/048b/choosing-reproduction-{campaign}.json'
        result, result_hash = read(path)
        rows = result['rows']
        if len(selected) != required or len({r['trial'] for r in selected}) != required:
            raise RuntimeError('Clean trial population differs')
        counts = compare(rows, selected, expected, campaign)
        # A missing result and an altered catch must both be detectable.
        try:
            compare(rows[:-1], selected, expected, campaign)
        except RuntimeError:
            missing_refused = True
        else:
            raise RuntimeError('Missing-row mutation was not refused')
        changed = dict(rows[0])
        changed['real'] = dict(changed['real'])
        changed['real']['B'] = not changed['real']['B']
        mutated = compare([changed] + rows[1:], selected, expected, campaign)
        if abs(mutated['B']['real'] - counts['B']['real']) != 1:
            raise RuntimeError('Catch mutation was not detected')
        _, current_hash = read(path)
        if current_hash != result_hash:
            raise RuntimeError('Saved replay changed during recount')
        campaigns[campaign] = dict(clean_observed=len(selected), completed=len(rows),
            saved_status=result['status'], mismatches=counts,
            unchanged_during_recount=True, result_sha256=result_hash,
            original_sha256=original_hash, records_sha256=records_hash,
            missing_row_mutation_refused=missing_refused, catch_mutation_detected=True)
    ledger, ledger_hash = read(ROOT / 'data/astra/048b/explained-differences-g2.json')
    receipt = dict(campaigns=campaigns, explanation_ledger_readable=True,
        explanation_ledger_sha256=ledger_hash, explanation_entries=len(ledger),
        explanation_semantics_checked=False, process_liveness_verified_by='Claude supplied receipt',
        process_liveness_sha256=liveness_hash,
        replay_started=False, seed_accessed=False,
        scope='Saved choosing catches against original 040c, both signs and recipes')
    ast.parse(Path(__file__).read_text(encoding='utf-8'))
    (OUT / 'verification.json').write_text(json.dumps(receipt, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(receipt, indent=2))


if __name__ == '__main__':
    main()
