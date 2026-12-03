"""Red on current reference clock, green on optional patch using exact pipeline veto."""
import ast,sys
import numpy as np
from intake import H,R
origin=(R/'pipeline'/'stage2_search.py').read_text()
s=(H/'DUMP-FRAME-V2-PROPOSED.patch').read_text()
# The conversion helper was added as one contiguous patch hunk body.
b=s.index('+def translate_dump_times(');e=s.index('+def read_clock_columns(',b)
z='\n'.join(x[1:] for x in s[b:e].splitlines() if x.startswith('+'))
assert 'def translate_dump_times' not in origin
g={'np':np,'DUMP_D':.25,'PRE_DUMP_D':.5,'GAP_D':.5,'FLIP_D':.3}
r=ast.parse((R/'pipeline'/'detect_v2.py').read_text())
f=next(x for x in r.body if isinstance(x,ast.FunctionDef) and x.name=='veto')
exec(compile(ast.Module(body=[f],type_ignores=[]),'same veto','exec'),g)
rb=np.array([4200.]);c=np.array([0.]);dt=599.2/86400.; TB=np.array([4199.5+dt,4200.5+dt]); TC=np.full(2,dt)
d=rb
if sys.argv[-1]=='green':
 exec(compile(z,'patch helper','exec'),g)
 d,n=g['translate_dump_times'](rb,c,TB,TC)
 assert n==0
vals=[4199.5+150/86400,4200.25+150/86400]
s=[bool(g['veto']([dict(center=v)],np.array([]),d,[],flip_action='flag')[0][0]['flags']) for v in vals]
assert s==[False,True],f'Production coordinate boundary regression: got {s}, expected [False, True]'
print('Green: both C7 reference-frame boundaries match target frame')