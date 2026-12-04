"""045d relocation of the guarded adapter, never importing the live pipeline.

The old sources stay intact. All effective writes and child caches use 045d.
"""
import importlib
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
U = importlib.import_module('045c_common')
U.OUT = U.ROOT/'data/astra/045d'


def adapter():
    text = (HERE/'045c_runtime.py').read_text(encoding='utf-8')
    text = text.replace('045c', '045d').replace("'045d_common'", "'045c_common'")
    text = text.replace("NUMBA_NUM_THREADS='2'", "NUMBA_NUM_THREADS='1'")
    text = text.replace("    U.save('runtime-source-receipt.json', receipt)",
        "    if (OUT/'runtime-source-receipt.json').exists():\n"
        "        if U.read(OUT/'runtime-source-receipt.json') != receipt:\n"
        "            raise RuntimeError('Runtime source receipt changed')\n"
        "    else:\n"
        "        U.save('runtime-source-receipt.json', receipt)")
    # Source module path remains the reviewed source, only its runtime globals
    # and guard output boundary change. No physical inputs are substituted.
    import types
    module = types.ModuleType('runtime045d')
    module.__file__ = str(HERE/'045c_runtime.py')
    sys.modules[module.__name__] = module
    exec(compile(text, module.__file__, 'exec'), module.__dict__)
    return module


def open_runtime(campaign):
    runtime = adapter().Runtime(campaign)
    # The adapter read these before installing the guard. Subsequent scorers
    # need the same immutable metadata, never another population.
    for name in ('hosts.json', 'visits.json', 'input-hashes.json', 'package.json'):
        runtime.guard.reads.add((U.ROOT/'data/astra/045'/name).resolve())
    return runtime
