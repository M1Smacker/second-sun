"""045h guarded relocation; outputs restricted to this brief, no seed access."""
import importlib
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
U = importlib.import_module('045c_common')
U.OUT = U.ROOT/'data/astra/045h'


def adapter():
    text = (HERE/'045c_runtime.py').read_text(encoding='utf-8')
    text = text.replace('045c', '045h').replace("'045h_common'", "'045c_common'")
    text = text.replace("NUMBA_NUM_THREADS='2'", "NUMBA_NUM_THREADS='1'")
    text = text.replace("    U.save('runtime-source-receipt.json', receipt)",
        "    if (OUT/'runtime-source-receipt.json').exists():\n"
        "        if U.read(OUT/'runtime-source-receipt.json') != receipt:\n"
        "            raise RuntimeError('Runtime source receipt changed')\n"
        "    else:\n"
        "        U.save('runtime-source-receipt.json', receipt)")
    module = types.ModuleType('runtime045h')
    module.__file__ = str(HERE/'045c_runtime.py')
    sys.modules[module.__name__] = module
    exec(compile(text, module.__file__, 'exec'), module.__dict__)
    return module


def open_runtime(campaign):
    runtime = adapter().Runtime(campaign)
    for name in ('hosts.json', 'visits.json', 'input-hashes.json', 'package.json'):
        runtime.guard.reads.add((U.ROOT/'data/astra/045'/name).resolve())
    return runtime
