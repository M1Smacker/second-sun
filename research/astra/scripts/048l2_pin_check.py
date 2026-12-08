"""Diagnose original source pins without changing any input or revealing IDs."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT/'data/astra/048l2'


def main():
    pins = json.loads((ROOT/'data/astra/045/input-hashes.json').read_text(encoding='utf-8'))
    seal = json.loads((OUT/'execution-seal.json').read_text(encoding='utf-8'))
    mismatches = []
    for name,expected in pins['sources'].items():
        raw = (ROOT/name).read_bytes()
        if hashlib.sha256(raw).hexdigest()==expected:
            continue
        lf = raw.replace(b'\r\n',b'\n')
        forms = [form for form,value in (('LF',lf),('CRLF',lf.replace(b'\n',b'\r\n')))
                 if hashlib.sha256(value).hexdigest()==expected]
        mismatches.append(dict(path=name,expected=expected,eol_forms=forms,
            current_sha256=hashlib.sha256(raw).hexdigest(),
            execution_pin_conflicts=seal['sha256'].get(name)!=expected))
    result = dict(source_pins=len(pins['sources']),source_mismatches=len(mismatches),
        eol_only=sum(bool(r['eol_forms']) for r in mismatches),
        content_changes=sum(not r['eol_forms'] for r in mismatches),
        execution_conflicts=sum(r['execution_pin_conflicts'] for r in mismatches),mismatches=mismatches)
    (OUT/'original-source-pin-check.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k!='mismatches'}))


if __name__=='__main__':
    main()
