"""Reproduce the 040c matcher using only AST and synthetic coordinates.

Run with project Python -I -B. No science imports, raw light, historical
outcomes, random numbers or seeds. Output stays under data/astra/045b.
This is a protocol contradiction witness, not a confirmation runner.
"""
import ast
import hashlib
import json
from pathlib import Path
import sys
from types import SimpleNamespace


ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'data/astra/045b'
WRAPPER = ROOT / 'research/astra/scripts/040c_score.py'
ORIGINAL = ROOT / 'research/fable-method/opus-x11/x11_score_orig.py'
LOCK = ROOT / 'research/astra/k-confirmation/LOCK.md'


def choosing_source():
    """Apply the wrapper's literal text edits without executing its code."""
    text = ORIGINAL.read_text(encoding='utf-8')
    tree = ast.parse(WRAPPER.read_text(encoding='utf-8'))
    main = next(n for n in tree.body
                if isinstance(n, ast.FunctionDef) and n.name == 'main')
    edits = 0
    for node in main.body:
        if not isinstance(node, ast.Assign) or len(node.targets) != 1:
            continue
        if not isinstance(node.targets[0], ast.Name) or node.targets[0].id != 'text':
            continue
        call = node.value
        if not isinstance(call, ast.Call):
            raise RuntimeError('Unrecognized wrapper text transformation')
        if (isinstance(call.func, ast.Attribute) and call.func.attr == 'read_text'
                and isinstance(call.func.value, ast.Name) and call.func.value.id == 'path'):
            assert edits == 0
            continue
        if isinstance(call.func, ast.Attribute) and isinstance(call.func.value, ast.Name):
            if call.func.value.id != 'text' or call.func.attr != 'replace':
                raise RuntimeError('Unrecognized wrapper text method')
            old, new = map(ast.literal_eval, call.args)
        elif isinstance(call.func, ast.Name) and call.func.id == 'replace_once':
            assert isinstance(call.args[0], ast.Name) and call.args[0].id == 'text'
            old, new = map(ast.literal_eval, call.args[1:])
            assert text.count(old) == 1, 'Wrapper source anchor changed'
        else:
            # The first assignment reads the pinned original file.
            assert edits == 0 and isinstance(call.func, ast.Attribute)
            assert call.func.attr == 'read_text'
            continue
        text = text.replace(old, new)
        edits += 1
    assert edits > 0
    return text, edits


def predicate(source):
    functions = [n for n in ast.walk(ast.parse(source))
                 if isinstance(n, ast.FunctionDef) and n.name == 'passing']
    assert len(functions) == 1
    comparisons = [n for n in ast.walk(functions[0])
                   if isinstance(n, ast.Compare)
                   and 'candidates.center' in ast.unparse(n)]
    assert len(comparisons) == 1
    return comparisons[0]


def main():
    assert sys.flags.isolated and sys.dont_write_bytecode
    assert OUT.resolve() == (ROOT / 'data').resolve() / 'astra/045b'
    text, edits = choosing_source()
    before = predicate(ORIGINAL.read_text(encoding='utf-8'))
    after = predicate(text)
    assert ast.dump(before) == ast.dump(after), 'Wrapper changes original matcher'
    expression = ast.unparse(after)
    assert expression == 'abs(candidates.center - t) <= d / 2'
    lock = LOCK.read_text(encoding='utf-8')
    assert '0.1 days plus half the longer duration' in lock
    assert 'existing\n040c rule' in lock
    compiled = compile(ast.Expression(after), '<040c exact matcher>', 'eval')
    # Pure synthetic relative offsets, not real event times or host data.
    cases = []
    for label, offset in [('centered', 0.), ('inside_original', .09),
                          ('disagreement', .16), ('outside_both', .3)]:
        truth_duration_days = .2
        event_duration_days = .1
        old = bool(eval(compiled, {'__builtins__': {}, 'abs': abs},
                        dict(candidates=SimpleNamespace(center=offset),
                             t=0., d=truth_duration_days)))
        locked = abs(offset) <= .1 + max(truth_duration_days, event_duration_days) / 2
        cases.append(dict(case=label, choosing=old, lock=locked))
    assert [r['choosing'] for r in cases] == [True, True, False, False]
    assert [r['lock'] for r in cases] == [True, True, True, False]
    # Mutation: replace the actual comparator's RHS with the locked tolerance.
    # The counterexample must disappear, demonstrating the witness can go red.
    mutant = ast.parse('abs(candidates.center - t) <= .1 + max(d, event_d) / 2',
                       mode='eval')
    changed = bool(eval(compile(mutant, '<synthetic matcher mutation>', 'eval'),
                        {'__builtins__': {}, 'abs': abs, 'max': max},
                        dict(candidates=SimpleNamespace(center=.16), t=0.,
                             d=.2, event_d=.1)))
    assert changed and not cases[2]['choosing']
    result = dict(status='PROTOCOL_CONFLICT', node='1.6', wrapper_edits_applied=edits,
                  unchanged_choosing_comparator=expression, synthetic_cases=cases,
                  mutation_detected=True, confirmation_seed_accessed=False,
                  raw_light_accessed=False, saved_outcomes_accessed=False,
                  source_sha256={str(p.relative_to(ROOT)).replace('\\', '/'):
                                 hashlib.sha256(p.read_bytes()).hexdigest()
                                 for p in (WRAPPER, ORIGINAL, LOCK)})
    OUT.mkdir(parents=True, exist_ok=True)
    destination = OUT / 'match-contract-check.json'
    payload = (json.dumps(result, indent=2, sort_keys=True) + '\n').encode()
    if destination.exists() and destination.read_bytes() != payload:
        raise RuntimeError('Existing evidence differs; refuse overwrite')
    if not destination.exists():
        destination.write_bytes(payload)
    print(json.dumps(result, sort_keys=True))


if __name__ == '__main__':
    main()
