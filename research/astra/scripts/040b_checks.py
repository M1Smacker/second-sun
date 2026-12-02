"""Synthetic rule checks; separate from background event identity tests."""
import importlib.util
from pathlib import Path

spec=importlib.util.spec_from_file_location('background',Path(__file__).with_name('040b_background.py'))
B=importlib.util.module_from_spec(spec)
spec.loader.exec_module(B)


def main():
    flags=('step','ramp','dominated','ecl_overlap','gap_dump','common','flipmatch','c5','orbit_lock','p1_veto','repeater')
    row=dict.fromkeys(flags,False)
    row.update(center=0.,dur_h=2.,snr=8.,depth_ppm=1.,sector=0,flags='')
    tier=lambda e:'2' if any(e[f] for f in flags) else '1A'
    def run(event,intervals=None,cap=2.):
        return B.decisions(event,0,{0:event},intervals or {},cap,tier)
    assert run(row)==[True]*9
    assert run(dict(row,step=True))==[False]*9
    assert run(dict(row,common=True))==[False]*9
    assert run(dict(row,depth_ppm=3.))==[True]+[False]*8
    for mask in range(8):
        e=dict(row,ramp=bool(mask&1),gap_dump=bool(mask&2),ecl_overlap=bool(mask&4),flags='gap edge' if mask&2 else '')
        got=run(e)
        assert got[1:]==[(release&mask)==mask for release in range(8)]
        # An injected hard hold must defeat every release, for both arms.
        for arm in ('real','flip'):
            assert run(dict(e,kind=arm,step=True))==[False]*9
    assert run(dict(row,gap_dump=True,flags='gap edge'),{0:[(-1.,1.)]})==[False]*9
    assert run(dict(row,gap_dump=True,flags='momentum dump'))==[False]*9
    # Broken known-event protection is rejected by the same assertion.
    protected=run(dict(row,gap_dump=True,flags='gap edge'),{0:[(-1.,1.)]})
    mutant=run(dict(row,gap_dump=True,flags='gap edge'))
    assert protected!=mutant and any(mutant)
    print('PASS: synthetic release subsets, both-arm hard holds, depth cap, known-event and dump protection; broken known-event mutant rejected')


if __name__=='__main__':
    main()
