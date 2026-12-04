"""T194 relocated guarded frozen runtime. Private outputs only 046b."""
import importlib,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
U=importlib.import_module('045c_common')
U.OUT=U.ROOT/'data/astra/046b'
def adapter():
    source=(HERE/'045c_runtime.py').read_text(encoding='utf-8')
    source=source.replace('045c','046b').replace("'046b_common'","'045c_common'")
    source=source.replace('second-sun-astra2','second-sun-astra4')
    module=types.ModuleType('runtime046b'); module.__file__=str(HERE/'045c_runtime.py')
    sys.modules[module.__name__]=module
    exec(compile(source,module.__file__,'exec'),module.__dict__)
    return module

def open_runtime(campaign):
    runtime=adapter().Runtime(campaign)
    for name in ('hosts.json','visits.json','input-hashes.json','package.json'):
        runtime.guard.reads.add((U.ROOT/'data/astra/045'/name).resolve())
    return runtime
