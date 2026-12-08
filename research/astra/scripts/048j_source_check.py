"""Check candidate source bytes without importing science or altering pins."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT/'data/astra/048j'
seal = json.loads((OUT/'execution-seal.json').read_text(encoding='utf-8'))
changed = []
checked = 0
for name, expected in seal['sha256'].items():
    if not name.endswith('.py'):
        continue
    checked += 1
    raw = (ROOT/name).read_bytes()
    actual = hashlib.sha256(raw).hexdigest()
    if actual != expected:
        changed.append(dict(path=name, expected=expected, actual=actual,
                            lf_sha256=hashlib.sha256(raw.replace(b'\r\n', b'\n')).hexdigest()))
result = dict(checked=checked, mismatches=changed, seed_accessed=False,
              byte_mismatches=len(changed),
              normalized_matches=sum(row['lf_sha256'] == row['expected'] for row in changed))
(OUT/'source-check.json').write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')
print(json.dumps({k:v for k,v in result.items() if k != 'mismatches'}))
