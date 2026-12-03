"""Independently recount private event differences; print only counts and fields."""
from collections import Counter
import ast
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT/'data/astra/042c'
RUNTIME = OUT/'runtime-eventful'


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def main():
    result = {}
    for variant in ('bug1', 'bug2', 'bug3', 'bug4', 'fix113', 'fix114', 'bundle'):
        counts = dict(groups=0, identical=0, added=0, removed=0, matched_events_changed=0)
        fields = Counter()
        for campaign in ('g2', 'g3'):
            for kind in ('groups', 'groups_sap'):
                for oldpath in (RUNTIME/'baseline'/campaign/kind).glob('*.json'):
                    newpath = RUNTIME/variant/campaign/kind/oldpath.name
                    old, new = read(oldpath)['events'], read(newpath)['events']
                    canon = lambda rows: Counter(json.dumps(e, sort_keys=True) for e in rows)
                    counts['groups'] += 1
                    counts['identical'] += canon(old) == canon(new)
                    key = lambda e: (e['kind'], e['product'], e['center'], e['dur_h'])
                    a, b = {key(e): e for e in old}, {key(e): e for e in new}
                    assert len(a) == len(old) and len(b) == len(new), 'Ambiguous pairing'
                    counts['removed'] += len(a.keys() - b.keys())
                    counts['added'] += len(b.keys() - a.keys())
                    for k in a.keys() & b.keys():
                        changes = [field for field in a[k].keys() | b[k].keys()
                                   if json.dumps(a[k].get(field), sort_keys=True) !=
                                   json.dumps(b[k].get(field), sort_keys=True)]
                        fields.update(changes)
                        counts['matched_events_changed'] += bool(changes)
        result[variant] = dict(**counts, changed_fields=dict(fields))
    receipts = read(OUT/'eventful-identity-summary.json')
    for variant, row in result.items():
        subset = [r for r in receipts if r['variant'] == variant]
        assert row['groups'] == sum(r['product_groups'] for r in subset)
        assert row['groups']-row['identical'] == sum(r['event_differences'] for r in subset)
    for name in ('042c_finish.py', '042c_recount.py'):
        ast.parse((ROOT/'research/astra/scripts'/name).read_text(encoding='utf-8'))
    (OUT/'event-difference-recount.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
    print(json.dumps(result))


if __name__ == '__main__':
    main()
