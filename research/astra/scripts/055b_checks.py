"""Small runtime checks for independent recount boundary rules; synthetic only."""
import copy
import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location('counter055b', Path(__file__).with_name('055b_recount.py'))
C = importlib.util.module_from_spec(spec); spec.loader.exec_module(C)


def event(**changes):
    e = dict(tic=1, sector=1, camera=1, kind='real', center=3., dur_h=4., depth_ppm=1000.,
             product='P', c8_n=0, c8_best=None, burst=True, gap_dump=False, flipmatch=False,
             c5=False, tier='2', p1_P=20., p1_T0=0., p1_off=0.)
    e.update(changes); return e


def view(E):
    return C.final_view(copy.deepcopy(E), {(e['tic'],e['sector']):'P' for e in E}, {1:[20.]})


assert view([event()])[0]['tier']=='1B', 'common must replace old burst'
assert C.tier(dict(common=False,c8_n=1,c8_best=None))=='3', 'numeric missing second score'
assert len(view([event(),event(product='P-SAP',center=3.05)]))==1
sap = view([event(product='P-SAP',pdc_snr=2.)])[0]
assert sap['seen_by']=='SAP only' and sap['tier']=='3'
E = view([event(tic=i) for i in range(1,5)])
assert all(e['tier']=='2' and e['common'] for e in E)
E = view([event(sector=1),event(sector=2,center=23.)])
assert all(e['orbit_lock'] and e['p1_veto'] and e['tier']=='2' for e in E)
E = view([event(sector=1,p1_P=10.),event(sector=2,center=13.,p1_P=10.)])
assert all(not e['p1_veto'] for e in E)
# A deliberately wrong threshold changes this accepted tier; mutation is observable.
e = dict(common=False,c8_n=1,c8_best=3.5)
assert C.tier(e)=='1L'
e['c8_best']=4.
assert C.tier(e)=='1A'
fixture = C.OUT / 'signal-fixture'
log = fixture / 'data/stage3/g1_run_log.txt'
log.parent.mkdir(parents=True, exist_ok=True)
original_root = C.ROOT
C.ROOT = fixture
try:
    log.write_text('STAGE3 SEARCH DONE\n', encoding='utf-8')
    assert not C.completed(), 'intermediate search line must refuse'
    log.write_text('STAGE3 SEARCH DONE\nSEARCH DONE\n', encoding='utf-8')
    assert C.completed(), 'exact final line must allow'
finally:
    C.ROOT = original_root
print('10 synthetic boundary checks passed; no pipeline imports')
