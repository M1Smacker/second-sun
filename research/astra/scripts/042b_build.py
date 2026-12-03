"""Build candidate source copies only, never execute pipeline entry points.

Supplied patch transformations are AST-extracted, not imported. Candidate code
is redirected to this checkout; use only an output-guarded harness to execute it.
"""
import ast
import difflib
import hashlib
import json
from pathlib import Path
import re

ROOT=Path(__file__).resolve().parents[3]
HOME=ROOT/'research/astra/petrova-next'
OUT=ROOT/'data/astra/042b'
NAMES=('stage2_search.py','detect_v2.py','audit_all.py','audit_paths.py',
       'common_time.py','stage3_core.py','stage3.py','sap_twin.py',
       'stage3_report.py','dataset.py','vopts.py','petrova_mask.py')


def replace(text,old,new):
    assert text.count(old)==1,old
    return text.replace(old,new)


def unified(sources,patch):
    """Strict contextual patch application, refusing missing or ambiguous hunks."""
    lines=patch.splitlines(keepends=True)
    name=None;i=0
    while i<len(lines):
        if lines[i].startswith('+++ b/pipeline/'):
            name=lines[i].strip().split('/')[-1]
        if lines[i].startswith('@@'):
            i+=1;before=[];after=[]
            while i<len(lines) and not lines[i].startswith(('@@','--- ')):
                line=lines[i];i+=1
                if line.startswith((' ','-')): before.append(line[1:])
                if line.startswith((' ','+')): after.append(line[1:])
            sources[name]=replace(sources[name],''.join(before),''.join(after))
            continue
        i+=1


def phase(sources):
    text=sources['stage3_core.py']
    text=replace(text,'def __init__(self, tg, widths=None):','def __init__(self, tg, widths=None, catalogue=None):')
    text=replace(text,'        self.widths = widths or {}','        self.widths = widths or {}\n        self.catalogue = catalogue or {}')
    old='            ph = ((center - t0) / P) % 1.0'
    # Keep legacy by tuples unchanged for C6 consumers. Only C5/overlap share
    # the mask clock. No fitted/drifting clock or covariance model is enabled.
    lead='''            c = self.catalogue.get(int(tic))
            secondary = 0.5
            if c is not None:
                t0, P = c['T0'], c['P']
                if np.isfinite(c['phs']) and np.isfinite(c['ws']):
                    secondary = c['phs'] % 1.0
            ph = ((center - t0) / P) % 1.0'''
    assert text.count(old)==2
    # overlap must calculate widths with the same period, so put this before w.
    text=replace(text,'        for t0, P, _ in self.by.get(int(tic), []):\n'+old,
                      '        for t0, P, _ in self.by.get(int(tic), []):\n'+lead)
    text=replace(text,'        for t0, P, R in self.by.get(int(tic), []):\n            if w is not None:',
                      '        for t0, P, R in self.by.get(int(tic), []):\n'+lead+'''\n            if c is not None:
                Tp = c['wp']
                Ts = c['ws'] if np.isfinite(c['phs']) and np.isfinite(c['ws']) else c['wp']
            elif w is not None:''')
    # The later phase recomputation is redundant but preserves the original path.
    text=text.replace('abs(ph - 0.5) * P','min((ph - secondary) % 1.0, (secondary - ph) % 1.0) * P')
    text=text.replace('nearest catalogue primary eclipse or phase 0.5 (circular secondary)',
                      'nearest primary or secondary using the supplied mask catalogue')
    sources['stage3_core.py']=text
    for name in ('stage3.py','stage3_report.py'):
        text=sources[name]
        old='C.Ephem(pd.read_csv(C.TARGETS, comment="#"), C.eb_widths())'
        count=text.count(old)
        assert count==(1 if name=='stage3.py' else 2)
        text=text.replace(old,old[:-1]+', catalogue=__import__("petrova_mask").cat() if "sc" in C.V.ON else None)')
        sources[name]=text
    sources['vopts.py']=replace(sources['vopts.py'],'"fl", "p1"}', '"fl", "p1", "sc"}')


def main():
    assert (OUT/'baseline-red.json').exists(),'Run failing tests first'
    before={n:(ROOT/'pipeline'/n).read_bytes() for n in NAMES}
    originals={n:b.decode('utf-8').replace('\r\n','\n') for n,b in before.items()}
    staged=HOME/'donnie-sources/011-regression'
    for n in ('petrova_mask.py','detect_v2.py','stage2_search.py'):
        assert (staged/'baseline'/n).read_text(encoding='utf-8')==originals[n]
    tree=ast.parse((staged/'build.py').read_text(encoding='utf-8'))
    ns={}
    exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef)
         and n.name in ('rep','patch_pm','transform')],type_ignores=[]),'staged_transform','exec'),ns)
    tags={'baseline':set(),'bug1':{1},'bug2':{2},'bug3':{3},'bug4':{4,5,6},
          'fix113':set(),'fix114':set(),'bundle':set(range(1,7))}
    manifest={}
    for tag,changes in tags.items():
        src={n:ns['transform'](n,s,changes) for n,s in originals.items()}
        if tag in ('fix114','bundle'): phase(src)
        if tag in ('fix113','bundle'):
            patch=(HOME/'donnie-sources/012-camera/DUMP-FRAME-V2-PROPOSED.patch').read_text(encoding='utf-8')
            if tag=='bundle':
                # Shared option set is an expected overlapping hunk.
                patch=patch.replace('"fl", "p1"}', '"fl", "p1", "sc"}').replace('"fl", "p1", "df"}', '"fl", "p1", "sc", "df"}')
            unified(src,patch)
        patch=[]
        for n in NAMES:
            if src[n]!=originals[n]:
                patch+=list(difflib.unified_diff(originals[n].splitlines(True),src[n].splitlines(True),fromfile='a/pipeline/'+n,tofile='b/pipeline/'+n))
        dest=HOME/'candidates'/tag;dest.mkdir(parents=True,exist_ok=True)
        (HOME/'candidates'/f'{tag}.patch').write_text(''.join(patch),encoding='utf-8',newline='\n')
        manifest[tag]={}
        for n,s in src.items():
            # Strip no science. Copies preserve supplied published-system constants.
            s=s.replace('D:\\second-sun', 'D:\\second-sun-astra')
            s=s.replace('D:\\\\second-sun\\\\', 'D:\\\\second-sun-astra\\\\')
            # Direct entry points must not be invoked; harness owns all output paths.
            ast.parse(s)
            (dest/n).write_text(s,encoding='utf-8',newline='\n')
            manifest[tag][n]=hashlib.sha256(s.encode()).hexdigest()
        if tag not in ('baseline','bundle'):
            mutant=HOME/'mutants'/tag;mutant.mkdir(parents=True,exist_ok=True)
            # Reverting the single patch is the explicit mutation.
            for n in NAMES:
                (mutant/n).write_bytes((HOME/'candidates/baseline'/n).read_bytes())
    assert all((ROOT/'pipeline'/n).read_bytes()==b for n,b in before.items())
    result=dict(frozen_sha256={n:hashlib.sha256(b).hexdigest() for n,b in before.items()},
                staged_baseline_matches=True, candidates=manifest)
    (OUT/'source-manifest.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print('Built baseline, six individual candidates, bundle, and six revert mutants; frozen bytes unchanged')


if __name__=='__main__': main()
