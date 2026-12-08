"""Relocate reviewed helpers and create amendment-7 candidate without science."""
import ast
import hashlib
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[3]
HERE = ROOT/'research/astra/scripts'
OUT = ROOT/'data/astra/048j'


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    old = json.loads((ROOT/'data/astra/048i/execution-seal.json').read_text(encoding='utf-8'))
    removed = json.loads((ROOT/'data/astra/048i/removed-private.json').read_text(encoding='utf-8'))
    extracted = []
    for name in old['sha256']:
        p = ROOT/name
        if name.startswith('research/astra/scripts/') and not p.exists():
            p.write_bytes(subprocess.check_output(['git','show','astra/048i-k-reseal:'+name],cwd=ROOT))
            extracted.append(name)
    suffixes = ('runtime','science','qualification','source_check','verify','manifest_checks',
        'checks','fixture_input_guard_checks','fixture_amendment_checks','fixture_checks',
        'fixture_integration_checks','fixture_driver_checks','known_context','seal','control')
    for suffix in suffixes:
        text = (HERE/f'048i_{suffix}.py').read_text(encoding='utf-8').replace('048i','048j')
        if suffix == 'qualification':
            begin = text.index('import importlib.util as _spec')
            end = text.index('HERE = Path', begin)
            text = text[:begin]+text[end:]
            anchor = "        exec(compile(text, str(path), 'exec'), module.__dict__)"
            text = text.replace(anchor, anchor+"\n        if path.name == '045h_run.py':\n"
                "            guard = importlib.import_module('048j_dump_guard')\n"
                "            module.read_guard = lambda seal: guard.install(U, seal)\n")
        if suffix == 'seal':
            text = text.replace("for path, expected in candidate['sha256'].items():",
                "for path, expected in candidate['sha256'].items():")
            text = text.replace("    parsed = 0", "    assert len(candidate['dump-only-references']) == 56\n"
                "    assert U.read(U.OUT/'dump-mutation.json')['status'] == 'passed'\n"
                "    parsed = 0")
            text = text.replace("'verification', 'remaining-stages'", "'dump-mutation', 'manifest-recount', 'dump-pin-verification', 'verification', 'remaining-stages'")
        if suffix == 'control':
            text = text.replace("'048j_guard_mutation.py'", "'048j_guard_mutation.py'")
            text = text.replace("    removed = {r['path'] for r in read(OUT/'removed-private.json')}", "    removed = set(seal['dump-only-references'])")
            # Dump-only byte verification is explicitly required by brief step 3.
            # Separate receipt; never add them to general read membership.
            text = text.replace("for key, expected in seal['sha256'].items():",
                "for key, expected in dict(seal['sha256'], **seal['dump-only-references']).items():")
            text = text.replace("checked=len(seal['sha256'])", "checked=len(seal['sha256'])+len(seal['dump-only-references'])")
            text = text.replace("            receipt['status'] = 'complete'", "            receipt['status'] = 'complete'")
            text = text.replace("    finally:\n        cleanup()", "    finally:\n        cleanup()")
        (HERE/f'048j_{suffix}.py').write_text(text,encoding='utf-8',newline='\n')
        ast.parse(text)
    seal = dict(old, status='INCOMPLETE_NO_SEED', qualification={})
    seal.pop('qualification_evidence_sha256',None)
    seal['sha256'] = dict(old['sha256'])
    seal['dump-only-references'] = {r['path']:r['sha256'] for r in removed}
    assert len(removed) == 56 and not set(seal['dump-only-references']) & set(seal['sha256'])
    # Approval document changed only by Claude's approved amendment 7.
    key='research/astra/k-confirmation/APPROVALS.md'
    before = subprocess.check_output(['git','show','astra/048i-k-reseal:'+key],cwd=ROOT)
    current = (ROOT/key).read_bytes()
    assert current.replace(b'\r\n',b'\n').startswith(before.replace(b'\r\n',b'\n').rstrip())
    seal['sha256'][key]=sha(ROOT/key)
    sources = {k:v for k,v in old['sources'].items() if '/048i' not in k}
    for p in HERE.glob('048j*.py'):
        key=p.relative_to(ROOT).as_posix()
        seal['sha256'][key]=sources[key]=sha(p)
    seal['sources']=sources
    (OUT/'execution-seal.json').write_text(json.dumps(seal,indent=2)+'\n',encoding='utf-8')
    (OUT/'preparation.json').write_text(json.dumps(dict(extracted=extracted,
        original_pins_changed=[dict(path='research/astra/k-confirmation/APPROVALS.md',
            reason='Claude appended approved amendment 7')], dump_references=56,
        dump_pins_unchanged=True),indent=2)+'\n',encoding='utf-8')
    print('ROOT:',ROOT,'OUTPUT:',OUT,'dump references:',56)


if __name__=='__main__':
    main()
