"""Download public HTML papers only; save receipts, text and tables privately."""
import importlib.util
import json
from concurrent.futures import ThreadPoolExecutor
from bs4 import BeautifulSoup
from pathlib import Path

spec=importlib.util.spec_from_file_location('prepare',Path(__file__).with_name('047_prepare.py'))
p=importlib.util.module_from_spec(spec); spec.loader.exec_module(p)
PAPERS=['1109.3432','1204.3955','1208.3712','1208.5489','1904.07255',
        '1401.7275','1512.00189','2001.02840','1210.3612','2004.07783',
        '2105.08614','2404.18415','2212.05016','2111.08235']

def fetch(pid):
    try:
        raw,rec=p.get('https://arxiv.org/html/'+pid,'papers/'+pid+'.html')
        soup=BeautifulSoup(raw,'html.parser')
        article=soup.find('article')
        if not article: raise ValueError('No article element; not accepted as full text')
        text=article.get_text(' ',strip=True)
        p.save('papers/'+pid+'.txt',text.encode())
        tables=[]
        for table in article.select('figure.ltx_table'):
            rows=[[c.get_text(' ',strip=True) for c in r.find_all(['td','th'])] for r in table.find_all('tr')]
            tables.append(dict(id=table.get('id'),caption=table.find('figcaption').get_text(' ',strip=True) if table.find('figcaption') else '',rows=rows))
        p.save('papers/'+pid+'-tables.json',json.dumps(tables,indent=2).encode())
        return dict(paper=pid,receipt=rec,text_chars=len(text),tables=len(tables),read_status='FETCHED_NOT_READ')
    except Exception as e:
        return dict(paper=pid,error=type(e).__name__+': '+str(e),read_status='UNAVAILABLE')

if __name__=='__main__':
    p.OUT.mkdir(parents=True,exist_ok=True)
    with ThreadPoolExecutor(max_workers=2) as pool:
        rows=list(pool.map(fetch,PAPERS))
    p.save('literature-receipts.json',json.dumps(rows,indent=2).encode())
    for r in rows: print(r['paper'],r['read_status'],r.get('text_chars',0),r.get('tables',0))
