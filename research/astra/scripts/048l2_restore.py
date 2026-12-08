"""Apply the standing run-only EOL restoration, never semantic input repair.

Authority: RESUME 8 Dec, 09:37, authorized run-only restoration of any manifest
text; restore_pinned_eol.py documents the earlier source restoration. All paths
here must be inside research/astra, and every target must match original pins.
"""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT/'data/astra/048l2'


def digest(b):
    return hashlib.sha256(b).hexdigest()


def main():
    diagnostic = json.loads((OUT/'original-source-pin-check.json').read_text(encoding='utf-8'))
    assert diagnostic['content_changes']==0
    plan = []
    for row in diagnostic['mismatches']:
        path = ROOT/row['path']
        assert path.resolve().is_relative_to((ROOT/'research/astra').resolve())
        raw = path.read_bytes()
        assert digest(raw) in (row['current_sha256'],row['expected'])
        lf = raw.replace(b'\r\n',b'\n')
        variants = (lf,lf.replace(b'\n',b'\r\n'))
        matching = [v for v in variants if digest(v)==row['expected']]
        assert matching and matching[0].replace(b'\r\n',b'\n')==lf
        plan.append((path,raw,matching[0],row))
    receipt = []
    for path,before,after,row in plan:
        if before!=after:
            path.write_bytes(after)
        assert path.read_bytes()==after
        receipt.append(dict(path=row['path'],before_sha256=row['current_sha256'],
            after_sha256=digest(after),normalized_sha256=digest(after.replace(b'\r\n',b'\n')),
            normalized_equal=True,execution_pin_conflicts=row['execution_pin_conflicts']))
    (OUT/'eol-restoration.json').write_text(json.dumps(dict(status='passed',
        restored=len(receipt),content_changes=0,files=receipt),indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(status='passed',restored=len(receipt),content_changes=0)))


if __name__=='__main__':
    main()
