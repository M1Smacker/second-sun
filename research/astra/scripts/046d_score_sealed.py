"""Later scoring entry point. Never run on real answers before the merge seal.

Requires committed answer bytes and their SHA256. Writes private result once.
"""
import argparse
import importlib
import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
C = importlib.import_module('046d_public_check')
S = importlib.import_module('046d_scoring')

def run(ref, path, digest):
    if not C.check(ref, path, digest):
        raise RuntimeError('Not ready: merge seal and committed answers required')
    destination = C.OUT/'score.json'
    if destination.exists():
        raise RuntimeError('Already scored; no second attempt')
    read = lambda p: json.loads(p.read_text(encoding='utf-8'))
    draw = read(C.ROOT/C.DRAW)
    key = read(C.OUT/'key.json')
    kept = read(C.OUT/'petrova-kept.json')
    answers = json.loads(C.git('show', ref+':'+path))['scores']
    if key['bootstrap_seed'] != draw['bootstrap_seed']:
        raise RuntimeError('Bootstrap seed mismatch')
    rows = [dict(id=r['id'], star=r['star'], truth=r['truth'],
                 kept=kept[r['id']], score=answers[r['id']],
                 **{k:r[k] for k in S.STRATA}) for r in key['scored']]
    if len(rows) != 600 or set(answers) != {r['id'] for r in rows}:
        raise RuntimeError('Key linkage mismatch')
    result = S.score(rows, bootstrap_seed=draw['bootstrap_seed'],
                     resamples=draw['bootstrap_resamples'])
    result.update(answer_ref=ref, answer_path=path, answer_sha256=digest,
                  draw_sha256=C.sha((C.ROOT/C.DRAW).read_bytes()))
    with destination.open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(result, stream, sort_keys=True, allow_nan=False)
        stream.write('\n')
    print('Scored once; private result saved')

def selftest():
    from unittest.mock import patch
    fixture=C.OUT/'scoring-fixture'
    fixture.mkdir(parents=True, exist_ok=True)
    private=fixture/'private'
    private.mkdir(exist_ok=True)
    rows=[dict(id=f'madeup{i}',star=f'cluster{i//2}',truth='A' if i%2==0 else 'B',
               **{k:'synthetic' for k in S.STRATA}) for i in range(600)]
    def save(path,obj): path.write_text(json.dumps(obj),encoding='utf-8')
    save(fixture/'draw.json',dict(bootstrap_seed=194,bootstrap_resamples=10000))
    save(private/'key.json',dict(bootstrap_seed=194,scored=rows))
    save(private/'petrova-kept.json',{r['id']:False for r in rows})
    answer=json.dumps(dict(scores={r['id']:100 if r['truth']=='A' else 0 for r in rows})).encode()
    dest=private/'score.json'
    if dest.exists(): dest.unlink()  # Synthetic outputs only, under 046d.
    with patch.object(C,'ROOT',fixture), patch.object(C,'OUT',private), patch.object(C,'DRAW','draw.json'), patch.object(C,'git',return_value=answer):
        with patch.object(C,'check',return_value=False):
            try: run('synthetic','answers.json',C.sha(answer))
            except RuntimeError: pass
            else: raise AssertionError('Unsealed input accepted')
        with patch.object(C,'check',return_value=True):
            run('synthetic','answers.json',C.sha(answer))
            result=json.loads(dest.read_text(encoding='utf-8'))
            assert result['verdict']=='PASS' and result['margin']==300
            try: run('synthetic','answers.json',C.sha(answer))
            except RuntimeError: pass
            else: raise AssertionError('Repeat scoring accepted')
    print('PASS: synthetic driver, 10000 whole-star resamples; unsealed and repeated scoring refused; readiness mocked')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode',choices=['selftest','score'])
    p.add_argument('--ref'); p.add_argument('--path'); p.add_argument('--sha256')
    a=p.parse_args()
    if a.mode=='selftest': selftest()
    elif a.ref and a.path and a.sha256: run(a.ref,a.path,a.sha256)
    else: p.error('score requires --ref, --path and --sha256')
