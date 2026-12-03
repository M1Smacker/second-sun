"""Fixed choosing-only proposals, written before their prices were read.

All rules use identical logic for both arms. Alternate-product and step release
are ceilings, not production candidates. No settings are chosen on fresh data.
"""
import math

CONFIGS = ['B', 'DS', 'C3_header', 'R2_header', 'F1_header'] + [
    'cap4'+(' +ramp' if m&1 else '')+(' +gap' if m&2 else '')+(' +eclipse' if m&4 else '')
    for m in range(8)] + ['R2_header_local', 'F1_header_local', 'C3_secondary',
                          'C3_step_ceiling', 'C3_any_short', 'C3_any_medium', 'C3_any_long']
CAT = {}
EPHEM = None
CAP4 = {}


def finite(v):
    return isinstance(v,(int,float)) and math.isfinite(v)


def truth(v):
    return bool(v) and v == v


def local_hold(e, catalogue=None):
    """Only event-local measured windows on timing-uncertain stars.

    Uncertain means the existing three-sigma timing padding exceeds the primary
    full width. Hold if the event interval reaches within one full measured
    width of a primary or measured secondary, at the saved sector offset.
    Missing errors/offset/widths never invent timing evidence.
    """
    c = (CAT if catalogue is None else catalogue).get(e['tic'])
    if c is None or not all(finite(c.get(k)) for k in ('P','T0','wp','eT0','eP')) or c['P']<=0 or c['wp']<=0:
        return False
    if not finite(e.get('p1_off')):
        return False
    n = (e['center']-c['T0'])/c['P']
    if 3*math.hypot(c['eT0'],n*c['eP']) <= c['wp']:
        return False
    phase = ((e['center']-c['T0']-e['p1_off'])/c['P'])%1
    windows = [(0.,c['wp'])]
    if finite(c.get('phs')) and finite(c.get('ws')) and c['ws']>0:
        windows.append((c['phs']%1,c['ws']))
    return any(min(abs(phase-p),1-abs(phase-p))*c['P'] <= width+e['dur_h']/48 for p,width in windows)


def secondary(e):
    c = CAT.get(e['tic'])
    if c is None or not all(finite(c.get(k)) for k in ('P','phs','wp','ws')) or min(c['P'],c['wp'],c['ws'])<=0:
        return dict(e)
    # Keep Stage 3's original primary epoch and period; change only the secondary
    # phase/width, on the catalogue-matched systems eligible in the mask.
    dists,overlap = [],False
    for t0,p,_ in EPHEM.by.get(int(e['tic']),[]):
        phase = ((e['center']-t0)/p)%1
        pri = min(phase,1-phase)*p
        sec = abs(phase-c['phs']%1)
        sec = min(sec,1-sec)*p
        dists.extend([pri,sec])
        overlap |= pri<=c['wp']/2+e['dur_h']/48 or sec<=c['ws']/2+e['dur_h']/48
    return dict(e,c5=min(dists,default=math.inf)<.35,ecl_overlap=overlap)


def decision(row,index,rivals,intervals,cap,tier_of):
    e = dict(row)
    labels = ('c5','ecl_overlap','orbit_lock','p1_veto','repeater')
    def dominated(event,pool):
        return any(i!=index and r['snr']>=event['snr']
            and 1.5*event['dur_h']/24<=abs(event['center']-r['center'])<=6.85
            and not any(truth(r.get(f)) for f in labels) for i,r in pool.items())
    e['dominated'] = dominated(e,rivals)
    known = any(e['center']+e['dur_h']/48>=a and e['center']-e['dur_h']/48<=b
                for a,b in intervals.get(e['sector'],()))
    e['gap_dump'] = e['gap_dump'] or known
    flags = str(e.get('flags') or '')
    uneven = any(not finite(e.get(k)) or abs(e[k])>.25 for k in ('lift_pre','lift_post'))
    accept = lambda ev: tier_of(ev) in {'1A','1B','1L'}
    capok = cap is None or e['depth_ppm']<=cap
    fourcap = CAP4.get(e['tic'])
    four_ok = fourcap is None or e['depth_ppm']<=fourcap
    ds = dict(e,gap_dump=known or 'gap edge' in flags or ('momentum dump' in flags and uneven))
    r2 = dict(e,gap_dump=known or ('momentum dump' in flags and uneven))
    c3 = dict(e,ramp=False,gap_dump=known or 'momentum dump' in flags)
    results = [accept(e),accept(ds),accept(c3) and capok,accept(r2) and capok,accept(ds) and capok]
    for m in range(8):
        v = dict(e)
        if m&1: v['ramp'] = False
        if m&2: v['gap_dump'] = known or 'momentum dump' in flags
        if m&4: v['ecl_overlap'] = False
        results.append(accept(v) and four_ok)
    hold = local_hold(e)
    s = secondary(e)
    s['dominated'] = dominated(s,{i:secondary(r) for i,r in rivals.items()})
    s.update(ramp=False,gap_dump=known or 'momentum dump' in flags)
    results += [accept(r2) and capok and not hold, accept(ds) and capok and not hold,
                accept(s) and four_ok, accept(dict(c3,step=False)) and four_ok]
    main = truth(e.get('primary'))
    c3_ok = accept(c3) and four_ok
    results = [bool(ok and main) for ok in results]
    band = 0 if e['dur_h']<6 else 1 if e['dur_h']<9 else 2
    results += [bool(c3_ok and (main or band==b)) for b in range(3)]
    assert len(results)==len(CONFIGS)
    return results


def checks():
    c = {0:dict(P=20.,T0=0.,wp=.2,ws=.1,phs=.3,eT0=.2,eP=0.)}
    e = dict(tic=0,center=6.,dur_h=2.,p1_off=0.,kind='real')
    assert local_hold(e,c) and local_hold(dict(e,kind='flip'),c)
    assert not local_hold(dict(e,center=10.),c)
    assert not local_hold(dict(e,p1_off=None),c)
    assert not local_hold(e,{0:dict(c[0],eT0=0.)})
    assert local_hold(dict(e,center=26.),c)
    return ['local phase uses measured secondary', 'both arms identical', 'off-phase planet protected',
            'missing timing abstains', 'well-placed catalogue unchanged', 'phase wrapping']
