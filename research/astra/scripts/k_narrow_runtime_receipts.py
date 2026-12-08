"""Count required historical dump reads from saved raw-qualification receipts.

No light or event files, pipeline imports, seeds, or runtime experiments.
The result is a code-path reconstruction, not a successful-open audit log.
"""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT/'data/astra/048i'


def read(p):
    return json.loads(p.read_text(encoding='utf-8'))


def main():
    refs = {}
    for campaign in ('g2', 'g3'):
        with (ROOT/f'data/{campaign}/manifest.csv').open(encoding='utf-8-sig') as f:
            for row in csv.DictReader(f):
                if row['author'] == 'SPOC':
                    sector = int(row['file'].split('-s')[1][:4])
                    refs.setdefault((campaign,sector),f"data/{campaign}/{row['tic']}/{row['file']}")
    removed = {r['path'] for r in read(OUT/'removed-private.json')}
    prior = ROOT/'data/astra/048g'
    runtime = read(prior/'qualification-runtime.json')
    assert runtime['status']=='complete' and runtime['exit_codes']==[0]*7
    schedule = read(prior/'qualification-schedule.json')
    required = set()
    calls = 0
    visits = 0
    for slot, tasks in enumerate(schedule):
        result = read(prior/'qualification'/runtime['build']/f'worker{slot}.json')
        assert result['status']=='complete'
        assert result['counts'].get('resumed_visits',0)==0
        assert result['counts']['new_visits']==len(tasks)
        visits += len(tasks)
        # dumps_for is unconditional in do_group and caches only per worker/sector.
        for campaign,sector in {(c,s) for c,_,s in tasks}:
            p = refs.get((campaign,sector))
            if p in removed:
                required.add(p)
                calls += 1
    evidence = dict(status='reconstructed', prior_raw_visits=visits,
        raw_stage_required_distinct_removed_files=len(required),
        raw_stage_required_first_reads_across_workers=calls,
        paths=sorted(required), light_files_opened_by_this_script=0,
        direct_successful_open_log=False,
        assumptions=['Saved completed new-visit receipts describe the pinned code execution',
            'Reference rows and pipeline code retain their pinned identity'],
        scope='Lower bound from raw stage only; not exact counts across all qualification stages')
    (OUT/'historical-runtime-reconstruction-private.json').write_text(
        json.dumps(evidence,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in evidence.items() if k!='paths'}))


if __name__=='__main__':
    main()
