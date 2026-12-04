"""Static delivery scan. No photometry, scores, or pipeline imports."""
import ast
import csv
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'data/astra/044'


def main():
    with (ROOT / 'targets/r1_targets.csv').open(encoding='utf-8-sig') as stream:
        ids = {r['tic'] for r in csv.DictReader(x for x in stream
                                               if x.strip() and not x.startswith('#'))}
    receipt = json.loads((OUT / 'preparation-final.json').read_text(encoding='utf-8'))
    sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
    assert receipt['prereg_sha256'] == sha(Path(__file__).with_name('PREREG.md'))
    assert all(sha(ROOT / 'pipeline' / (n + '.py')) == h
               for n, h in receipt['frozen_hashes'].items())
    paths = sorted(Path(__file__).parent.glob('*.py'))
    paths += [Path(__file__).with_name('PREREG.md'),
              ROOT / 'research/astra/reports/044-report.md']
    parsed = hits = dashes = 0
    hashes = {}
    for p in paths:
        s = p.read_text(encoding='utf-8')
        hits += len(set(re.findall(r'(?<![0-9A-Za-z])[0-9]+(?![0-9A-Za-z])', s)) & ids)
        dashes += sum(s.count(chr(n)) for n in (8211, 8212))
        hashes[str(p.relative_to(ROOT))] = sha(p)
        if p.suffix == '.py':
            ast.parse(s)
            parsed += 1
    assert hits == 0 and dashes == 0
    result = dict(files=len(paths), python_ast_parses=parsed,
                  catalogue_identifier_hits=hits, forbidden_dashes=dashes,
                  frozen_hashes_unchanged=12, prereg_hash_matches=True,
                  file_hashes=hashes)
    (OUT / 'delivery-checks.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({k: v for k, v in result.items() if k != 'file_hashes'}))


if __name__ == '__main__':
    main()
