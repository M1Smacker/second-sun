"""End-to-end synthetic summary checks; no real planet outcomes are read."""
import contextlib
import importlib
import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).parent))
P=importlib.import_module('040c_planet_summary')
R=importlib.import_module('040c_rules')


def main():
    out=P.ROOT/'data/astra/040c/summary-fixture'
    out.mkdir(exist_ok=True)
    P.OUT=out
    names=R.CONFIGS
    draws={}
    rows=[]
    for host in range(3):
        for band in range(5):
            trial=host*5+band
            draws['g2',trial]=dict(campaign='g2',trial=trial,star=host,bin=band)
            values=[host==0 for _ in names]
            full=[host!=1 for _ in names]
            for name in ('C3_header','cap4 +ramp +gap'):
                j=names.index(name)
                values[j]=host<=1
                full[j]=True
            rows.append(dict(campaign='g2',trial=trial,star=host,bin=band,real=values,flip=values,
                             real_full=full,flip_full=full))
    P.load=lambda: (draws,sorted(draws))
    def saved(path):
        name=path.name
        if name=='score-progress.json':
            return dict(status='complete')
        if name.startswith('choosing-'):
            return dict(configs=names,rows=rows if '-g2-' in name else [],identity_mismatches=0)
        if name.startswith('baseline-planets-'):
            col,config=0,'B'
        elif name.startswith('x11-planets-'):
            col,config=2,'B+C96*C3'
        elif name.startswith('x10-planets-'):
            col,config=3,'B+C96*R2'
        else:
            raise AssertionError('Unexpected synthetic source')
        filtered=[]
        if '-g2-' in name:
            for r in rows:
                filtered.append(dict(r,real=[r['real'][col]],flip=[r['flip'][col]]))
        return dict(configs=[config],rows=filtered)
    P.saved=saved
    with (out/'summary.log').open('w',encoding='utf-8') as log,contextlib.redirect_stdout(log):
        P.main()
    result=json.loads((out/'planets-saved.json').read_text(encoding='utf-8'))
    assert result['eligible']==15 and result['n_by_bin']==[3]*5
    base=result['rows']['V0/B']
    stack=result['rows']['V0/cap4 +ramp +gap']
    assert abs(base['P'][0][0]-100/3)<1e-10
    assert abs(stack['gain'][0][0]-100/3)<1e-10
    assert abs(stack['gain'][0][1]-100/3)<1e-10
    assert stack['additional_to_C3']==[[0.,0.],[0.,0.]]
    assert stack['additional95']==[[[0.,0.],[0.,0.]],[[0.,0.],[0.,0.]]]
    assert base['context_changed_by_bin_arm']==[[[1,0],[1,0]]]*5
    assert stack['overlap_with_C3_new_catches_by_bin']==[[[1,1],[1,1]]]*5
    assert stack['fairness_gain_difference_by_bin']==[[0.,0.]]*5
    # A wrong pairing must fail the historical identity gate.
    original=P.saved
    def corrupt(path):
        doc=original(path)
        if path.name=='baseline-planets-g2-V0.json':
            doc['rows'][0]['real']=[False]
        return doc
    P.saved=corrupt
    try:
        with (out/'mutant.log').open('w',encoding='utf-8') as log,contextlib.redirect_stdout(log):
            P.main()
    except AssertionError as e:
        assert 'Historical outcome identity failed' in str(e)
    else:
        raise AssertionError('Corrupted historical baseline was accepted')
    print('PASS: summary weighting, paired contexts, overlap, zero incremental range, arm symmetry, historical identity mutant')


if __name__=='__main__':
    main()
