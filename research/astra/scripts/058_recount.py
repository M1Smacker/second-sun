"""Counts-only independent recap of the private 058 weak-check outputs."""
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'data' / 'astra' / '058' / 'weak-check'


def read(name):
    return json.loads((OUT / name).read_text(encoding='utf-8'))


def score(rows):
    plants = sum(r['plants'] for r in rows)
    stock_events = sum(r['stock']['events'] for r in rows)
    stack_events = sum(r['combined']['events'] for r in rows)
    stock_hosts = sum(bool(r['stock']['host']) for r in rows)
    stack_hosts = sum(bool(r['combined']['host']) for r in rows)
    return plants, stock_events, stack_events, stock_hosts, stack_hosts


def main():
    tables = {name: read(name) for name in ('DEV-plants.json', 'CHECK-plants.json')}
    summary = read('summary.json')
    easy = read('easy-checks.json')
    calibration = read('calibration.json')
    assert len(easy) == 12
    assert all(x.get('events', 0) > 0 and x.get('matching_score', 0) >= 12 for x in easy)
    assert all(calibration[s]['stock_cut'] == 13.336121678253685 for s in ('native', 'flipped'))
    print(f"EASY {len(easy)}/12 passed; native={sum(x['sign']=='native' for x in easy)} flipped={sum(x['sign']=='flipped' for x in easy)}")
    for panel, filename in (('DEV', 'DEV-plants.json'), ('CHECK', 'CHECK-plants.json')):
        rows = tables[filename]
        assert len(rows) == summary[panel]['native']['hosts'] * 2
        for sign in ('native', 'flipped'):
            subset = [r for r in rows if r['sign'] == sign]
            vals = score(subset)
            gate = summary[panel][sign]['gate']
            print(f"{panel} {sign}: plants={vals[0]} stock_recovered={vals[1]} stack_recovered={vals[2]} stock_hosts={vals[3]} stack_hosts={vals[4]} added_hosts={gate['added']}/{gate['n']} upper95={gate['upper95']:.5f} gate={gate['passed']}")
            assert gate['complete'] and gate['passed']
            assert len(subset) == summary[panel][sign]['hosts']
        n_real = score([r for r in rows if r['sign'] == 'native'])[0]
        n_flip = score([r for r in rows if r['sign'] == 'flipped'])[0]
        assert n_real == n_flip
        for dimension in ('period_bin', 'tmag_bin', 'product_bin', 'era_bin'):
            labels = sorted({r[dimension] for r in rows})
            for label in labels:
                print_rows = {}
                for sign in ('native', 'flipped'):
                    group = [r for r in rows if r['sign'] == sign and r[dimension] == label]
                    print_rows[sign] = score(group)
                a, b = print_rows['native'], print_rows['flipped']
                print(f"BIN {panel} {dimension}={label}: plants={a[0]} native_stock={a[1]} native_stack={a[2]} flipped_stock={b[1]} flipped_stack={b[2]}")


if __name__ == '__main__':
    main()
