"""Full clean choosing replay under amendment 2. No seed or fresh draws."""
import importlib
from pathlib import Path
import sys
import types

sys.path.insert(0, str(Path(__file__).resolve().parent))
D = importlib.import_module('045h_runtime')
U = D.U


def main(campaign):
    source = (U.SCRIPTS/'045d_reproduce.py').read_text(encoding='utf-8')
    source = source[:source.index("\nif __name__ == '__main__':")]
    source = source.replace("'045d_runtime'", "'045h_runtime'").replace("'045d_science'", "'045h_science'")
    source = source.replace("        rows.append(row)", "        rows.append(row)\n"
        "        U.save(f'explained-differences-{campaign}.json', scorer.explained)")
    source = source.replace('    rows = []', "    rows = []\n"
        "    U.save(f'choosing-reproduction-{campaign}.json', dict(status='running', rows=[]))")
    namespace = dict(__file__=str(U.SCRIPTS/'045d_reproduce.py'), __name__='reproduce045h')
    exec(compile(source, '<045h choosing reproduction>', 'exec'), namespace)
    try:
        namespace['main'](campaign)
    except RuntimeError as error:
        path = U.OUT/f'choosing-reproduction-{campaign}.json'
        if path.exists():
            U.save(path.name, dict(U.read(path), status='stopped', failure=str(error), seed_accessed=False))
        raise


if __name__ == '__main__':
    if len(sys.argv) != 2 or sys.argv[1] not in ('g2', 'g3'):
        raise RuntimeError('Specify g2 or g3')
    main(sys.argv[1])
