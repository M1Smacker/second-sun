"""Full clean choosing B recovery reproduction, from saved choosing artifacts.

No new draws, no raw-light search, and no confirmation seed access.
"""
import argparse
import importlib
from pathlib import Path
import re
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
D = importlib.import_module('045d_runtime')
U = D.U


def main(campaign, limit=None):
    Science = importlib.import_module('045d_science')
    clean, _, _, _ = D.adapter().physical_guard()
    records_path = U.ROOT/f'data/astra/033/records/choosing-{campaign}.json'
    expected_path = U.ROOT/f'data/astra/040c/choosing-{campaign}-V0.json'
    records = [r for r in U.read(records_path) if int(r['star']) in clean and r['observed']]
    expected = {r['trial']:r for r in U.read(expected_path)['rows'] if int(r['star']) in clean}
    if len(records) != len({r['trial'] for r in records}):
        raise RuntimeError('Duplicate choosing trial')
    selected = sorted(records, key=lambda r:r['trial'])[:limit]
    runtime = D.open_runtime(campaign)
    runtime.guard.reads.update([records_path.resolve(), expected_path.resolve()])
    baseline, cameras = Science.saved_background(runtime)
    scorer = Science.Scorer(runtime)
    # Cache the identical immutable ephemeris, as the choosing script did.
    ephemeris = scorer.ns['decision'].__globals__['EPHEM']
    runtime.C.Ephem = lambda *_:ephemeris
    runtime.C.eb_widths = lambda:None
    rows = []
    start = time.monotonic()
    for record in selected:
        star, trial = record['star'], record['trial']
        folder_name = Path(record['_archive_folder']).name
        if not re.fullmatch('[A-Za-z0-9_-]+', folder_name):
            raise PermissionError('Choosing archive name is not plain')
        folder = U.ROOT/'data/astra/006'/folder_name
        record = dict(record, cameras={str(sec):sorted(cameras[star, sec]) for sec in record['changed']})
        row = dict(trial=trial, star=star, bin=record['bin'], campaign=campaign)
        for sign, arm in ((1, 'real'), (-1, 'flip')):
            events = []
            for sector in record['changed']:
                for kind in ('groups', 'groups_sap'):
                    path = folder/f'trial-{trial}/{sign}/{kind}/{star}_{sector}.json'
                    if not path.exists():
                        continue
                    if path.resolve() != (U.ROOT/'data').resolve()/path.relative_to(U.ROOT/'data'):
                        raise PermissionError('Saved choosing path escape')
                    runtime.guard.reads.add(path.resolve())
                    group = U.read(path)
                    if (int(group['tic']), int(group['sector'])) != (star, sector):
                        raise PermissionError('Saved choosing identity differs')
                    events.extend(Science.tag(runtime, group, kind))
            journal, identities = scorer.trial(baseline, events, record, arm)
            row[arm] = {recipe:bool(journal[recipe]['historical']) for recipe in ('B', 'K')}
            row[arm+'_expected'] = {recipe:bool(expected[trial][arm][index])
                                   for recipe, index in (('B', 0), ('K', 12))}
        rows.append(row)
        U.save(f'choosing-reproduction-{campaign}.json', dict(status='running', rows=rows))
    mismatches = sum(r[a][k] != r[a+'_expected'][k] for r in rows for a in ('real', 'flip') for k in ('B',))
    k_mismatches = sum(r[a]['K'] != r[a+'_expected']['K'] for r in rows for a in ('real', 'flip'))
    result = dict(status='passed' if not mismatches and not k_mismatches else 'failed',
        eligible_trials=len(records), checked_trials=len(rows), bounded=limit is not None,
        B_arm_comparisons=len(rows)*2, B_mismatches=mismatches, K_mismatches=k_mismatches,
        rows=rows, seconds=time.monotonic()-start, seed_accessed=False,
        scope='Clean choosing hosts only, unchanged reduced-before context, both signs')
    U.save(f'choosing-reproduction-{campaign}.json', result)
    print({k:v for k, v in result.items() if k != 'rows'}, flush=True)
    if mismatches or k_mismatches:
        raise RuntimeError('Choosing reproduction differs; no confirmation authorized')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('campaign', choices=('g2', 'g3'))
    p.add_argument('--limit', type=int)
    a = p.parse_args()
    main(a.campaign, a.limit)
