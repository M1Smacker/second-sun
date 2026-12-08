"""Execution authority checks. Standard library only, before any science/seed.

The rehearsal substitutes a miniature package and Git object store, not the
checks. An incomplete seal is deliberately never execution authority.
"""
import hashlib
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[3]
HERE = ROOT/'research/astra/scripts'
OUT = ROOT/'data/astra/048l2'
REQUIRED = ('amendments', 'choosing', 'raw_identity', 'full_zero', 'known',
            'synthetic', 'driver_resume', 'aggregation', 'read_closure', 'timing')
NEW_REQUIRED = ('cli_rehearsal', 'all_worker_modes', 'killed_worker_resume',
                'refusal_mutations', 'rehearsal_isolation')


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(4*1024*1024), b''):
            h.update(block)
    return h.hexdigest()


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def git(*args):
    return subprocess.run(['git', *args], cwd=ROOT, check=True,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE).stdout


def member(root, name):
    path = root/name
    if Path(name).is_absolute() or '..' in Path(name).parts:
        raise PermissionError('Seal path escape')
    # Data junctions are intentional; pin names must remain lexical worktree paths.
    if not path.is_relative_to(root):
        raise PermissionError('Seal root escape')
    return path


def output_boundary(output, rehearsal=False):
    path = (ROOT/output).resolve()
    if rehearsal:
        base = (OUT/'rehearsal').resolve()
        if not path.is_relative_to(base) or len(path.relative_to(base).parts) != 1:
            raise PermissionError('Rehearsal requires its own scratch child')
    elif path != (ROOT/'data/astra/045h').resolve():
        raise PermissionError('Production output must be data/astra/045h')
    # Preserve the worktree data junction for the inner harness's lexical fence.
    # Resolved paths above prove location, but are not the harness access path.
    return OUT/'rehearsal'/path.relative_to(base).parts[0] if rehearsal else ROOT/'data/astra/045h'


def source_identity(seal, root, ref, git_read):
    if not re.fullmatch('[0-9a-f]{40}', ref or ''):
        raise RuntimeError('Full Claude execution merge SHA required')
    git_read('merge-base', '--is-ancestor', ref, 'main')
    # The inherited seal's `sources` is narrower than its conservative Python
    # superset. Compare EVERY pinned Python dependency before importing even
    # the original verifier; a changed private hash cannot authorize new code.
    executable = {name: expected for name, expected in seal['sha256'].items()
                  if name.endswith('.py')}
    executable.update(seal['sources'])
    for name, expected in executable.items():
        path = member(root, name)
        if digest(path) != expected or seal['sha256'].get(name) != expected:
            raise RuntimeError('Execution source bytes changed')
        if path.read_bytes().replace(b'\r\n', b'\n') != git_read(
                'show', ref+':'+name).replace(b'\r\n', b'\n'):
            raise RuntimeError('Execution merge source differs')
    for name, expected in seal['protocol'].items():
        path = member(root, name)
        if digest(path) != expected or path.read_bytes() != git_read('show', ref+':'+name):
            raise RuntimeError('Exact merged protocol differs')


def authority(seal_path, expected, ref, *, root=ROOT, git_read=git,
              lock_verify=None, rehearsal=False):
    """Both seals in the calling process; no source trust from private flags alone."""
    if not re.fullmatch('[0-9a-f]{64}', expected or '') or digest(seal_path) != expected:
        raise RuntimeError('Pinned execution seal digest differs')
    seal = read(seal_path)
    if seal.get('synthetic_only') and not rehearsal:
        raise PermissionError('Synthetic fixture cannot authorize production')
    if seal['status'] != 'QUALIFIED_AWAITING_CLAUDE_MERGE':
        raise RuntimeError('Incomplete execution seal; no seed or worker permitted')
    if not all(seal['qualification'].get(k) is True for k in REQUIRED+NEW_REQUIRED):
        raise RuntimeError('Missing execution qualification')
    source_identity(seal, root, ref, git_read)
    if lock_verify is None:
        # The original verifier scans raw inputs. Do not begin that work below
        # the brief's memory floor, even if a candidate is otherwise qualified.
        memory_floor()
        # Import the original verifier only after verifying execution source bytes.
        import importlib.util
        path = root/'research/astra/scripts/045_verify.py'
        if seal['sha256'].get(path.relative_to(root).as_posix()) != digest(path):
            raise RuntimeError('Unsealed original lock verifier')
        spec = importlib.util.spec_from_file_location('lock048l', path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        lock_verify = module.verify
    lock_verify(ref)
    # Amendment 7 references stay out of this general byte scan. Their actual
    # opens/hash reads must pass the qualified dump caller, never this verifier.
    if set(seal['sha256']) & set(seal['dump-only-references']):
        raise RuntimeError('Dump references leaked into general read authority')
    for name, expected_hash in seal['sha256'].items():
        if digest(member(root, name)) != expected_hash:
            raise RuntimeError('Execution input bytes differ')
    for name, expected_hash in seal['qualification_evidence'].items():
        if digest(member(root, name)) != expected_hash:
            raise RuntimeError('Qualification evidence changed')
    return seal


def seed_state(output, mode, resume):
    seed, journal = ((output/name).exists() for name in ('seed.bin', 'seed-journal.json'))
    if mode == 'run' and not resume:
        if seed or journal:
            raise RuntimeError('Existing seed or journal requires explicit identical resume')
    elif not (seed and journal):
        raise RuntimeError('Resume/worker requires the existing seed and journal')


def free_gib():
    import ctypes
    state = ctypes.create_string_buffer(64)
    ctypes.c_ulong.from_buffer(state).value = 64
    if not ctypes.windll.kernel32.GlobalMemoryStatusEx(state):
        raise RuntimeError('Cannot measure free RAM')
    return ctypes.c_ulonglong.from_buffer(state, 16).value/2**30


def memory_floor():
    value = free_gib()
    if value < 3:
        raise RuntimeError('WAIT: free RAM below 3 GiB')
    return value


def wait_memory():
    """Preparation-only wait required by 048l2; production still refuses."""
    import time
    started = time.monotonic()
    while free_gib() < 3:
        if time.monotonic()-started >= 10800:
            raise RuntimeError('Free RAM stayed below 3 GiB for three hours')
        print('WAIT: free RAM below 3 GiB; preparation recheck in 120 seconds',flush=True)
        time.sleep(120)
    return memory_floor()
