"""Synthetic seal integration tests. Git is simulated, no Git writes."""
import importlib,json,subprocess,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
D=importlib.import_module('046c_draw'); C=importlib.import_module('046c_public_check')
def main():
    fixture=D.OUT/'seal-fixture'; fixture.mkdir(parents=True,exist_ok=True)
    C.ROOT=fixture;C.OUT=fixture/'private';C.OUT.mkdir(exist_ok=True)
    C.DRAW='draw.json'
    ids=[format(i,'016x') for i in range(600)]
    fields=dict(p1=[0],p2=[0],ecl=[],tc=1.,box_h=6.,t_lo=0.,t_hi=2.,sigma=1.,phase=.2,wp=.03,ws=.03,binary_period=15.)
    deck=dict(v=1,id='t194-scored-1',kind='scored',size=20,items=[dict(fields,id=i) for i in ids])
    files={'deck-scored.json':deck,'deck-practice.json':{},'key.json':{},'petrova-kept.json':{},'practice-answers.json':{}}
    for n,o in files.items():(C.OUT/n).write_bytes(D.raw(o))
    draw=dict(status='READY FOR MERGE SEAL',private_sha256={n:D.sha(D.raw(o)) for n,o in files.items()},source_sha256={},item_sha256={x['id']:D.sha(D.raw(x)) for x in deck['items']})
    drawbytes=D.raw(draw);(fixture/'draw.json').write_bytes(drawbytes)
    answer=D.raw(dict(deck='t194-scored-1',scores={i:50 for i in ids}));h=D.sha(answer)
    mode='good'
    def git(*args):
        if args[0]=='rev-list':return b'seal\n'
        if args[0]=='merge-base':
            if mode=='not-ancestor':raise subprocess.CalledProcessError(1,args)
            return b''
        if args[0]=='show':
            if args[1]=='main:draw.json':return b'changed' if mode=='changed-main' else drawbytes
            if args[1]=='seal:draw.json':return drawbytes
            if args[1]=='seal^1:draw.json':raise subprocess.CalledProcessError(1,args)
            if args[1]=='answer:answers.json':return answer
        raise AssertionError(args)
    C.git=git
    assert C.check('answer','answers.json',h)
    refused=0
    for mode in ('not-ancestor','changed-main'):
        assert not C.check('answer','answers.json',h);refused+=1
    mode='good'
    assert not C.check('answer','answers.json','0'*64);refused+=1
    p=C.OUT/'key.json';old=p.read_bytes();p.write_bytes(b'changed')
    assert not C.check('answer','answers.json',h);refused+=1;p.write_bytes(old)
    for path in ('../answers.json','-bad','C:bad','bad\\path'):
        assert not C.check('answer',path,h);refused+=1
    assert C.check('answer','answers.json',h)
    print('PASS: synthetic merge/answer linkage; '+str(refused)+' refusals; no actual Git seal established')
if __name__=='__main__':main()
