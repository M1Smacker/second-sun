"""Amendment 7: caller-restricted dump references, separate from general reads.

The audit hook refuses before OS open. Wrappers record successful returns from
Python's open APIs. Hash reads are labelled separately and do not parse flux.
"""
import builtins
import io
import json
import os
from pathlib import Path
import sys


def dump_stack():
    frames = []
    frame = sys._getframe(1)
    while frame:
        frames.append((Path(frame.f_code.co_filename).name, frame.f_code.co_name))
        frame = frame.f_back
    # Runtime source is a sealed relocated copy of stage2_search.py.
    return (('stage2_search.py', 'dumps_for') in frames and
            ('033_inputs.py', 'dumps_for') in frames), frames


def install(U, seal):
    sys.pycache_prefix = str(U.OUT/'pycache')
    data, out = (U.ROOT/'data').resolve(), U.OUT.resolve()
    allowed = {(U.ROOT/p).resolve(): h for p,h in seal['sha256'].items()}
    dump = {(U.ROOT/p).resolve(): h for p,h in seal['dump-only-references'].items()}
    assert len(dump) == 56 and not (set(allowed) & set(dump))
    names = {(U.ROOT/p).resolve():p for p in seal['dump-only-references']}
    verified = set()
    active = False
    original = builtins.open, io.open, os.open

    def resolve(path):
        if isinstance(path, int):
            return None
        return Path(os.path.abspath(os.fsdecode(path))).resolve()

    def record(path, api, verification=False):
        resolved = resolve(path)
        if resolved not in dump:
            return
        ok, frames = dump_stack()
        if not ok:
            raise PermissionError('Dump-only caller refused')
        value = dict(path=names[resolved], pid=os.getpid(), api=api,
                     caller=frames, event='successful_open', verification=verification)
        with original[0](U.OUT/f'dump-opens-{os.getpid()}.jsonl', 'a', encoding='utf-8') as f:
            f.write(json.dumps(value)+'\n')

    def audit(event, args):
        nonlocal active
        if active or event != 'open' or isinstance(args[0], int):
            return
        path, _, flags = args
        resolved = resolve(path)
        if resolved in dump:
            if flags & (os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND):
                raise PermissionError('Dump-only write refused')
            ok, frames = dump_stack()
            if not ok:
                raise PermissionError('Dump-only caller refused')
            instrumented = any(name == '048j_dump_guard.py' and function in ('opened', 'os_open')
                               for name, function in frames)
            # A real successful open must pass a wrapper that records its return.
            # Nonexistent sys.audit probes in synthetic tests perform no OS I/O.
            if not instrumented and resolved.is_file():
                raise PermissionError('Uninstrumented dump open refused')
            expected = dump[resolved]
        else:
            if flags & (os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND):
                return  # Existing harness checks writes.
            if resolved.is_relative_to(out):
                return
            if not (resolved.is_relative_to(U.ROOT) or resolved.is_relative_to(data)):
                return
            expected = allowed.get(resolved)
            if expected is None:
                raise PermissionError('Unsealed project read refused')
        if resolved not in verified:
            active = True
            try:
                # Use the worktree data junction, required by the inner harness.
                if U.digest(Path(os.path.abspath(os.fsdecode(path)))) != expected:
                    raise RuntimeError('Sealed project read bytes changed')
                verified.add(resolved)
            finally:
                active = False

    def wrap(fn, api):
        def opened(path, *args, **kwargs):
            value = fn(path, *args, **kwargs)
            try:
                record(path, api, active)
            except BaseException:
                value.close()
                raise
            return value
        return opened

    sys.addaudithook(audit)
    builtins.open = wrap(original[0], 'builtins.open')
    io.open = wrap(original[1], 'io.open')
    def os_open(path, *args, **kwargs):
        fd = original[2](path, *args, **kwargs)
        try:
            record(path, 'os.open', active)
        except BaseException:
            os.close(fd)
            raise
        return fd
    os.open = os_open
    return verified
