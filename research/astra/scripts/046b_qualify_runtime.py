"""Qualify the relocated frozen runtime without drawing or scoring a deck."""
import importlib,sys,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
D=importlib.import_module('046b_runtime')
if __name__=='__main__':
    runtime=D.open_runtime(sys.argv[1])
    D.U.save('runtime-qualified-'+sys.argv[1]+'.json',dict(status='initialized',science_root=str(runtime.C.__file__)))
    print('PASS: guarded frozen runtime initialized')
