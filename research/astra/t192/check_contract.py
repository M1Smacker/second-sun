"""Synthetic event-contract tests only. No flux, scores or pipeline imports.

Run: D:\\second-sun\\.venv\\Scripts\\python.exe -I -B research/astra/t192/check_contract.py
"""
import ast
from copy import deepcopy
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import types

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
OUT = ROOT / 'data/astra/044'


def load(source):
    module = types.ModuleType('t192_contract')
    exec(compile(source, '<t192-contract>', 'exec'), module.__dict__)
    return module


def event(c=0., d=1., s=8.):
    return dict(center=c, dur_h=d, snr=s, flags=['synthetic'])


def stock_identity(module):
    stock = [event(d=3.)]
    calls = []
    def stock_fn():
        calls.append('stock')
        return stock
    def no_short(_):
        raise AssertionError('Disabled lane called short bank')
    result = module.shadow_queue(stock_fn, no_short, 10/1440, enabled=False)
    assert result is stock and calls == ['stock']


def stock_priority(module):
    stock = [event(d=3., s=7.)]
    before = deepcopy(stock)
    got = module.merge_additive(stock, [event(d=1., s=100.)])
    assert got == before and stock == before


def boundary(module):
    a = event(d=3.)
    b = event(c=0.1 + 3./48, d=1.)
    assert module.merge_additive([a], [b]) == [a]
    b['center'] += 1e-8
    assert len(module.merge_additive([a], [b])) == 2


def wider_short(module):
    # Larger box can be in either lane. Do not always use stock width.
    stock = event(d=1.)
    short = event(c=0.1 + 2.5/48 - 1e-8, d=2.5)
    assert module.merge_additive([stock], [short]) == [stock]


def main():
    print('ROOT=' + str(ROOT))
    print('OUT=' + str(OUT))
    source = (HERE / 'lane_contract.py').read_text(encoding='utf-8')
    module = load(source)
    stock_identity(module)
    stock_priority(module)
    boundary(module)
    wider_short(module)
    stock = [event(d=3.)]
    short = [event(c=2., s=8.), event(c=2.01, s=9.), event(c=5., s=7.)]
    before = deepcopy((stock, short))
    got = module.merge_additive(stock, short)
    assert [e['center'] for e in got] == [0., 2.01, 5.]
    assert (stock, short) == before
    for bad in (float('nan'), float('inf'), -1., 0.):
        try:
            module.effective_width(bad, 10/1440)
        except ValueError:
            pass
        else:
            raise AssertionError('Invalid width accepted')
    try:
        module.merge_additive(stock, [event(s=float('nan'))])
    except ValueError:
        pass
    else:
        raise AssertionError('Nonfinite event accepted')
    # Independent rational, half-even rounding, against extracted frozen arithmetic.
    detector = ast.parse((ROOT / 'pipeline/detect_v2.py').read_text(encoding='utf-8'))
    fn = next(n for n in detector.body if isinstance(n, ast.FunctionDef) and n.name == 'box_scores')
    expr_node = next(n.value for n in fn.body if isinstance(n, ast.Assign)
                     and any(isinstance(t, ast.Name) and t.id == 'w' for t in n.targets))
    expr = compile(ast.Expression(body=expr_node), '<width-only>', 'eval')
    width_checks = 0
    for minutes in (10, 30):
        for d in module.SHORT_H:
            rational = Fraction(str(d)) * 60 / minutes
            lo = rational.numerator // rational.denominator
            rest = rational - lo
            expected = max(1, lo + int(rest > Fraction(1, 2)
                                      or rest == Fraction(1, 2) and lo % 2 == 1))
            frozen = eval(expr, {'__builtins__': {}, 'max': max, 'int': int, 'round': round},
                          dict(dur_h=d, bin_min=minutes))
            count, effective = module.effective_width(d, minutes/1440)
            assert count == expected == frozen
            assert abs(effective - expected * minutes / 60) < 1e-12
            assert module.effective_width(effective, minutes/1440)[0] == expected
            width_checks += 1
    observed = []
    def short_fn(widths):
        observed.append(widths)
        return [event(c=4., d=widths[0], s=7.), event(c=7., d=widths[0], s=6.99)]
    got = module.shadow_queue(lambda: stock, short_fn, 30/1440, enabled=True)
    assert len(observed[0]) == 4 and len(got) == 2
    assert got[-1]['dur_h'] == 1. and got[0] == stock[0]
    try:
        module.shadow_queue(lambda: stock, lambda _: [event(c=4., d=.75)],
                            30/1440, enabled=True)
    except ValueError:
        pass
    else:
        raise AssertionError('Nominal unsupported width accepted')
    mutants = [
        ('stock-displacement', stock_priority,
         source.replace('return list(stock) + added', 'return added')),
        ('boundary-equality', boundary,
         source.replace("abs(a['center'] - b['center']) <= (", "abs(a['center'] - b['center']) < (")),
        ('wrong-maximum-width', wider_short,
         source.replace("max(a['dur_h'], b['dur_h'])", "min(a['dur_h'], b['dur_h'])")),
        ('off-switch-bypass', stock_identity,
         source.replace('if not enabled:', 'if False:')),
    ]
    killed = []
    for name, check, changed in mutants:
        assert changed != source
        try:
            check(load(changed))
        except AssertionError:
            killed.append(name)
        else:
            raise AssertionError('Mutation survived: ' + name)
    preparation = json.loads((OUT / 'preparation-final.json').read_text(encoding='utf-8'))
    for name, expected in preparation['frozen_hashes'].items():
        assert hashlib.sha256((ROOT / 'pipeline' / (name + '.py')).read_bytes()).hexdigest() == expected
    result = dict(status='PASS_SYNTHETIC_CONTRACT_ONLY',
                  groups=8, independent_width_comparisons=width_checks,
                  mutants_killed=killed, frozen_hashes_unchanged=12,
                  raw_light_identity='NOT TESTED', stage3_integration='NOT IMPLEMENTED',
                  code_sha256=hashlib.sha256(source.encode('utf-8')).hexdigest())
    (OUT / 'contract-checks.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(result))


if __name__ == '__main__':
    main()
