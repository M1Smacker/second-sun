"""Make standalone relocated synthetic checks, retaining actual child fixtures."""
from pathlib import Path

HERE = Path(__file__).resolve().parent
bootstrap = """import sys
from pathlib import Path
import importlib
sys.path.insert(0, str(Path(__file__).resolve().parent))
importlib.import_module('048g_qualification').install()
"""
for suffix in ('checks', 'integration_checks', 'driver_checks', 'amendment_checks', 'input_guard_checks'):
    dest = HERE/('048g_fixture_'+suffix+'.py')
    if dest.exists():
        raise RuntimeError('Refusing existing fixture source')
    text = (HERE/('045h_'+suffix+'.py')).read_text(encoding='utf-8')
    text = text.replace('045h', '048gq')
    dest.write_bytes((bootstrap+text).encode('utf-8'))
print('Prepared five standalone synthetic check modules; data only 048g')
