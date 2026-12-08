"""Undo run-only newline restoration using read-only Git and exact comparisons.

Run only after science replay children finish. Pinned execution bytes require
restoration again before a subsequent attempt; no pin is changed here.
"""
import hashlib
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT/'data/astra/048g'
receipt = json.loads((OUT/'eol-restore-receipt.json').read_text(encoding='utf-8'))
rows = []
for row in receipt['files']:
    relative = row['path']
    if not relative.startswith('research/astra/scripts/031_') or '..' in Path(relative).parts:
        raise RuntimeError('Unexpected newline-restoration target')
    path = ROOT/relative
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != row['expected']:
        raise RuntimeError('Pinned working bytes changed before cleanup')
    index = subprocess.run(['git', 'show', 'HEAD:'+relative], cwd=ROOT,
                           check=True, capture_output=True).stdout
    if raw.replace(b'\r\n', b'\n') != index.replace(b'\r\n', b'\n'):
        raise RuntimeError('Cleanup would change content')
    path.write_bytes(index)
    rows.append(dict(path=relative, pinned_sha256=row['expected'],
                     restored_workcopy_sha256=hashlib.sha256(index).hexdigest()))
result = dict(status='WORKCOPY_NEWLINES_RESTORED', files=rows,
              count=len(rows), content_changed=False, git_writes=False,
              next_run_requires_pinned_eol_restoration=True)
(OUT/'workcopy-restore-receipt.json').write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')
print(json.dumps({k:v for k,v in result.items() if k != 'files'}))
