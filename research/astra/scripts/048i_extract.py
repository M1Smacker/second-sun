"""Materialize predecessor helpers using read-only Git operations."""
import pathlib
import subprocess

ROOT = pathlib.Path(__file__).resolve().parents[3]
names = subprocess.check_output([
    'git', 'ls-tree', '-r', '--name-only', 'astra/048h-k-seal',
    'research/astra/scripts'], cwd=ROOT).decode().splitlines()
names = [n for n in names if pathlib.Path(n).name.startswith(('048g_', '048h_'))]
for name in names:
    target = ROOT / name
    if not target.exists():
        target.write_bytes(subprocess.check_output([
            'git', 'show', 'astra/048h-k-seal:' + name], cwd=ROOT))
print('Predecessor helper count:', len(names))
