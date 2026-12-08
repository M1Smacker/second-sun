"""Focused mutations of receipt ownership and both inherited closure repairs."""
import ast
import hashlib
import importlib
import json
import os
from pathlib import Path
import subprocess
import sys
import types

ROOT = Path(__file__).resolve().parents[3]
HERE = ROOT/'research/astra/scripts'
OUT = ROOT/'data/astra/048j'


def receipt_test():
    old = subprocess.run(['git', 'show',
        'astra/048e-k-seal:research/astra/scripts/048e_qualification.py'],
        cwd=ROOT, check=True, capture_output=True).stdout.decode('utf-8')
    new = (HERE/'048j_qualification.py').read_text(encoding='utf-8')
    receipt = dict(status='applied', files=[], recipes=['B', 'K'], signs=['real', 'flip'],
        stages='all inputs and archived event context', other_products_retained=True,
        seed_accessed=False)
    results = []
    for text, fixed in ((old, False), (new, True)):
        body = next(n for n in ast.parse(text).body if isinstance(n, ast.FunctionDef)
                    and n.name == 'install').body
        code = body[-2:] if fixed else body[-1:]
        writes = []
        def save(name, value):
            writes.append(name)
            raise RuntimeError('Worker attempted shared receipt publication')
        env = dict(U=types.SimpleNamespace(OUT=OUT, save=save, read=lambda p: receipt),
                   EXCLUDED=[], sys=types.SimpleNamespace(argv=['wrapper', 'raw-worker']))
        try:
            exec(compile(ast.Module(body=code, type_ignores=[]), '<receipt>', 'exec'), env)
        except RuntimeError:
            passed = False
        else:
            passed = True
        assert passed == fixed
        if fixed:
            assert not writes
            parent_writes = []
            env['sys'].argv = ['wrapper', 'raw']
            env['U'].save = lambda name, value: parent_writes.append((name, value))
            exec(compile(ast.Module(body=code, type_ignores=[]), '<receipt>', 'exec'), env)
            assert parent_writes == [('amendment6-exclusions.json', receipt)]
        results.append(passed)
    return dict(old_worker_rejected=not results[0], new_worker_read_only=results[1],
                parent_publishes_once=True)


def guard_child(kind):
    sys.path.insert(0, str(HERE))
    Q = importlib.import_module('048j_qualification')
    Q.install()
    run = importlib.import_module('048jq_run')
    fixture = OUT/'closure-fixture.txt'
    fixture.write_text('fixture\n', encoding='utf-8')
    catalog = ROOT/'targets/g1_targets.csv'
    target = catalog if kind.startswith('catalog') else fixture
    seal = dict(sha256={target.relative_to(ROOT).as_posix(): hashlib.sha256(target.read_bytes()).hexdigest()})
    seal['dump-only-references'] = run.U.read(OUT/'execution-seal.json')['dump-only-references']
    if kind == 'catalog-old':
        seal['sha256'] = {}
    # Test a data input in a sibling output root without writing outside 048j.
    run.U.OUT = OUT/'guard-output'
    original_digest = run.U.digest
    def lexical_digest(path):
        if target == fixture and not path.is_relative_to(ROOT):
            raise PermissionError('Resolved data path refused by inner guard')
        return original_digest(path)
    run.U.digest = lexical_digest
    if kind == 'lexical-old':
        text = (HERE/'045h_run.py').read_text(encoding='utf-8')
        function = next(n for n in ast.parse(text).body if isinstance(n, ast.FunctionDef)
                        and n.name == 'read_guard')
        exec(compile(ast.Module(body=[function], type_ignores=[]), '<old-guard>', 'exec'), run.__dict__)
    run.read_guard(seal)
    target.read_bytes()


def main():
    result = dict(receipt=receipt_test())
    for pair in ('catalog', 'lexical'):
        outcomes = []
        for version in ('old', 'new'):
            proc = subprocess.run([sys.executable, '-I', '-B', __file__, pair+'-'+version],
                                  cwd=ROOT, capture_output=True)
            (OUT/f'{pair}-{version}.stderr.log').write_bytes(proc.stderr)
            outcomes.append(proc.returncode)
        assert outcomes[0] != 0 and outcomes[1] == 0, (pair, outcomes)
        error = (OUT/f'{pair}-old.stderr.log').read_text(encoding='utf-8')
        expected = 'Unsealed project read refused' if pair == 'catalog' else 'Resolved data path refused'
        assert expected in error
        result[pair] = dict(old_refused=True, fixed_passed=True)
    (OUT/'mutation-checks.json').write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(result))


if __name__ == '__main__':
    if len(sys.argv) > 1:
        guard_child(sys.argv[1])
    else:
        main()
