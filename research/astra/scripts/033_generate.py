"""Replay N1 on design light with injections before windows, mask and detrending."""
import argparse
from collections import defaultdict
from datetime import datetime, timedelta, timezone
import importlib
import json
import os
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
D = importlib.import_module('033_inputs')
H = D.H


def main(campaign, slot, slots, phase, version, identity=False):
    os.environ.update(SS_SET=campaign, VESPER_OPTS='c6,p1', NUMBA_NUM_THREADS='2')
    guard = H.Guard()
    guard.start()
    guard.allow_machine_inputs(campaign)
    import numpy as np
    import pandas as pd
    import stage2_search as S2
    import stage3 as S3
    import stage3_core as C
    import sap_twin as T
    import vopts as V
    C.use_grid(S2, C.GRID_V5)
    assert phase == 'background', 'Only the background stage is implemented here'
    floor = float(version)
    assert floor in (7., 6.75, 6.5, 6.25, 6.)
    original_events = S2.Prod.events
    S2.Prod.events = lambda self, thr=None: original_events(self, floor if thr is None else thr)
    out = H.OUT / f'generated-{version}-{campaign}'
    out.mkdir(exist_ok=True)
    progress_file = out / f'progress-{phase}-{slot}{"-identity" if identity else ""}.json'
    now = datetime.now(timezone(timedelta(hours=3)))
    progress = dict(status='running', started=now.isoformat(), expected_finish=(now + timedelta(hours=5)).isoformat())
    def save():
        pending = progress_file.with_suffix('.pending')
        pending.write_text(json.dumps(progress), encoding='utf-8')
        pending.replace(progress_file)
    save()
    S3._init3(out, campaign, C.GRID_V5)
    # Choose only permitted reference hosts. Never open a fenced reference file.
    refs = {}
    for r in pd.read_csv(C.MANIFEST).drop_duplicates('file').itertuples():
        if r.author == 'SPOC' and str(r.tic) in guard.seen[campaign]:
            sec = int(r.file.split('-s')[1][:4])
            p = H.DATA / campaign / str(r.tic) / r.file
            guard.allow_design_file(p)
            refs.setdefault(sec, p)
    S2.S['spoc_by_sector'] = {sec: str(p) for sec, p in refs.items()}
    best = {(r.tic, r.sector): r.product for r in pd.read_csv(C.BEST).itertuples()}
    draws = defaultdict(list)
    if phase != 'background':
        rows = json.loads((H.OUT/'records'/f'{phase}-{campaign}.json').read_text(encoding='utf-8'))
        for r in rows:
            assert str(r['star']) in guard.seen[campaign]
            if phase.startswith('T156'):
                draws[r['star'],r['sector']].append(r)
            elif r['observed']:
                for sec in r['changed']:
                    draws[r['star'],sec].append(r)
    source = H.DATA / f'stage3_{campaign}' / f'r1dev_{campaign}_seen_{H.DEVELOPMENT_HASH}'
    sectors = defaultdict(list)
    for kind in D.KINDS:
        for p in sorted((source / kind).glob('*.json')):
            star, sec = map(int, p.stem.split('_'))
            if str(star) not in guard.seen[campaign]:
                continue
            guard.allow_design_file(p)
            previous = json.loads(p.read_text(encoding='utf-8'))
            files = []
            for meta in previous['meta']:
                file = H.DATA / campaign / str(star) / Path(meta['file'].removesuffix(T.SUFFIX)).name
                guard.allow_design_file(file)
                files.append(str(file) + (T.SUFFIX if kind == 'groups_sap' else ''))
            sectors[star, sec].append((kind, files, previous))
    if phase != 'background':
        assert draws.keys() <= sectors.keys(), 'Trial sector absent from design context'
    work = [(key, products) for key, products in sorted(sectors.items()) if phase == 'background' or key in draws]
    if identity:
        work = work[:25]
    work = work[slot::slots]
    raw_load, raw_prepare = S2.load, S2.prepare
    raw, prepared = {}, {}
    active, sign, depth = [], 0, 0.
    def load(path, info=False):
        key = str(path), T.MODE['sap'], T.MODE['pdc'], info
        if key not in raw:
            raw[key] = raw_load(path, info=info)
        result = raw[key]
        if not sign:
            return result
        t, f = result[:2]
        f = f.copy()
        for center, duration in active:
            f -= sign * depth * np.clip((duration / 2 - abs(t - center)) / (.1 * duration), 0, 1)
        return t, f, *result[2:]
    def prepare(path):
        key = str(path)
        if key not in prepared:
            prepared[key] = raw_prepare(path)
        return prepared[key]
    S2.load, S2.prepare = load, prepare
    completed, generated = 0, 0
    def generate(destination, products, star, sec):
        nonlocal generated
        prepared.clear()
        # Each destination is a different injection. Cache is cleared between all arms.
        for kind, files, old in products:
            S2.GROUPS = destination / kind
            assert S2.GROUPS.is_dir(), 'Output folders must be pre-created'
            path = Path(S3.do_group3((star, sec, files)))
            if kind == 'groups_sap':
                S3.add_pdc((path, [p.removesuffix(T.SUFFIX) for p in files], best.get((star, sec))))
            group = json.loads(path.read_text(encoding='utf-8'))
            assert not any(str(m.get('status')).startswith('ERROR') for m in group['meta']), 'Preparation error'
            if phase == 'background' and not identity:
                def metadata(rows):
                    return sorted(json.dumps(dict(m, file=Path(m['file']).name), sort_keys=True) for m in rows)
                assert metadata(group['meta']) == metadata(old['meta']), 'N1 changed untouched preprocessing metadata'
            if identity or floor == 7.:
                canon = lambda ev: sorted(json.dumps(e, sort_keys=True) for e in ev)
                assert canon(group['events']) == canon(old['events']), 'N1-off raw replay identity failed'
            generated += 1
    try:
        for (star, sec), products in work:
            marker = out / f'group-{star}-{sec}.complete.json'
            if marker.exists():
                for kind, files, old in products:
                    saved = json.loads((out/'background'/kind/f'{star}_{sec}.json').read_text(encoding='utf-8'))
                    assert (saved['tic'], saved['sector']) == (star, sec)
                    assert not any(str(m.get('status')).startswith('ERROR') for m in saved['meta'])
                completed += 1
                continue
            raw.clear()
            for p in (H.DATA / campaign / str(star)).glob('*.fits'):
                guard.allow_design_file(p)
            if identity or phase == 'background':
                active, sign = [], 0
                generate(out / ('identity' if identity else 'background'), products, star, sec)
            else:
                for r in draws[star, sec]:
                    active = [(r['time'], r['duration_h']/24)] if phase.startswith('T156') else r['observed']
                    depth = r['depth_ppm'] * 1e-6
                    for sign in (1, -1):
                        generate(out / phase / f'trial-{r["trial"]}' / str(sign), products, star, sec)
            marker.write_text(json.dumps({'complete': True}), encoding='utf-8')
            completed += 1
            progress.update(done=completed, total=len(work), groups=generated)
            save()
        if phase == 'background' and not identity and slot == 0:
            (out / 'counts.json').write_text(json.dumps(dict(affected=list(sectors))), encoding='utf-8')
        progress['status'] = 'complete'
        print(campaign, phase, slot, 'sectors', completed, 'groups', generated, 'identity' if identity else 'N1', flush=True)
    except Exception:
        progress['status'] = 'failed'
        raise
    finally:
        progress['finished'] = datetime.now(timezone(timedelta(hours=3))).isoformat()
        save()


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('campaign', choices=('g2', 'g3'))
    p.add_argument('slot', type=int)
    p.add_argument('slots', type=int)
    p.add_argument('phase', choices=('choosing','fresh_old','T156_old','fresh_new','T156_new','background'))
    p.add_argument('version', choices=('7','6.75','6.5','6.25','6'))
    p.add_argument('--identity', action='store_true')
    a = p.parse_args()
    main(a.campaign, a.slot, a.slots, a.phase, a.version, a.identity)
