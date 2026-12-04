"""Private primary-source reading aid; no light, pipeline imports or Git writes.
Run with the project venv and -B. All outputs stay under data/astra/047b.
"""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from urllib.request import Request, urlopen
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[3]
OLD = ROOT / 'data/astra/047'
OUT = ROOT / 'data/astra/047b'

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def article(path):
    soup = BeautifulSoup(path.read_bytes(), 'html.parser')
    a = soup.find('article')
    if a is None:
        raise ValueError('No full article')
    for m in a.find_all('math'):
        m.replace_with(m.get('alttext', m.get_text(' ', strip=True)))
    return a

def prepare():
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT/'papers').mkdir(exist_ok=True)
    receipts=[]
    for p in sorted((OLD/'papers').glob('*.html')):
        target=OUT/'papers'/p.name
        if not target.exists(): target.write_bytes(p.read_bytes())
        assert sha(p)==sha(target)
        a=article(target)
        text=a.get_text(' ',strip=True)
        (target.with_suffix('.txt')).write_text(text,encoding='utf-8',newline='\n')
        receipts.append(dict(paper=p.stem,sha256=sha(target),bytes=target.stat().st_size,
                             text_chars=len(text),headings=[h.get_text(' ',strip=True) for h in a.select('.ltx_title')],
                             read_status='NOT_READ_THIS_CONTINUATION'))
    for name in ['metadata-all.json','truth-list.json']:
        p=OLD/name
        (OUT/('inherited-'+name)).write_bytes(p.read_bytes())
    (OUT/'source-inventory.json').write_text(json.dumps(receipts,indent=2),encoding='utf-8')
    print('Workspace:',ROOT,'\nPrivate output:',OUT)
    for r in receipts:
        print(r['paper'],r['text_chars'],r['headings'])

def read(pid,start,end):
    p=OUT/'papers'/f'{pid}.txt'
    t=p.read_text(encoding='utf-8')
    print(f'Paper {pid}, chars {start}:{min(end,len(t))}, total {len(t)}')
    print(t[start:end])

def fetch(pid):
    target=OUT/'papers'/f'{pid}.html'
    if target.exists(): raise ValueError('Refusing to replace source')
    url='https://arxiv.org/html/'+pid
    raw=urlopen(Request(url,headers={'User-Agent':'SecondSun/047b literature'}),timeout=45).read()
    target.write_bytes(raw)
    a=article(target)
    target.with_suffix('.txt').write_text(a.get_text(' ',strip=True),encoding='utf-8',newline='\n')
    receipt=dict(url=url,bytes=len(raw),sha256=sha(target),file=str(target.relative_to(OUT)))
    (OUT/f'fetch-{pid}.json').write_text(json.dumps(receipt,indent=2),encoding='utf-8')
    print(receipt)

if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    p=argparse.ArgumentParser(); p.add_argument('mode',choices=['prepare','read','fetch'])
    p.add_argument('paper',nargs='?'); p.add_argument('start',type=int,nargs='?',default=0)
    p.add_argument('end',type=int,nargs='?',default=24000); args=p.parse_args()
    if args.mode=='prepare': prepare()
    elif args.mode=='fetch': fetch(args.paper)
    else: read(args.paper,args.start,args.end)
