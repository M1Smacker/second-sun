"""Extract predecessor adapters with read-only git; relocate data to this task."""
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[3]
HERE = ROOT/'research/astra/scripts'
for suffix in ('runtime', 'science', 'qualification', 'source_check', 'verify'):
    old = f'research/astra/scripts/048e_{suffix}.py'
    dest = HERE/f'048g_{suffix}.py'
    if dest.exists():
        raise RuntimeError('Refusing existing destination')
    raw = subprocess.run(['git', 'show', 'astra/048e-k-seal:'+old], cwd=ROOT,
                         check=True, capture_output=True).stdout
    dest.write_bytes(raw.replace(b'048e', b'048g'))
print('Extracted five adapters; data output data/astra/048g only')
