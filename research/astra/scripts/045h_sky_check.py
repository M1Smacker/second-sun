"""Check every available sealed design FITS with the actual runtime guard.

No light-curve arrays, searches, seed or input exclusions. Private receipts only.
"""
from collections import Counter
from datetime import datetime, timedelta, timezone
import importlib
from pathlib import Path
import sys
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent))
D = importlib.import_module('045h_runtime')
U = D.U


def main():
    adapter = D.adapter()
    clean, metadata, F, _ = adapter.physical_guard()
    from astropy.io import fits
    visits = [v for v in U.read(U.ROOT/'data/astra/045/visits.json') if v['available']]
    if len({v['path'] for v in visits}) != len(visits):
        raise RuntimeError('Duplicate sealed FITS path')
    pins = U.read(U.ROOT/'data/astra/045/input-hashes.json')['files']
    def allow(path):
        if int(path.parent.name) not in clean:
            raise PermissionError('Non-design FITS refused before open')
    runtime = SimpleNamespace(listed={v['path']:v for v in visits}, pins=pins,
        valid=set(), guard=SimpleNamespace(allow_design_file=allow),
        fits=fits, F=F, metadata=metadata)
    counts, failures = Counter(), []
    now = datetime.now(timezone(timedelta(hours=3)))
    U.save('sky-progress.json', dict(status='running', total=len(visits), checked=0,
        started=now.isoformat(), expected_finish=(now+timedelta(minutes=20)).isoformat()))
    for index, visit in enumerate(visits):
        runtime.campaign = visit['campaign']
        try:
            adapter.Runtime.check_file(runtime, U.ROOT/visit['path'])
            counts[visit['campaign']+'_passed'] += 1
        except (PermissionError, RuntimeError, OSError, ValueError) as error:
            failures.append(dict(path=visit['path'], campaign=visit['campaign'],
                reason=str(error), error_type=type(error).__name__))
            counts[visit['campaign']+'_failed'] += 1
        if (index+1) % 1000 == 0:
            U.save('sky-progress.json', dict(status='running', total=len(visits), checked=index+1))
    result = dict(status='passed' if not failures else 'failed', checked=len(visits),
        counts=dict(counts), failures=failures, seed_accessed=False,
        scope='All available sealed design FITS, actual Runtime.check_file including byte hashes, sky, host, sector and clock; no exclusion')
    U.save('sky-check.json', result)
    U.save('sky-progress.json', dict(status=result['status'], checked=len(visits), counts=dict(counts)))
    print(dict(status=result['status'], checked=len(visits), counts=dict(counts)), flush=True)


if __name__ == '__main__':
    main()
