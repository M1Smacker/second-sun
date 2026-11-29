"""One-worker acquisition, truth freeze and locked real validation supervisor."""
import datetime as dt
import importlib
from pathlib import Path
import sys
import traceback
sys.path.insert(0, str(Path(__file__).parent))
C = importlib.import_module('035b_common')


def main():
    print('ROOT', C.ROOT, 'WRITE', C.OUT, flush=True)
    now = dt.datetime.now(dt.timezone(dt.timedelta(hours=3)))
    status = dict(status='running', stage='starting', started=now.isoformat(),
                  expected_finish=(now+dt.timedelta(hours=3)).isoformat(),
                  estimate_note='Unmeasured runtime estimate, not a deadline', workers=1)
    def progress(**updates):
        status.update(updates)
        status['updated'] = dt.datetime.now(dt.timezone(dt.timedelta(hours=3))).isoformat()
        C.write(C.OUT/'progress.json', status)
    scripts = Path(__file__).parent
    sources = [*scripts.glob('035b_*.py'), scripts/'035b_methods.md', scripts/'035_period.py',
               scripts/'035_test.py', scripts/'032_eclipse_fit.py', scripts/'032b_eclipse_fit.py',
               scripts/'032_error_model.py']
    hashes = {p.name: C.digest(p) for p in sources}
    lock = C.OUT/'source-lock.json'
    if lock.exists():
        if C.read(lock) != hashes:
            raise RuntimeError('Source changed since launch; resume refused')
    else:
        C.write(lock, hashes)
    progress()
    try:
        A = importlib.import_module('035b_acquire')
        T = importlib.import_module('035b_truth')
        V = importlib.import_module('035b_validate')
        if not C.read(C.OUT/'synthetic-tests.json')['alias_mutation_increases_half_errors']:
            raise RuntimeError('Synthetic gate not passed')
        progress(stage='acquisition')
        ready = A.main()
        if not ready:
            progress(status='blocked', stage='acquisition', reason='Incomplete acquisition or size limit')
            return
        progress(stage='truth_counts')
        T.main()
        progress(stage='validation')
        verdict = V.main(progress)
        progress(stage='recount')
        importlib.import_module('035b_recount').main()
        progress(status='complete', stage='complete', verdicts=[b['verdict'] for b in verdict['bands']])
    except Exception as exc:
        progress(status='failed', reason=type(exc).__name__)
        # All potentially identifying diagnostics stay in the private redirected log.
        traceback.print_exc()
        raise


if __name__ == '__main__':
    main()
