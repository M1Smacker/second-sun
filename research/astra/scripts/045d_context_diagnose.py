"""Reproduce the stopped G3 choosing identity check and report changed fields.

Same saved trial and same scoring path. Capture before raising, never waive
the identity gate and never turn a stopped choosing replay into a pass.
"""
from collections import Counter
import importlib
import inspect
from pathlib import Path
import sys
import textwrap

sys.path.insert(0, str(Path(__file__).resolve().parent))
D = importlib.import_module('045d_runtime')
U = D.U


def main():
    Science = importlib.import_module('045d_science')
    Repro = importlib.import_module('045d_reproduce')
    clean, _, _, _ = D.adapter().physical_guard()
    records_path = U.ROOT/'data/astra/033/records/choosing-g3.json'
    records = sorted((r for r in U.read(records_path) if int(r['star']) in clean and r['observed']),
                     key=lambda r:r['trial'])
    progress = U.OUT/'choosing-reproduction-g3.json'
    completed = len(U.read(progress)['rows']) if progress.exists() else 0
    stopped = records[completed]
    original_read = U.read
    U.read = lambda path:[stopped] if path == records_path else original_read(path)
    source = textwrap.dedent(inspect.getsource(Science.S.EventScorer.trial))
    before = "        raise RuntimeError('Untouched-star tier/identity changed')"
    after = "        captured.append((full, after, star))\n"+before
    if source.count(before) != 1:
        raise RuntimeError('Diagnostic source anchor changed')
    captured = []
    namespace = dict(Science.S.__dict__, captured=captured)
    exec(compile(source.replace(before, after), '<capture unchanged identity refusal>', 'exec'), namespace)
    Science.S.EventScorer.trial = namespace['trial']
    try:
        Repro.main('g3')
    except RuntimeError as error:
        if str(error) != 'Untouched-star tier/identity changed' or not captured:
            raise
    else:
        raise RuntimeError('Stopped trial did not reproduce identity refusal')
    old, new, star = captured[0]
    own = lambda rows:{e['raw_id']:e for e in rows if e['tic'] != star}
    a, b = own(old), own(new)
    changed = Counter()
    differences = []
    for key in sorted(a.keys() | b.keys()):
        if key not in a or key not in b:
            changed['event_membership'] += 1
            continue
        fields = [k for k in ('primary', 'tier', 'accepted', 'common', 'common_n', 'burst',
                              'orbit_lock', 'p1_veto', 'repeater', 'flipmatch', 'pdc_snr', 'seen_by')
                  if repr(a[key].get(k)) != repr(b[key].get(k))]
        if fields:
            changed.update(fields)
            differences.append(dict(raw_id=key, fields=fields, before=a[key], after=b[key]))
    result = dict(status='IDENTITY_REFUSAL_REPRODUCED', completed_trials_before_refusal=completed,
                  changed_fields=dict(changed), changed_untouched_events=len(differences),
                  private_differences=differences, seed_accessed=False,
                  adoption='NOT ESTABLISHED', gate_relaxed=False)
    U.save('context-identity-diagnosis.json', result)
    print({k:v for k, v in result.items() if k != 'private_differences'})


if __name__ == '__main__':
    main()
