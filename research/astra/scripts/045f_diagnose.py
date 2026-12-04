"""Capture only the stopped choosing trial, never waive the identity gate."""
import importlib
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
D = importlib.import_module('045f_runtime')
U = D.U


def main():
    Science = importlib.import_module('045f_science')
    clean, _, _, _ = D.adapter().physical_guard()
    path = U.ROOT/'data/astra/033/records/choosing-g2.json'
    records = sorted((r for r in U.read(path) if int(r['star']) in clean and r['observed']),
                     key=lambda r:r['trial'])
    completed = len(U.read(U.OUT/'choosing-reproduction-g2.json')['rows'])
    stopped = records[completed]
    original_read, original_save = U.read, U.save
    U.read = lambda p: [stopped] if p == path else original_read(p)
    def save(name, value):
        if name.startswith(('choosing-reproduction-', 'unexplained-identity-', 'explained-differences-')):
            name = 'diagnostic-repeat/'+name
        original_save(name, value)
    U.save = save
    original_check = Science.Scorer.identity_check
    captured = []
    def capture(self, full, after, frame, record, arm):
        try:
            original_check(self, full, after, frame, record, arm)
        except RuntimeError:
            original_save('sap-blocker-context.json', dict(before=full, after=after,
                record=record, arm=arm, completed_before=completed))
            captured.append(True)
            raise
    Science.Scorer.identity_check = capture
    source = (U.SCRIPTS/'045d_reproduce.py').read_text(encoding='utf-8')
    source = source[:source.index("\nif __name__ == '__main__':")]
    source = source.replace("'045d_runtime'", "'045f_runtime'").replace("'045d_science'", "'045f_science'")
    ns = dict(__file__=str(U.SCRIPTS/'045d_reproduce.py'), __name__='diagnostic')
    exec(compile(source, '<stopped trial capture>', 'exec'), ns)
    try:
        ns['main']('g2')
    except RuntimeError as error:
        if not captured or str(error) != 'Unexplained untouched difference: not solely common and consequences':
            raise
    else:
        raise AssertionError('Stopped trial unexpectedly passed')
    print(dict(status='SAME_REFUSAL_REPRODUCED', captured=True, gate_relaxed=False, seed_accessed=False))


if __name__ == '__main__':
    main()
