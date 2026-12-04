"""Pure final reporting extensions for the locked no-original-radius split."""
import importlib
import math


def report(rows, hosts, weights):
    D=importlib.import_module('045d_inference')
    I=importlib.import_module('045c_inference')
    result=D.report(rows,hosts,weights)
    official=[r for r in rows if r['population']=='possible' and r['observed']]
    for missing in (False,True):
        def absent(r):
            value=r.get('original_radius')
            return value is None or not math.isfinite(value) or value<=0
        selected=[r for r in official if absent(r)==missing]
        label='original_radius:'+('missing' if missing else 'present')
        result['strata'][label]={arm:I.paired(selected,hosts,weights,arm) for arm in ('real','flip')}
        result['strata'][label]['real_minus_flip_gain']=D.contrast(selected,hosts,weights)
    return result
