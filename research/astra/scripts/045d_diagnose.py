"""Aggregate field differences for completed bounded identity attempts only."""
from collections import Counter
import importlib
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
D = importlib.import_module('045d_runtime')
U = D.U


def main():
    clean, _, _, _ = D.adapter().physical_guard()
    fields, totals = Counter(), Counter()
    for campaign in ('g2', 'g3'):
        schedules = U.read(U.OUT/'qualification-schedule.json')
        for slot, tasks in enumerate(schedules):
            for index, (c, star, sector) in enumerate(tasks):
                if c != campaign:
                    continue
                if star not in clean:
                    raise PermissionError('Not clean design')
                for kind in ('groups', 'groups_sap'):
                    current = U.OUT/f'qualification/slot{slot}/visit{index}/{kind}/{star}_{sector}.json'
                    if not current.exists():
                        continue
                    previous = U.ROOT/f'data/stage3_{campaign}/r1dev_{campaign}_seen_bcd29c7aabb0/{kind}/{star}_{sector}.json'
                    old, new = U.read(previous)['events'], U.read(current)['events']
                    totals['groups'] += 1
                    totals['old_events'] += len(old)
                    totals['new_events'] += len(new)
                    if len(old) != len(new):
                        totals['count_mismatch_groups'] += 1
                    encode = lambda e:json.dumps(e, sort_keys=True, allow_nan=True)
                    if sorted(map(encode, old)) == sorted(map(encode, new)):
                        totals['unordered_event_identity_groups'] += 1
                    key = lambda e:(e['product'], e['kind'], e['center'], e['dur_h'])
                    for before, after in zip(sorted(old, key=key), sorted(new, key=key)):
                        for field in before.keys() | after.keys():
                            if encode(before.get(field)) != encode(after.get(field)):
                                fields[field] += 1
    result = dict(totals=dict(totals), changed_fields=dict(fields), seed_accessed=False)
    U.save('identity-diagnosis.json', result)
    print(result)


if __name__ == '__main__':
    main()
