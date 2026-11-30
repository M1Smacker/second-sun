"""Exercise the actual terminal summary with an excluded synthetic empty draw."""
import importlib
import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).parent))
M = importlib.import_module('033_summary')


def main():
    out = M.OUT/'summary-fixture'
    out.mkdir(exist_ok=True)
    for folder in ('records','scored'):
        (out/folder).mkdir(exist_ok=True)
    def save(path,value):
        (out/path).write_text(json.dumps(value),encoding='utf-8')
    save('identity-checks.json',dict(status='passed'))
    save('chosen.json',dict(threshold=6.5))
    save('known.json',dict(B=dict(total=6),D2=dict(total=6)))
    for phase in M.PHASES:
        for c in ('g2','g3'):
            # Requested six draws; the last selected product has no times.
            requested = [dict(campaign=c,trial=i,star=0,bin=i%5,depth_ppm=4000.,duration_h=6.,
                              sector=1,observed=[[1.,.25]],changed=[1],loaded_times=[] if i==5 else [1.]) for i in range(6)]
            records = [r for r in requested if r['loaded_times']]
            save(f'records/{phase}-{c}.json',records)
            for v in M.VERSIONS:
                rows = [dict(r,real=[True,True],flip=[True,True],real_crossings=[0],flip_crossings=[0],
                             n_crossings=1,real_found=True,flip_found=True,real_holds=[],flip_holds=[],
                             real_cap_removed_matches=0,flip_cap_removed_matches=0) for r in records]
                save(f'scored/{phase}-{c}-{v}.json',dict(rows=rows,candidates=[]))
    for c in ('g2','g3'):
        events = [dict(campaign=c,tic=0,sector=1,kind=arm,product='synthetic',center=float(i),dur_h=6.,bin=i%5,
                       options=[True,True],depth_ppm=4000.) for arm,n in (('real',174),('flip',79)) for i in range(n)] if c=='g2' else []
        for t in ('7','6.5'):
            save(f'scored/choosing-{c}-{t}-background.json',dict(background=events))
    M.OUT = out
    M.main()
    result = json.loads((out/'summary.json').read_text(encoding='utf-8'))
    assert result['populations']['fresh_new_all']['n'] == 10
    assert result['populations']['T156_new_all']['n'] == 10
    assert result['gates']['a'] is False
    assert result['qualifies'] is False
    # Reintroducing a previously excluded row must fail the real summary path.
    path = out/'scored/T156_new-g2-D2.json'
    doc = json.loads(path.read_text(encoding='utf-8'))
    doc['rows'].append(dict(doc['rows'][0],trial=5))
    path.write_text(json.dumps(doc),encoding='utf-8')
    try:
        M.main()
    except AssertionError:
        pass
    else:
        raise AssertionError('Actual summary accepted an excluded draw')
    (out.parent/'summary-check.json').write_text(json.dumps(dict(status='passed',eligible=10,requested=12,
        full_summary_executed=True,excluded_row_mutation_rejected=True)),encoding='utf-8')
    print('Actual terminal summary: two excluded synthetic draws, ten eligible, mutation rejected.')


if __name__ == '__main__':
    main()
