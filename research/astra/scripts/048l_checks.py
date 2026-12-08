"""Small standard-library authority tests, no science or real seed access.

Mutation disables seed-state refusal and must turn the existing-journal test
red. The fixture lock/Git providers replace external trust stores explicitly.
This is NOT the required seven-worker rehearsal.
"""
import ast
import importlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import io

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
P = importlib.import_module('048l_preflight')
BASE = P.OUT/'authority-checks'


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2)+'\n', encoding='utf-8', newline='\n')


class AuthorityTests(unittest.TestCase):
    def setUp(self):
        self.temp = Path(tempfile.mkdtemp(prefix='case-', dir=BASE))
        self.ref = 'a'*40
        self.source = self.temp/'worker.py'
        self.source.write_bytes(b'VALUE = 1\n')
        self.protocol = self.temp/'lock.md'
        self.protocol.write_bytes(b'Made-up lock.\n')
        self.objects = {'worker.py': self.source.read_bytes(), 'lock.md': self.protocol.read_bytes()}
        self.lock_calls = 0
        self.seal = dict(status='QUALIFIED_AWAITING_CLAUDE_MERGE',
            qualification={k: True for k in P.REQUIRED+P.NEW_REQUIRED},
            sources={'worker.py': P.digest(self.source)},
            sha256={'worker.py': P.digest(self.source)},
            protocol={'lock.md': P.digest(self.protocol)},
            **{'dump-only-references': {}, 'qualification_evidence': {}})

    def git(self, *args):
        if args == ('merge-base', '--is-ancestor', self.ref, 'main'):
            return b''
        if args[0] == 'show' and args[1].startswith(self.ref+':'):
            return self.objects[args[1][41:]]
        raise RuntimeError('Wrong merge SHA in fixture Git authority')

    def lock(self, ref):
        self.assertEqual(ref, self.ref)
        self.lock_calls += 1

    def authorize(self, ref=None):
        path = self.temp/'execution-seal.json'
        save(path, self.seal)
        return P.authority(path, P.digest(path), ref or self.ref,
                           root=self.temp, git_read=self.git, lock_verify=self.lock)

    def test_valid_requires_both(self):
        self.assertEqual(self.authorize(), self.seal)
        self.assertEqual(self.lock_calls, 1)

    def test_wrong_merge(self):
        with self.assertRaisesRegex(RuntimeError, 'Wrong merge'):
            self.authorize('b'*40)

    def test_changed_source_byte(self):
        self.source.write_bytes(b'VALUE = 2\n')
        with self.assertRaisesRegex(RuntimeError, 'source bytes changed'):
            self.authorize()

    def test_private_hash_cannot_authorize_unmerged_dependency(self):
        dependency = self.temp/'dependency.py'
        self.objects['dependency.py'] = b'REVIEWED = True\n'
        dependency.write_bytes(b'REVIEWED = False\n')
        self.seal['sha256']['dependency.py'] = P.digest(dependency)
        with self.assertRaisesRegex(RuntimeError, 'Execution merge source differs'):
            self.authorize()

    def test_existing_seed(self):
        (self.temp/'seed.bin').write_bytes(b'MADE-UP SEED, NOT A CONFIRMATION DRAW')
        with self.assertRaisesRegex(RuntimeError, 'Existing seed or journal'):
            P.seed_state(self.temp, 'run', False)

    def test_existing_journal(self):
        save(self.temp/'seed-journal.json', {'made_up': True})
        with self.assertRaisesRegex(RuntimeError, 'Existing seed or journal'):
            P.seed_state(self.temp, 'run', False)

    def test_unseeded_worker(self):
        with self.assertRaisesRegex(RuntimeError, 'existing seed and journal'):
            P.seed_state(self.temp, 'background', False)

    def test_wrong_output(self):
        with self.assertRaisesRegex(PermissionError, 'Production output'):
            P.output_boundary('data/astra/048l/incorrect-production')

    def test_output_keeps_worktree_junction(self):
        self.assertEqual(P.output_boundary('data/astra/045h'), P.ROOT/'data/astra/045h')

    def test_synthetic_fixture_cannot_authorize_production(self):
        self.seal['synthetic_only'] = True
        with self.assertRaisesRegex(PermissionError, 'cannot authorize production'):
            self.authorize()

    def test_rehearsal_output_isolation(self):
        with self.assertRaisesRegex(PermissionError, 'own scratch child'):
            P.output_boundary('data/astra/045h', rehearsal=True)
        with self.assertRaises(PermissionError):
            P.output_boundary('data/astra/048l2/rehearsal', rehearsal=True)
        P.output_boundary('data/astra/048l2/rehearsal/madeup', rehearsal=True)

    def test_unqualified_worker_seal(self):
        self.seal['qualification']['all_worker_modes'] = False
        with self.assertRaisesRegex(RuntimeError, 'Missing execution qualification'):
            self.authorize()

    def test_incomplete_seal(self):
        self.seal['status'] = 'INCOMPLETE_NO_SEED'
        with self.assertRaisesRegex(RuntimeError, 'Incomplete execution seal'):
            self.authorize()

    def test_changed_lock(self):
        self.protocol.write_bytes(b'Mutated made-up lock.\n')
        with self.assertRaisesRegex(RuntimeError, 'Exact merged protocol'):
            self.authorize()

    def test_missing_original_lock_verification(self):
        def broken(ref):
            raise RuntimeError('Original lock refused')
        self.lock = broken
        with self.assertRaisesRegex(RuntimeError, 'Original lock refused'):
            self.authorize()

    def test_memory_floor_refuses(self):
        original = P.free_gib
        P.free_gib = lambda: 2.99
        try:
            with self.assertRaisesRegex(RuntimeError, 'WAIT: free RAM below 3 GiB'):
                P.memory_floor()
            P.free_gib = lambda: 3.0
            self.assertEqual(P.memory_floor(), 3.0)
        finally:
            P.free_gib = original


