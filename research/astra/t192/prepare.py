"""Metadata-only census and scorer-width audit. Never imports pipeline code.

Run with D:\\second-sun\\.venv\\Scripts\\python.exe -I -B
research/astra/t192/prepare.py. Output stays under data/astra/044/.
"""
import ast
import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'data/astra/044'
FROZEN = ('stage2_search', 'detect_v2', 'audit_all', 'audit_paths', 'common_time',
          'stage3_core', 'stage3', 'sap_twin', 'stage3_report', 'dataset', 'vopts',
          'petrova_mask')


def rows(path):
    with path.open(encoding='utf-8-sig') as stream:
        return list(csv.DictReader(line for line in stream
                                   if line.strip() and not line.lstrip().startswith('#')))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    print('ROOT=' + str(ROOT))
    print('OUT=' + str(OUT))
    source = ROOT / 'targets/r1_targets.csv'
    cat = ROOT / 'research/astra/tools/fence_catalog'
    targets = rows(source)
    design = {r['tic'] for r in targets if r['list'] in {'g2', 'g3'} and r['design_seen'] == '1'}
    fence = {r['tic'] for r in targets if r['list'] == 'g1' or r['design_seen'] == '0'}
    cross = rows(cat / 'r1_crossmatch_2026-12-03.csv')
    keys = {(k, r[k]) for r in cross if r['tic'] in fence
            for k in ('gaia_dr2', 'gaia_dr3') if r[k].isdigit() and int(r[k]) > 0}
    aliases = {r['tic'] for r in cross if any((k, r[k]) in keys
               for k in ('gaia_dr2', 'gaia_dr3'))} & design
    quarantine = {r['design_tic'] for r in rows(cat / 'scene_quarantine_2026-12-03.csv')}
    print(json.dumps(dict(design=len(design), cross_fence_identity=len(aliases),
                          scene=len(quarantine & design),
                          overlap=len(aliases & quarantine))))
    assert (len(design) == 704 and len(aliases) == 1
            and len((quarantine & design) - aliases) == 7
            and len(aliases | (quarantine & design)) == 8)
    clean = design - aliases - quarantine
    assert len(clean) == 696 and not clean & fence
    tree = ast.parse((ROOT / 'pipeline/detect_v2.py').read_text(encoding='utf-8'))
    fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'box_scores')
    # Evaluate only the width arithmetic, never a score or module initialization.
    width = next(n.value for n in fn.body if isinstance(n, ast.Assign)
                 and any(isinstance(t, ast.Name) and t.id == 'w' for t in n.targets))
    expr = compile(ast.Expression(body=width), '<frozen-width-expression>', 'eval')
    records = []
    for cadence, bin_minutes in ((20/60, 10), (2, 10), (200/60, 10), (10, 10), (30, 30)):
        for requested in (0.75, 1, 1.5, 2, 2.5):
            n = eval(expr, {'__builtins__': {}, 'max': max, 'int': int, 'round': round},
                     {'dur_h': requested, 'bin_min': bin_minutes})
            records.append(dict(cadence_min=cadence, bin_min=bin_minutes,
                                requested_h=requested, bins=n, effective_h=n * bin_minutes / 60))
    hashes = {name: digest(ROOT / 'pipeline' / (name + '.py')) for name in FROZEN}
    receipt = dict(status='PREPARATION_ONLY_NO_SCORES', original_design=len(design),
                   alias_excluded=len(aliases), scene_rows=len(quarantine & design),
                   scene_additional_excluded=len((quarantine & design) - aliases),
                   exclusion_overlap=len(aliases & quarantine),
                   eligible_design=len(clean), pilot_overlap_verified=False,
                   fresh_hosts=None, pilot_hosts=None, effective_widths=records,
                   frozen_hashes=hashes, input_hashes={p.name: digest(p) for p in
                   (source, cat / 'r1_crossmatch_2026-12-03.csv',
                    cat / 'scene_quarantine_2026-12-03.csv')},
                   prereg_sha256=digest(Path(__file__).with_name('PREREG.md')))
    OUT.mkdir(parents=True, exist_ok=True)
    dest = OUT / 'preparation-final.json'
    if dest.exists():
        previous = json.loads(dest.read_text(encoding='utf-8'))
        assert previous == receipt, 'Preparation inputs changed; preserve old receipt'
    else:
        dest.write_text(json.dumps(receipt, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({k: v for k, v in receipt.items()
                      if k not in {'effective_widths', 'frozen_hashes', 'input_hashes'}}))


if __name__ == '__main__':
    main()
