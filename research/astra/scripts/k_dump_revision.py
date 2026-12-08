"""Apply the bounded pre-seed repair only after the old coordinator has ended.

Run after archiving the first attempt under 048j/attempt-1 and rerunning
048j_prepare.py. Only this task's generated helpers and pins are changed.
"""
import ast
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[3]
HERE=ROOT/'research/astra/scripts'
OUT=ROOT/'data/astra/048j'


def edit(name, old, new):
    p=HERE/name
    text=p.read_text(encoding='utf-8')
    assert text.count(old)==1,(name,old)
    text=text.replace(old,new)
    ast.parse(text)
    p.write_text(text,encoding='utf-8',newline='\n')


def main():
    assert json.loads((OUT/'attempt-1/controller.json').read_text(encoding='utf-8'))['children_ended']
    edit('048j_checks.py',"    if kind == 'catalog-old':",
        "    seal['dump-only-references'] = run.U.read(OUT/'execution-seal.json')['dump-only-references']\n"
        "    if kind == 'catalog-old':")
    edit('048j_fixture_input_guard_checks.py',
        "    Run.read_guard(dict(sha256={relative:expected}))",
        "    Run.read_guard(dict(sha256={relative:expected}, **{\n"
        "        'dump-only-references': U.read(U.OUT/'execution-seal.json')['dump-only-references']}))")
    edit('048j_control.py',"for key, expected in dict(seal['sha256'], **seal['dump-only-references']).items():",
        "for key, expected in seal['sha256'].items():")
    p=HERE/'048j_control.py'
    text=p.read_text(encoding='utf-8').replace("checked=len(seal['sha256'])+len(seal['dump-only-references'])",
        "checked=len(seal['sha256'])")
    text=text.replace('removed_paths_read=0','dump_only_direct_reads=0')
    anchor="        assert not scan('manifest-rechecked.json')"
    text=text.replace(anchor,anchor+"\n        for campaign in ('g2', 'g3'):\n"
        "            with (OUT/f'dump-pin-{campaign}-before.stdout.log').open('wb') as stdout, (OUT/f'dump-pin-{campaign}-before.stderr.log').open('wb') as stderr:\n"
        "                subprocess.run([PY,'-I','-B',str(HERE/'048j_qualification.py'),'dump-pins',campaign,'before'], cwd=ROOT,env=env,stdout=stdout,stderr=stderr,check=True)\n"
        "        counts = [read(OUT/f'dump-pin-{c}-before.json')['checked'] for c in ('g2','g3')]\n"
        "        assert sum(counts) == 56\n"
        "        save('dump-pin-verification.json',dict(status='passed',checked=sum(counts),direct_hash_reads=0,actual_dump_caller=True))\n")
    text=text.replace("            save('remaining-stages.json', receipt)\n            with (OUT/'seal.stdout.log')",
        "            save('remaining-stages.json', receipt)\n            save('qualified-remaining-stages.json', receipt)\n            with (OUT/'seal.stdout.log')")
    ast.parse(text);p.write_text(text,encoding='utf-8',newline='\n')
    edit('048j_qualification.py',"    elif mode == 'known':",'''    elif mode == 'dump-pins':
        campaign, label = sys.argv[2:4]
        run = importlib.import_module('048jq_run')
        candidate = U.read(U.OUT/'execution-seal.json')
        verified = run.read_guard(candidate)
        runtime = open_runtime(campaign)
        expected = {p:h for p,h in candidate['dump-only-references'].items()
                    if p.startswith('data/'+campaign+'/')}
        targets = {(U.ROOT/p).resolve():p for p in expected}
        checked = set()
        for sector, path in runtime.S2.S['spoc_by_sector'].items():
            resolved = Path(path).resolve()
            if resolved in targets:
                runtime.S2.dumps_for(sector)
                if resolved not in verified:
                    raise RuntimeError('Dump reference not byte verified through caller')
                checked.add(targets[resolved])
        assert checked == set(expected)
        U.save(f'dump-pin-{campaign}-{label}.json',dict(status='passed',
            checked=len(checked),sha256=expected,actual_dump_caller=True,
            flux_returned=False,seed_accessed=False))
        print(dict(status='passed',campaign=campaign,dump_pins=len(checked)))
    elif mode == 'known':''')
    edit('048j_seal.py',"    assert len(candidate['dump-only-references']) == 56",'''    import subprocess
    for campaign in ('g2','g3'):
        with (U.OUT/f'dump-pin-{campaign}-final.stdout.log').open('wb') as stdout, (U.OUT/f'dump-pin-{campaign}-final.stderr.log').open('wb') as stderr:
            subprocess.run([sys.executable,'-I','-B',str(HERE/'048j_qualification.py'),
                'dump-pins',campaign,'final'],cwd=U.ROOT,stdout=stdout,stderr=stderr,check=True)
    assert sum(U.read(U.OUT/f'dump-pin-{c}-final.json')['checked'] for c in ('g2','g3')) == 56
    checked += 56
    assert len(candidate['dump-only-references']) == 56''')
    edit('048j_seal.py',"'verification', 'remaining-stages', 'source-check'",
        "'verification', 'qualified-remaining-stages', 'source-check'")
    edit('048j_seal.py',"    evidence = {name+'.json':U.digest(U.OUT/(name+'.json')) for name in names}",
        "    names += [f'dump-pin-{c}-{label}' for c in ('g2','g3') for label in ('before','final')]\n"
        "    evidence = {name+'.json':U.digest(U.OUT/(name+'.json')) for name in names}\n"
        "    evidence.update({p.name:U.digest(p) for p in U.OUT.glob('dump-opens-*.jsonl')})")
    p=OUT/'execution-seal.json'
    seal=json.loads(p.read_text(encoding='utf-8'))
    for f in HERE.glob('048j*.py'):
        key=f.relative_to(ROOT).as_posix()
        seal['sources'][key]=seal['sha256'][key]=hashlib.sha256(f.read_bytes()).hexdigest()
    p.write_text(json.dumps(seal,indent=2)+'\n',encoding='utf-8')
    print('Repaired validators and fixtures; no inherited science pins changed')


if __name__=='__main__':
    main()
