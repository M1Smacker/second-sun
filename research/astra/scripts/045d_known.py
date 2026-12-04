"""Bounded published-system diagnostic and sealed-source placebo lookup."""
import ast
import importlib
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
D = importlib.import_module('045d_runtime')
U = D.U


def main():
    Science = importlib.import_module('045d_science')
    D.adapter().physical_guard()
    sources = list((U.ROOT/'research/stage3/t109').glob('*.py'))
    mentions = sum('placebo' in p.read_text(encoding='utf-8').lower() for p in sources)
    runtime = D.open_runtime('g2')
    baseline, _ = Science.saved_background(runtime)
    result = Science.known_windows(runtime, baseline)
    rows = result['windows']
    star = next(ast.literal_eval(n.value) for n in ast.parse((U.ROOT/
        'research/stage3/t109/t109_toi1338_bench.py').read_text(encoding='utf-8')).body
        if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'TIC' for t in n.targets))
    source = U.ROOT/'data/stage3_g2/r1dev_g2_seen_bcd29c7aabb0'
    for row in rows:
        row['no_stored_event_rows'] = row['missing']
        row['missing'] = not any((source/kind/f'{star}_{row["sector"]}.json').exists()
                                 for kind in ('groups', 'groups_sap'))
    counts = {arm:{r:sum(row[arm][r] for row in rows) for r in ('B', 'K')}
              for arm in ('real', 'flip')}
    result.update(counts=counts, missing_windows=sum(row['missing'] for row in rows),
                  sealed_t109_sources_examined=len(sources), placebo_source_mentions=mentions,
                  B_six_of_thirteen_reproduced=counts['real']['B'] == 6,
                  seed_accessed=False)
    U.save('known-windows.json', result)
    print({k:v for k, v in result.items() if k != 'windows'}, flush=True)
    if counts['real']['B'] != 6:
        raise RuntimeError('Known-system B does not reproduce six of thirteen')


if __name__ == '__main__':
    main()
