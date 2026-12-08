"""Preserve T109 missing-file semantics and private per-window tier context.

The sealed window constants and both B/K acceptance rules stay unchanged.
No science source, threshold, placebo, or window is invented here.
"""
import ast
import importlib
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
Q = importlib.import_module('048i_qualification')
U = Q.U


def missing_window(stored_files):
    return not bool(stored_files)


def main():
    # The old event-count proxy labels an existing empty file as missing.
    old_source = ast.parse((HERE/'045d_science.py').read_text(encoding='utf-8'))
    function = next(n for n in old_source.body if isinstance(n, ast.FunctionDef)
                    and n.name == 'known_windows')
    assignment = next(n for n in ast.walk(function) if isinstance(n, ast.Assign)
                      and any(isinstance(t, ast.Name) and t.id == 'row' for t in n.targets))
    witness = dict(sector=0, raw=[], constants={'OBS':{}})
    exec(compile(ast.Module(body=[assignment], type_ignores=[]), '<actual old missing label>', 'exec'), witness)
    assert witness['row']['missing'] is True
    assert missing_window(['existing-empty-group.json']) is False
    assert missing_window([]) is True
    Q.install()
    run = importlib.import_module('048iq_run')
    run.read_guard(U.read(U.OUT/'execution-seal.json'))
    science = importlib.import_module('048i_science')
    runtime = Q.open_runtime('g2')
    baseline, _ = science.saved_background(runtime)
    original = U.read(U.OUT/'known-windows-qualification.json')
    source = U.ROOT/'research/stage3/t109/t109_toi1338_bench.py'
    constants = {}
    for node in ast.parse(source.read_text(encoding='utf-8')).body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            if node.targets[0].id in ('TIC', 'OBS', 'PRED'):
                constants[node.targets[0].id] = ast.literal_eval(node.value)
    star = constants['TIC']
    if str(star) not in runtime.guard.seen['g2']:
        raise PermissionError('Known host outside clean population')
    scorer = science.Scorer(runtime)
    rows = []
    previous = {row['sector']:row for row in original['windows']}
    for sector, (center, sigma) in sorted({**constants['OBS'], **constants['PRED']}.items()):
        raw = [e for e in baseline if e['tic'] == star and e['sector'] == sector]
        ranked = scorer.rank(scorer.frame(raw))
        base = U.ROOT/'data/stage3_g2/r1dev_g2_seen_bcd29c7aabb0'
        files = []
        for kind in ('groups', 'groups_sap'):
            path = base/kind/f'{star}_{sector}.json'
            runtime.guard.allow_design_file(path)
            if path.exists():
                U.read(path)  # Actual sealed-byte guard, not just an existence claim.
                files.append(path.relative_to(U.ROOT).as_posix())
        row = dict(sector=sector, source='OBS' if sector in constants['OBS'] else 'PRED',
                   missing=missing_window(files), empty_events=not bool(raw), stored_files=files,
                   context=ranked, matches={})
        for arm in ('real', 'flip'):
            row['matches'][arm] = {recipe:[e['raw_id'] for e in ranked
                if e['kind'] == arm and e['accepted'][recipe]
                and abs(e['center']-center) <= 3*sigma+.1] for recipe in ('B', 'K')}
            row[arm] = {recipe:bool(ids) for recipe, ids in row['matches'][arm].items()}
            assert row[arm] == previous[sector][arm]
        rows.append(row)
    assert len(rows) == len(previous)
    U.save('known-context-qualification.json', dict(windows=rows,
        placebo=original['placebo'], seed_accessed=False,
        context='Exact T109 sector-local stored groups, both recipes and signs',
        empty_file_regression=dict(old_event_proxy_red=True, file_presence_green=True),
        missing_label_corrections=sum(row['missing'] != previous[row['sector']]['missing'] for row in rows),
        catches_unchanged=True, diagnostic_only=True))
    print(dict(status='complete', windows=len(rows), catches_unchanged=True,
               missing_windows=sum(row['missing'] for row in rows)))


if __name__ == '__main__':
    main()
