"""Static delivery receipt only. No science, verification logs or seeds read."""
import ast
import importlib
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
U = importlib.import_module('045c_common')
R = importlib.import_module('045b_run')


def main():
    paths = [U.SCRIPTS/name for name in R.SOURCES]
    paths += [Path(__file__), U.ROOT/'research/astra/reports/045c-report.md']
    for path in paths:
        text = path.read_text(encoding='utf-8')
        if path.suffix == '.py':
            ast.parse(text)
        if any(c in text for c in ('\u2013', '\u2014', '\x00')):
            raise ValueError('Forbidden dash or NUL in delivery')
        if any(line != line.rstrip() for line in text.splitlines()):
            raise ValueError('Trailing whitespace in delivery')
    pins = U.read(U.ROOT/'data/astra/045/input-hashes.json')['sources']
    frozen = ('stage2_search', 'detect_v2', 'audit_all', 'audit_paths', 'common_time',
              'stage3_core', 'stage3', 'sap_twin', 'stage3_report', 'dataset', 'vopts', 'petrova_mask')
    for name in frozen:
        relative = 'pipeline/'+name+'.py'
        if U.digest(U.ROOT/relative) != pins[relative]:
            raise RuntimeError('Frozen original changed')
    receipt = dict(status='STATIC_DELIVERY_CHECKS_PASS', parsed_python_files=len(paths)-1,
        delivery_sha256={p.relative_to(U.ROOT).as_posix():U.digest(p) for p in paths},
        frozen_originals_unchanged=len(frozen),
        exclusions=['Not full input verification', 'Not runtime qualification', 'Not independent review'])
    U.save('delivery.json', receipt)
    print(receipt['status'], 'parsed', receipt['parsed_python_files'], 'frozen', len(frozen))


if __name__ == '__main__':
    main()
