"""Read-only T194 seal and committed-answer readiness check. Never scores.

Prints only yes/no. Answer JSON schema: {deck: 't194-scored-1',
scores: {item_code: number_0_to_100}}. No key or answer is printed.
"""
import argparse,hashlib,json,math,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
DRAW='research/astra/t194/DRAW-046c.json'
OUT=ROOT/'data/astra/046c'
def sha(b): return hashlib.sha256(b).hexdigest()
def git(*args):
    return subprocess.run(['git',*args],cwd=ROOT,check=True,stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE).stdout
def answers_ok(raw,ids):
    try:
        def pairs(items):
            d={}
            for k,v in items:
                if k in d: raise ValueError('Duplicate JSON key')
                d[k]=v
            return d
        obj=json.loads(raw,object_pairs_hook=pairs)
        return (type(obj) is dict and type(obj.get('scores')) is dict
            and set(obj)=={'deck','scores'} and obj['deck']=='t194-scored-1'
            and set(obj['scores'])==set(ids) and len(ids)==600
            and all(type(v) in (int,float) and math.isfinite(v) and 0<=v<=100
                    for v in obj['scores'].values()))
    except (ValueError,TypeError,KeyError): return False
def check(ref,path,expected):
    try:
        if not path or path.startswith('-') or '\\' in path or ':' in path:
            return False
        if Path(path).is_absolute() or any(p in ('..','.') for p in path.split('/')): return False
        if not ref or ref.startswith('-'): return False
        draw_bytes=(ROOT/DRAW).read_bytes()
        # main must contain the precise draw and a merge introducing those bytes.
        if git('show','main:'+DRAW)!=draw_bytes: return False
        merge=False; seal_ref=None
        for rev in git('rev-list','--first-parent','--merges','main').decode().splitlines():
            try:
                if git('show',rev+':'+DRAW)==draw_bytes and git('show',rev+'^1:'+DRAW)!=draw_bytes:
                    merge=True; seal_ref=rev; break
            except subprocess.CalledProcessError:
                if git('show',rev+':'+DRAW)==draw_bytes: merge=True; seal_ref=rev; break
        if not merge: return False
        git('merge-base','--is-ancestor',seal_ref,ref)
        draw=json.loads(draw_bytes)
        if draw['status']!='READY FOR MERGE SEAL': return False
        expected_files={'deck-practice.json','deck-scored.json','practice-answers.json','key.json','petrova-kept.json'}
        if set(draw['private_sha256'])!=expected_files: return False
        for name,h in draw['source_sha256'].items():
            if Path(name).name!=name or sha((ROOT/'research/astra/scripts'/name).read_bytes())!=h: return False
        for rel,h in draw['private_sha256'].items():
            p=OUT/rel
            if not p.resolve().is_relative_to(OUT.resolve()) or sha(p.read_bytes())!=h: return False
        raw=git('show',ref+':'+path)
        if sha(raw)!=expected: return False
        deck=json.loads((OUT/'deck-scored.json').read_text(encoding='utf-8'))
        fields={'id','p1','p2','ecl','tc','box_h','t_lo','t_hi','sigma','phase','wp','ws','binary_period'}
        if set(deck)!={'v','id','kind','size','items'}: return False
        if (deck['v'],deck['id'],deck['kind'],deck['size'])!=(1,'t194-scored-1','scored',20): return False
        if any(set(x)!=fields for x in deck['items']): return False
        ids=[x['id'] for x in deck['items']]
        if len(ids)!=600 or len(set(ids))!=600: return False
        encoded=lambda x:(json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
        if any(sha(encoded(x))!=draw['item_sha256'][x['id']] for x in deck['items']): return False
        return answers_ok(raw,ids)
    except (OSError,ValueError,KeyError,subprocess.CalledProcessError): return False
def selftest():
    ids=[format(i,'016x') for i in range(600)]
    good=dict(deck='t194-scored-1',scores={i:50 for i in ids})
    assert answers_ok(json.dumps(good),ids)
    import copy
    for mutate in (lambda x:x['scores'].pop(ids[0]),
                   lambda x:x['scores'].update(extra=2),
                   lambda x:x['scores'].update({ids[0]:True}),
                   lambda x:x['scores'].update({ids[0]:float('nan')}),
                   lambda x:x.update(deck='practice')):
        bad=copy.deepcopy(good); mutate(bad); assert not answers_ok(json.dumps(bad),ids)
    for bad in ([],None,dict(deck='t194-scored-1',scores=[]),dict(deck='t194-scored-1',scores=None)):
        assert not answers_ok(json.dumps(bad),ids)
    duplicate=json.dumps(good).replace('"scores": {','"scores": {"'+ids[0]+'": 1,',1)
    assert not answers_ok(duplicate,ids)
    print('PASS: complete made-up answers; ten malformed answer files refused')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode',choices=['selftest','check']); p.add_argument('--ref')
    p.add_argument('--path'); p.add_argument('--sha256'); a=p.parse_args()
    if a.mode=='selftest': selftest()
    else:
        ok=bool(a.ref and a.path and a.sha256 and check(a.ref,a.path,a.sha256))
        print('READY: '+('yes' if ok else 'NO')); raise SystemExit(0 if ok else 2)
