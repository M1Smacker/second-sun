"""Prepare post-selection replay definitions without drawing or scoring planets."""
import importlib
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
B = importlib.import_module('033_prepare')
S, OUT = B.S, B.OUT


def main():
    assert not (OUT/'run-source-hashes.json').exists()
    for name in ('orbits', 'records', 'draws'):
        text = (S/f'031_{name}.py').read_text(encoding='utf-8').replace('031', '033')
        if name == 'draws':
            text = text.replace('2026112201', '2026112401').replace('2026112202', '2026112402')
        # Both draw and records entry points refuse to run before selection.
        if name in ('records', 'draws'):
            marker = '    os.environ.update' if name == 'records' else '    assert OUT.resolve()'
            at = text.index(marker)
            text = text[:at]+"    assert ("+('H.' if name == 'records' else '')+"OUT/'chosen.json').is_file(), 'Background selection must precede planet generation'\n"+text[at:]
        B.write(f'033_{name}.py', text)
    text = (S/'031_generate.py').read_text(encoding='utf-8').replace('031','033')
    text = B.change(text, "    N = importlib.import_module('033_notch')\n", '')
    text = B.change(text, "    M = importlib.import_module('033_detector')\n    M.install(S2, S3, {'B':0., 'N1':21., 'D1':8.}[version])", "    assert version in ('B', 'D2') and phase in ('fresh_new', 'T156_new')\n    chosen = json.loads((H.OUT/'chosen.json').read_text(encoding='utf-8'))\n    floor = 7. if version == 'B' else chosen['threshold']\n    original_events = S2.Prod.events\n    S2.Prod.events = lambda self, thr=None: original_events(self, floor if thr is None else thr)")
    text = B.change(text, "            raw.clear()\n            for p", "            marker = out / f'{phase}-group-{star}-{sec}.complete.json'\n            if marker.exists():\n                completed += 1\n                continue\n            raw.clear()\n            for p")
    text = B.change(text, "            completed += 1\n            progress.update", "            marker.write_text(json.dumps({'complete': True}), encoding='utf-8')\n            completed += 1\n            progress.update")
    text = text.replace("choices=('B','N1','D1')", "choices=('B','D2')")
    B.write('033_planet_generate.py', text)
    text = (S/'031_mixed_score.py').read_text(encoding='utf-8').replace('031','033')
    text = text.replace("import_module('023_scoring_rules')", "import_module('033_scoring_rules')")
    text = B.change(text, "    assert version in ('B','N1','D1')\n    floor = 7. if version == 'B' else 6.5\n    N = importlib.import_module('033_notch')", "    assert version in ('B','D2') and phase in ('fresh_new','T156_new')\n    chosen = json.loads((H.OUT/'chosen.json').read_text(encoding='utf-8'))\n    floor = 7. if version == 'B' else chosen['threshold']")
    text = B.change(text, "events = [e for e in events if e['snr'] >= (6.5 if version == 'N1' or (version == 'D1' and e['dur_h'] <= 8) else 7.)]", "events = [e for e in events if e['snr'] >= floor]")
    start = text.index("                if version == 'N1' or (version == 'D1'")
    end = text.index('                revised = dict', start)
    text = text[:start]+"                if kind == 'flip':\n                    mirrored = i in flips if strict else any(abs(event['center']-r['center']) < FLIP_D for r in opposite)\n                else:\n                    mirrored = event['flipmatch']\n"+text[end:]
    text = text.replace("if version == 'B' and kind == 'flip' and strict:", "if kind == 'flip' and strict:")
    start = text.index('    radii = {}'); end = text.index('\n    def retier',start)
    text = text[:start]+"    radii = importlib.import_module('033_radii').load(guard, campaign)\n"+text[end:]
    text = B.change(text, "    coverage = {} if version == 'B' else json.loads((generated / 'counts.json').read_text(encoding='utf-8'))", "    background_root = H.OUT/f'generated-{floor:g}-{campaign}'\n    coverage = {} if version == 'B' else json.loads((background_root/'counts.json').read_text(encoding='utf-8'))")
    text = B.change(text, '        return generated', '        return background_root')
    # Index zero is the requested recipe; index one keeps the same replay without cap.
    text = B.change(text, "            flags[index] = four if mode == 'V0' else [four[1], four[3]]", "            flags[index] = [four[1] if version == 'D2' else four[0], four[0], four[2], four[3]]")
    text = B.change(text, "                h['second_product']", "                h['cap'] = version == 'D2' and radii.get(star) is not None and e['depth_ppm'] > radii[star]\n                h['second_product']")
    text = B.change(text, "            result[arm + '_crossings'] = sorted(hits[0] - prior[0])", "            result[arm + '_crossings'] = sorted(hits[0] - prior[0])\n            result[arm + '_cap_removed_matches'] = len(hits[1] - hits[0])")
    text = text.replace("choices=('B','N1','D1')", "choices=('B','D2')")
    B.write('033_planet_score.py', text)
    # Full statistical summary adapted to two recipes and the saved eligible rows.
    text = (S/'031_summary.py').read_text(encoding='utf-8').replace('031','033').replace('D1','D2')
    text = text.replace("PHASES=('choosing','fresh_old','T156_old','fresh_new','T156_new')", "PHASES=('fresh_new','T156_new')")
    text = text.replace("VERSIONS=('B','N1','D2')", "VERSIONS=('B','D2')")
    text = text.replace('len(present),6', 'len(present),4').replace('reshape(-1,5,6)', 'reshape(-1,5,4)')
    text = text.replace('[:,4]', '[:,2]').replace('[:,:,4]', '[:,:,2]').replace('[:,:,5]', '[:,:,3]')
    text = text.replace("['rates'][4]", "['rates'][2]")
    start = text.index("    assert len(combined['choosing'])")
    end = text.index('    populations={}',start)
    text = text[:start]+text[end:]
    start = text.index("    assert round(populations['choosing_all']")
    end = text.index('    new=[e for e',start)
    text = text[:start]+"    backgrounds = {}\n    for version in VERSIONS:\n        filename_version = '7' if version == 'B' else f\"{json.loads((OUT/'chosen.json').read_text(encoding='utf-8'))['threshold']:g}\"\n        column = 0 if version == 'B' else 1\n        backgrounds[version] = [e for c in ('g2','g3') for e in json.loads((OUT/'scored'/f'choosing-{c}-{filename_version}-background.json').read_text(encoding='utf-8'))['background'] if e['options'][column]]\n    counts={v:{arm:sum(e['kind']==arm for e in events) for arm in ('real','flip')} for v,events in backgrounds.items()}\n    assert counts['B']==dict(real=174,flip=79)\n"+text[end:]
    # Planet score documents contain their corresponding untouched candidates too.
    text = text.replace("docs['choosing',c,", "docs['fresh_new',c,")
    text = text.replace("e['options'][0]] for v in VERSIONS", "e['options'][0]] for v in VERSIONS")
    # The reusable validator is part of the actual summary path, not a stand-alone toy.
    text = text.replace('import statistics', "import statistics\nimport importlib\nimport sys\nsys.path.insert(0,str(Path(__file__).parent))\nPOLICY=importlib.import_module('033_policy')")
    text = B.change(text, '            for trial,r in records.items():', "            POLICY.paired_summary(list(records.values()), {v:list(rows.values()) for v,rows in versions.items()})\n            for trial,r in records.items():")
    text = B.change(text, "    result=dict(status='computed'", "    cap_losses={phase:{v:{arm:sum(r[v][arm+'_cap_removed_matches'] for r in rows) for arm in ('real','flip')} for v in VERSIONS} for phase,rows in combined.items()}\n    result=dict(cap_removed_crossing_matches=cap_losses,status='computed'")
    B.write('033_summary.py', text)
    text = (S/'031_t109.py').read_text(encoding='utf-8').replace('031','033').replace('D1','D2')
    text = text.replace("N = importlib.import_module('033_notch')", '')
    text = B.change(text, '    floor = 6.5\n    assert floor == 6.5', "    floor = 7. if baseline_only else json.loads((H.OUT/'chosen.json').read_text(encoding='utf-8'))['threshold']\n    caps = importlib.import_module('033_radii').load(guard, 'g2')")
    text = B.change(text, "generated = H.OUT / 'generated-D2-g2/background'", "generated = H.OUT / f'generated-{floor:g}-g2/background'")
    start = text.index('        key = lambda e:')
    end = text.index('        if not events:',start)
    text = text[:start]+"        events = scope['bench'](events, period, C)\n"+text[end:]
    text = B.change(text, "        tiers = [scope['tier_under'](frame, pools, i, 'OAE', C) for i in near.index]", "        tiers = [scope['tier_under'](frame, pools, i, 'OAE', C) if not n1 or caps.get(star) is None or frame.loc[i, 'depth_ppm'] <= caps[star] else '2' for i in near.index]")
    B.write('033_t109.py',text)
    print('Post-selection definitions prepared. No new planet draws or scores generated.')


if __name__ == '__main__':
    main()
