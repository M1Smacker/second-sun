"""048g-only relocation of the guarded 045h runtime. No seed access."""
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
text = (HERE/'045h_runtime.py').read_text(encoding='utf-8').replace('045h', '048g')
anchor = "    module = types.ModuleType('runtime048g')"
assert text.count(anchor) == 1
text = text.replace(anchor,
    "    text = text.replace('second-sun-astra2', 'second-sun-astra')\n"+anchor)
base = types.ModuleType('runtime048g_adapter')
base.__file__ = str(HERE/'045h_runtime.py')
sys.modules[base.__name__] = base
exec(compile(text, base.__file__, 'exec'), base.__dict__)
U, adapter, open_runtime = base.U, base.adapter, base.open_runtime
