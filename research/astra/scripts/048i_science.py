"""FIX 116: preserve choosing's pooled changed-sector replacement retiering.

Background retiering remains per visit. Injected replacement retiering uses
all changed sectors together, exactly as 040c, before unchanged downstream
flags, tiering, orbit lock and acceptance. No recipe or filter is modified.
"""
import importlib
import inspect
from pathlib import Path
import sys
import textwrap
import types

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
D = importlib.import_module('048i_runtime')
U = D.U
text = (HERE/'045h_science.py').read_text(encoding='utf-8')
text = text.replace("'045h_runtime'", "'048i_runtime'")
Old = types.ModuleType('science048i_inherited')
Old.__file__ = str(HERE/'045h_science.py')
sys.modules[Old.__name__] = Old
exec(compile(text, Old.__file__, 'exec'), Old.__dict__)
S = Old.S
tag, saved_background, generated = Old.tag, Old.saved_background, Old.generated
canonical, materialize, alarms, equal = Old.canonical, Old.materialize, Old.alarms, Old.equal


class Scorer(Old.Scorer):
    def replacement_frame(self, injected):
        if not injected:
            return self.frame(injected)
        return self.ns['frame'](self.ns['retier'](injected))


# Preserve amendment 5's whole-set check and every original scoring operation.
source = textwrap.dedent(inspect.getsource(S.EventScorer.trial))
begin = source.index('    # Common-moment flags can change')
end = source.index('    journal = {}', begin)
source = source[:begin]+'    self.identity_check(full, after, after_frame, record, arm)\n'+source[end:]
anchor = '    replacement = self.frame(injected)'
assert source.count(anchor) == 1
source = source.replace(anchor, '    replacement = self.replacement_frame(injected)')
namespace = dict(S.__dict__)
exec(compile(source, '<048i preserved choosing replacement>', 'exec'), namespace)
Scorer._amended_trial = namespace['trial']
Old.Base.Scorer = Scorer
replay = Old.Base.replay


def neighbour_alarms(scorer, baseline, injected, record):
    # The alarm ledger must consume the same post-plant replacement frame as
    # the trial, rather than silently regrouping it into single visits.
    return _neighbour_alarms(scorer, baseline, injected, record)


source = textwrap.dedent(inspect.getsource(Old.neighbour_alarms))
anchor = '    after_frame = scorer.frame(after_raw+injected)'
assert source.count(anchor) == 1
source = source.replace(anchor,
    "    after_frame = scorer.pd.concat([scorer.frame(after_raw),\n"
    "        scorer.replacement_frame(injected)], ignore_index=True)")
namespace = dict(Old.__dict__)
exec(compile(source, '<048i consistent alarm replacement>', 'exec'), namespace)
_neighbour_alarms = namespace['neighbour_alarms']
Old.Base.neighbour_alarms = neighbour_alarms