def main():
    BASE.mkdir(parents=True, exist_ok=True)
    print('ROOT='+str(P.ROOT), 'OUTPUT='+str(BASE), flush=True)
    parsed = []
    for path in sorted(HERE.glob('048l*.py')):
        ast.parse(path.read_text(encoding='utf-8'), filename=str(path))
        parsed.append(path.name)
    stream = io.StringIO()
    normal = unittest.TextTestRunner(stream=stream, verbosity=2).run(
        unittest.defaultTestLoader.loadTestsFromTestCase(AuthorityTests))
    (BASE/'baseline.txt').write_text(stream.getvalue(), encoding='utf-8')
    original = P.seed_state
    P.seed_state = lambda *args, **kwargs: None
    mutation_stream = io.StringIO()
    try:
        mutation = unittest.TextTestRunner(stream=mutation_stream, verbosity=2).run(
            AuthorityTests('test_existing_journal'))
    finally:
        P.seed_state = original
    (BASE/'mutation-red.txt').write_text(mutation_stream.getvalue(), encoding='utf-8')
    assert normal.wasSuccessful(), stream.getvalue()
    assert not mutation.wasSuccessful() and len(mutation.failures) == 1
    # Actual candidate CLI worker must fail closed before output/science/seed.
    candidate = P.OUT/'execution-seal.json'
    if candidate.exists():
        command = [sys.executable, '-I', '-B', str(HERE/'048l_run.py'), 'background',
            '--campaign', 'g2', '--merged-ref', 'a'*40, '--execution-seal',
            'data/astra/048l2/execution-seal.json', '--seal-sha256', P.digest(candidate)]
        result = subprocess.run(command, cwd=P.ROOT, capture_output=True, text=True)
        (BASE/'candidate-worker-stderr.txt').write_text(result.stderr, encoding='utf-8')
        assert result.returncode != 0 and 'Incomplete execution seal' in result.stderr
        worker_refused = True
    else:
        worker_refused = 'NOT TESTED, prepare candidate first'
    receipt = dict(status='passed', authority_cases=normal.testsRun,
        mutation_disabled='seed_state', mutation_failed_tests=len(mutation.failures),
        mutation_errors=len(mutation.errors), actual_candidate_worker_refused=worker_refused,
        parsed_sources=parsed, science_imported=False, real_seed_accessed=False,
        seven_worker_rehearsal=False,
        limits=['Miniature lock and Git stores substitute for the real external authorities',
                'No production byte scan, FITS, bootstrap or production dispatch executed'])
    save(P.OUT/'authority-checks.json', receipt)
    print(json.dumps(receipt), flush=True)


if __name__ == '__main__':
    main()
