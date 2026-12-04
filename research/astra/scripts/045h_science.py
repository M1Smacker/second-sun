"""Amendment 5: prove whole-set identity after restoring all three counts.

Use the existing common-moment function itself, and a counterfactual ranking
with all three old cross-star counts restored, to prove downstream causation.
Everything except cross-star counts and their actual consequences stays exact.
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
D = importlib.import_module('045h_runtime')
U = D.U

# Reuse reviewed replay/materialization without importing the 045d relocation,
# which would change the output directory back to 045d.
path = U.SCRIPTS/'045d_science.py'
source = path.read_text(encoding='utf-8').replace("'045d_runtime'", "'045h_runtime'")
source = source.replace("        result['journals'][arm] = journal",
    "        result['journals'][arm] = journal\n"
    "        result.setdefault('neighbour_alarms', {})[arm] = neighbour_alarms(scorer, baseline, events, record)\n"
    "        result.setdefault('explained', {})[arm] = [dict(e, context=e['plant_arm'], plant_arm=arm) for e in scorer.explained]\n"
    "        scorer.explained = []")

Base = types.ModuleType('science045h_base')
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
        C, R = self.runtime.C, self.runtime.R
        original = C.common_moment_n
        original_merge = R.merge_sap
        counts = ('common_n', 'sap_burst_n', 'burst_n')
        def common_hosts(state, event):
            return {e['tic'] for e in state if e['primary'] and e['tic'] != event['tic']
                    and int(original(self.pd.DataFrame([event, e]))[0]) == 1}
        def sap_hosts(state, event):
            if event['seen_by'] != 'SAP only':
                return set()
            # Execute the frozen SAP count expression, including its strict
            # window, on one distinct host at a time. No rounded proxy window.
            import ast
            import numpy as np
            tree = ast.parse(textwrap.dedent(inspect.getsource(original_merge)))
            expression = next(n.value for n in ast.walk(tree) if isinstance(n, ast.Assign)
                and any(isinstance(t, ast.Name) and t.id == 'n' for t in n.targets))
            code = compile(ast.Expression(expression), '<frozen SAP count>', 'eval')
            pool = [e for e in state if e['product'].endswith('-SAP') and e['kind'] == 'flip'
                    and e['sector'] == event['sector'] and e['camera'] == event['camera']]
            selected = set()
            for host in {e['tic'] for e in pool} - {event['tic']}:
                entries = [e for e in pool if e['tic'] == host]
                frame = self.pd.DataFrame([event])
                n = eval(code, dict(np=np, c=np.array([e['center'] for e in entries]),
                    tics=np.array([e['tic'] for e in entries]), ev=frame, i=0,
                    SAP_BURST_D=R.SAP_BURST_D))
                if n:
                    selected.add(host)
            return selected
        def burst_hosts(event):
            # Stage 2 uses the pre-existing machine-input pool, not this
            # trial's replacement events. Both states must recount that pool.
            S2 = self.runtime.S2
            import numpy as np
            c, tics = S2.S['burst'].get((event['sector'], event['camera']),
                                       (np.array([]), np.array([])))
            chosen = set()
            saved = S2.S['burst']
            try:
                for host in set(tics) - {event['tic']}:
                    mask = tics == host
                    S2.S['burst'] = {(event['sector'], event['camera']):(c[mask], tics[mask])}
                    if S2.burst_n(event['sector'], event['camera'], event['center'], event['tic']):
                        chosen.add(int(host))
            finally:
                S2.S['burst'] = saved
            return chosen
        def contributors(field, state, event):
            if field == 'common_n':
                return common_hosts(state, event) if event['primary'] else set()
            if field == 'sap_burst_n':
                return sap_hosts(state, event)
            return burst_hosts(event)
        old_counts = {key:{f:e.get(f, 0) for f in counts} for key,e in old.items()}
        def restored(frame):
            values = original(frame)
            for j, (_, row) in enumerate(frame.iterrows()):
                if row['raw_id'] in old_counts:
                    values[j] = old_counts[row['raw_id']]['common_n']
            return values
        # Counterfactual executes the existing merge function with only its
        # calculated count replaced before its existing flag/tier branch.
        merge_source = textwrap.dedent(inspect.getsource(original_merge))
        anchor = '        ev.at[i, "sap_burst_n"] = n'
        if merge_source.count(anchor) != 1:
            raise RuntimeError('Frozen SAP restoration anchor changed')
        merge_source = merge_source.replace(anchor,
            '        n = old_counts.get(ev.at[i, "raw_id"], {}).get("sap_burst_n", n)\n'+anchor)
        namespace = dict(original_merge.__globals__, old_counts=old_counts)
        exec(compile(merge_source, '<count-only SAP counterfactual>', 'exec'), namespace)
        restored_frame = after_frame.copy(deep=True)
        for i, row in restored_frame.iterrows():
            if row['raw_id'] in old_counts:
                restored_frame.at[i, 'burst_n'] = old_counts[row['raw_id']]['burst_n']
                restored_frame.at[i, 'burst'] = old_counts[row['raw_id']]['burst_n'] >= C.BURST_MIN
        C.common_moment_n = restored
        R.merge_sap = namespace['merge_sap']
        try:
            counterfactual = indexed(self.rank(restored_frame))
        finally:
            C.common_moment_n, R.merge_sap = original, original_merge
        # Restore the whole untouched population in one rerun, including
        # events whose own counts did not move but whose partner's tier did.
        if not equal(counterfactual, old):
            U.save(f'unexplained-identity-{self.runtime.campaign}.json',
                dict(trial=record['trial'], arm=arm,
                     reason='Whole untouched set differs after count restoration',
                     differences=[dict(raw_id=key, before=old[key],
                                       counterfactual=counterfactual.get(key))
                                  for key in old if not equal(old[key], counterfactual.get(key))]))
            raise RuntimeError('Whole untouched set differs after count restoration')
        for key in changed:
            before, event = old[key], new[key]
            fields = [k for k in before.keys() | event.keys()
                      if not equal(before.get(k), event.get(k))]
            changed_counts = [f for f in counts if not equal(before.get(f, 0), event.get(f, 0))]
            def refuse(reason, **evidence):
                U.save(f'unexplained-identity-{self.runtime.campaign}.json',
                    dict(trial=record['trial'], arm=arm, before=before, after=event,
                         counterfactual=counterfactual.get(key), fields=fields, reason=reason, **evidence))
                raise RuntimeError(reason)
            witnesses = {}
            for field in changed_counts:
                old_hosts = contributors(field, full, before)
                new_hosts = contributors(field, after, event)
                changed_hosts = old_hosts ^ new_hosts
                if (changed_hosts != {star} or len(old_hosts) != before.get(field, 0)
                        or len(new_hosts) != event.get(field, 0)):
                    refuse('Unexplained cross-star count or foreign-host change',
                           field=field, changed_hosts=sorted(changed_hosts),
                           recounted_before=len(old_hosts), recounted_after=len(new_hosts))
                witnesses[field] = dict(before_hosts=sorted(old_hosts), after_hosts=sorted(new_hosts))
            self.explained.append(dict(trial=record['trial'], campaign=self.runtime.campaign,
                plant_arm=arm, raw_id=key, event_arm=event['kind'], fields=fields,
                changed_counts=changed_counts, witnesses=witnesses, before=before, after=event,
                acceptance={r:dict(before=before['accepted'][r], after=event['accepted'][r])
                            for r in ('B', 'K')}))



# Keep the complete inherited scoring path. Replace only its obsolete exact
# untouched-star gate with the amendment-2 proof above, with a unique anchor.
text = textwrap.dedent(inspect.getsource(S.EventScorer.trial))
begin = text.index('    # Common-moment flags can change')
end = text.index('    journal = {}', begin)
text = text[:begin]+'    self.identity_check(full, after, after_frame, record, arm)\n'+text[end:]
namespace = dict(S.__dict__)
exec(compile(text, '<045h amended untouched identity>', 'exec'), namespace)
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


def neighbour_alarms(scorer, baseline, injected, record):
    """Full-campaign untouched counts for each trial, including changed neighbours.

    The planted host is excluded. Other hosts keep all their sectors. This
    ledger must be added to the other campaign's background at aggregation.
    """
    sectors, star = set(record['changed']), record['star']
    before_frame = scorer.frame(baseline)
    after_raw = [e for e in baseline if not (e['tic'] == star and e['sector'] in sectors)]
    after_frame = scorer.frame(after_raw+injected)
    before, after = scorer.rank(before_frame), scorer.rank(after_frame)
    scorer.identity_check(before, after, after_frame, record, 'global_alarm')
    excluded_host_before = [e for e in before if e['tic'] == star]
    before = [e for e in before if e['tic'] != star]
    after = [e for e in after if e['tic'] != star]
    def totals(rows):
        counts = {r:{a:0 for a in ('real','flip')} for r in ('B','K')}
        for e in rows:
            for r in counts:
                counts[r][e['kind']] += int(e['accepted'][r])
        return counts
    def newly(rows):
        result = {}
        for arm in ('real','flip'):
            b = [e for e in rows if e['kind'] == arm and e['accepted']['B']]
            k = [e for e in rows if e['kind'] == arm and e['accepted']['K']]
            result[arm] = [k[i] for i in sorted(S.new_indices(k,b))]
        return result
    old = {e['raw_id']:e for e in before}
    changes = [dict(before=old[e['raw_id']], after=e) for e in after
               if not equal(old[e['raw_id']],e)]
    return dict(before=totals(before), after=totals(after), changes=changes,
                excluded_host_before=excluded_host_before,
                new_events=newly(after), scope='Full campaign, untouched hosts only')


Base.neighbour_alarms = neighbour_alarms
