"""Amendment 2: prove the cause of every untouched-event difference.

Use the existing common-moment function itself, and a counterfactual ranking
with only untouched common counts restored, to prove downstream causation.
Everything except common counts and their actual consequences stays exact.
"""
from collections import Counter
import importlib
import inspect
import json
import math
from pathlib import Path
import sys
import textwrap
import types

sys.path.insert(0, str(Path(__file__).resolve().parent))
D = importlib.import_module('045e_runtime')
U = D.U

# Reuse reviewed replay/materialization without importing the 045d relocation,
# which would change the output directory back to 045d.
path = U.SCRIPTS/'045d_science.py'
source = path.read_text(encoding='utf-8').replace("'045d_runtime'", "'045e_runtime'")
Base = types.ModuleType('science045e_base')
Base.__file__ = str(path)
sys.modules[Base.__name__] = Base
exec(compile(source, str(path), 'exec'), Base.__dict__)
S = Base.S
tag, saved_background, generated = Base.tag, Base.saved_background, Base.generated
canonical, materialize, alarms = Base.canonical, Base.materialize, Base.alarms


def equal(a, b):
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(equal(a[k], b[k]) for k in a)
    if isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)):
        return len(a) == len(b) and all(equal(x, y) for x, y in zip(a, b))
    if a is None or b is None:
        return a is b
    try:
        if math.isnan(a) and math.isnan(b):
            return True
    except (TypeError, ValueError):
        pass
    return bool(a == b)


class Scorer(Base.Scorer):
    def __init__(self, runtime, strict=False):
        super().__init__(runtime, strict)
        self.explained = []

    def identity_check(self, full, after, after_frame, record, arm):
        star = record['star']
        def indexed(rows):
            result = {e['raw_id']:e for e in rows if e['tic'] != star}
            if len(result) != sum(e['tic'] != star for e in rows):
                raise RuntimeError('Duplicate untouched raw identity')
            return result
        old, new = indexed(full), indexed(after)
        if old.keys() != new.keys():
            raise RuntimeError('Unexplained untouched event membership difference')
        changed = [key for key in old if not equal(old[key], new[key])]
        if not changed:
            return
        C = self.runtime.C
        # Use exactly the frozen function, including strict < COMMON_D,
        # same sector/camera, primary selection and distinct other hosts.
        primary = self.pd.DataFrame([e for e in after if e['primary']])
        original = C.common_moment_n
        counts = original(primary)
        for i, (_, row) in enumerate(primary.iterrows()):
            if int(counts[i]) != row['common_n']:
                raise RuntimeError('Common count does not reproduce existing flag code')
        old_common = {key:e['common_n'] for key, e in old.items()}
        def restored(frame):
            values = original(frame)
            for j, (_, row) in enumerate(frame.iterrows()):
                if row['raw_id'] in old_common:
                    values[j] = old_common[row['raw_id']]
            return values
        C.common_moment_n = restored
        try:
            counterfactual = indexed(self.rank(after_frame))
        finally:
            C.common_moment_n = original
        for key in changed:
            before, event = old[key], new[key]
            fields = [k for k in before.keys() | event.keys()
                      if not equal(before.get(k), event.get(k))]
            if (not {'common', 'common_n'} & set(fields)
                    or not equal(counterfactual.get(key), before)):
                U.save(f'unexplained-identity-{self.runtime.campaign}.json', dict(trial=record['trial'], arm=arm,
                       before=before, after=event, counterfactual=counterfactual.get(key), fields=fields))
                raise RuntimeError('Unexplained untouched difference: not solely common and consequences')
            # The flag pool uses BOTH signs without an SNR selection. The
            # amendment's common-window check must use that same pool, not
            # the different recovery comparator or only the planted sign.
            # Require an injected-host primary event from a changed visit.
            # A removed baseline event without an after witness is insufficient.
            witnesses = [e for e in after if e['tic'] == star and e['primary']
                and e['sector'] in record['changed']
                and e['sector'] == event['sector'] and e['camera'] == event['camera']]
            in_window = []
            for witness in witnesses:
                pair = self.pd.DataFrame([event, witness])
                if int(original(pair)[0]) == 1:
                    in_window.append(witness['raw_id'])
            if not in_window:
                U.save(f'unexplained-identity-{self.runtime.campaign}.json', dict(trial=record['trial'], arm=arm,
                       before=before, after=event, fields=fields, record=record,
                       full_before=full, full_after=after, reason='No planted-host event in common window'))
                raise RuntimeError('Unexplained untouched difference: no planted-event common-window witness')
            self.explained.append(dict(trial=record['trial'], campaign=self.runtime.campaign,
                plant_arm=arm, raw_id=key, event_arm=event['kind'], fields=fields,
                witnesses=in_window, before=before, after=event,
                acceptance={r:dict(before=before['accepted'][r], after=event['accepted'][r])
                            for r in ('B', 'K')}))


# Keep the complete inherited scoring path. Replace only its obsolete exact
# untouched-star gate with the amendment-2 proof above, with a unique anchor.
text = textwrap.dedent(inspect.getsource(S.EventScorer.trial))
begin = text.index('    # Common-moment flags can change')
end = text.index('    journal = {}', begin)
text = text[:begin]+'    self.identity_check(full, after, after_frame, record, arm)\n'+text[end:]
namespace = dict(S.__dict__)
exec(compile(text, '<045e amended untouched identity>', 'exec'), namespace)
Scorer._amended_trial = namespace['trial']


def trial(self, baseline, injected, record, arm):
    try:
        journal, identities = self._amended_trial(baseline, injected, record, arm)
    except RuntimeError:
        U.save(f'explained-differences-{self.runtime.campaign}.json', self.explained)
        raise
    if self.strict:
        prior = record['dip' if arm == 'real' else 'bump']['preexisting']
        after = [e for e in identities['after'] if e['sector'] == record['sector']]
        for recipe in ('B', 'K'):
            hits = S.crossings(after, record['observed'], record['star'], arm, recipe)
            value = sorted(hits if not prior else set())
            journal[recipe]['historical'] = value
            journal[recipe]['attributed'] = [j for j in journal[recipe]['attributed'] if j in value]
    return journal, identities


Scorer.trial = trial
Base.Scorer = Scorer
replay = Base.replay


def known_windows(runtime, baseline):
    result = Base.known_windows(runtime, baseline)
    result['placebo'] = 'NOT AVAILABLE, amendment 2: sealed source has no definition'
    return result
