"""Build independent D2 copies. Run once before source locking, never after launch."""
import ast
import hashlib
import json
from pathlib import Path

ROOT = Path(r'D:\second-sun-astra')
S = ROOT/'research/astra/scripts'
OUT = ROOT/'data/astra/033'


def change(text, old, new, count=1):
    assert text.count(old) == count, (old[:90], text.count(old), count)
    return text.replace(old, new)


def write(name, text):
    ast.parse(text)
    (S/name).write_bytes(text.encode('utf-8'))


def main():
    assert not (OUT/'run-source-hashes.json').exists(), 'Sources already locked'
    assert OUT.resolve() == (ROOT/'data').resolve()/'astra/033'
    OUT.mkdir(exist_ok=True)
    (OUT/'source').mkdir(exist_ok=True)
    provenance = {}
    for p in (OUT.with_name('030')/'source').glob('*.py'):
        raw = p.read_bytes().replace(b'\r\n', b'\n')
        data = raw.replace(b'astra/030', b'astra/033').replace(b'"030"', b'"033"').replace(b"'030'", b"'033'")
        ast.parse(data)
        (OUT/'source'/p.name).write_bytes(data)
        provenance[p.name] = dict(source_sha256_lf=hashlib.sha256(raw).hexdigest(), copy_sha256_lf=hashlib.sha256(data).hexdigest())
    assert len(provenance) == 12
    (OUT/'source/provenance.json').write_text(json.dumps(provenance, indent=2), encoding='utf-8')
    for name in ('harness', 'inputs', 'outputs', 'score'):
        text = (S/f'030_{name}.py').read_text(encoding='utf-8').replace('030', '033')
        text = text.replace("import_module('023_scoring_rules')", "import_module('033_scoring_rules')")
        write(f'033_{name}.py', text)
    write('033_scoring_rules.py', (S/'023_scoring_rules.py').read_text(encoding='utf-8'))
    text = (S/'031_generate.py').read_text(encoding='utf-8').replace('031', '033')
    text = change(text, "    N = importlib.import_module('033_notch')\n", '')
    text = change(text, "    M = importlib.import_module('033_detector')\n    M.install(S2, S3, {'B':0., 'N1':21., 'D1':8.}[version])", "    assert phase == 'background', 'Only the background stage is implemented here'\n    floor = float(version)\n    assert floor in (7., 6.75, 6.5, 6.25, 6.)\n    original_events = S2.Prod.events\n    S2.Prod.events = lambda self, thr=None: original_events(self, floor if thr is None else thr)")
    text = change(text, "            raw.clear()\n            for p", "            marker = out / f'group-{star}-{sec}.complete.json'\n            if marker.exists():\n                for kind, files, old in products:\n                    saved = json.loads((out/'background'/kind/f'{star}_{sec}.json').read_text(encoding='utf-8'))\n                    assert (saved['tic'], saved['sector']) == (star, sec)\n                    assert not any(str(m.get('status')).startswith('ERROR') for m in saved['meta'])\n                completed += 1\n                continue\n            raw.clear()\n            for p")
    text = change(text, "            completed += 1\n            progress.update", "            marker.write_text(json.dumps({'complete': True}), encoding='utf-8')\n            completed += 1\n            progress.update")
    text = text.replace("choices=('B','N1','D1')", "choices=('7','6.75','6.5','6.25','6')")
    text = change(text, "            if identity:\n                canon", "            if identity or floor == 7.:\n                canon")
    write('033_generate.py', text)
    # The background scorer takes no planet records as input.
    text = (S/'031_mixed_score.py').read_text(encoding='utf-8').replace('031', '033')
    text = text.replace("import_module('023_scoring_rules')", "import_module('033_scoring_rules')")
    text = change(text, "    assert version in ('B','N1','D1')\n    floor = 7. if version == 'B' else 6.5\n    N = importlib.import_module('033_notch')", "    assert background_only\n    floor = float(version)\n    assert floor in (7., 6.75, 6.5, 6.25, 6.)")
    text = change(text, "events = [e for e in events if e['snr'] >= (6.5 if version == 'N1' or (version == 'D1' and e['dur_h'] <= 8) else 7.)]", "events = [e for e in events if e['snr'] >= floor]")
    start = text.index("                if version == 'N1' or (version == 'D1'")
    end = text.index('                revised = dict', start)
    text = text[:start]+"                mirrored = any(abs(event['center']-r['center']) < FLIP_D for r in opposite) if kind == 'flip' else event['flipmatch']\n"+text[end:]
    start = text.index('    records = [(r,H.OUT)')
    end = text.index('    for number, (record, folder)', start)
    text = text[:start]+'    records = []\n    k2_identity = None\n'+text[end:]
    # Add independently gathered generous radii without changing possible-planet policy.
    start = text.index('    radii = {}')
    end = text.index('\n    def retier', start)
    text = text[:start]+"    radii = importlib.import_module('033_radii').load(guard, campaign)\n"+text[end:]
    text = change(text, "choices=('B','N1','D1')", "choices=('7','6.75','6.5','6.25','6')")
    write('033_background.py', text)
    print('Prepared independent D2 baseline, five separate background paths and 12 guarded pipeline copies.')


if __name__ == '__main__':
    main()
