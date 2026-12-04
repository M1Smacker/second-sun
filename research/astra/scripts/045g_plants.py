"""Bounded raw paired plant replay using one old choosing truth per campaign.

No confirmation random coordinates, seed, or fresh decision outcome.
"""
import argparse
import importlib
from pathlib import Path
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
D = importlib.import_module('045g_runtime')
U = D.U


def main(campaign):
    Science = importlib.import_module('045g_science')
    clean, _, _, hosts = D.adapter().physical_guard()
    records = U.read(U.ROOT/f'data/astra/033/records/choosing-{campaign}.json')
    eligible = sorted((r for r in records if r['star'] in clean and r['observed']), key=lambda r:r['trial'])
    record = dict(eligible[0], population='possible')
    host = next(h for h in hosts if h['campaign'] == campaign and int(h['tic']) == record['star'])
    record.update(tmag=host['tmag'], original_radius=host['original_radius'])
    runtime = D.open_runtime(campaign)
    baseline, cameras = Science.saved_background(runtime)
    record['cameras'] = {str(s):sorted(cameras[record['star'], s]) for s in record['changed']}
    Results = importlib.import_module('045g_results')
    radii = Results.radius_provenance(runtime, Science.Scorer(runtime))
    U.save(f'radius-provenance-{campaign}.json', radii)
    record = Results.annotate(runtime, record, radii[record['star']])
    start = time.monotonic()
    result, files = Science.replay(runtime, baseline, record, f'bounded-plants/{campaign}')
    receipt = dict(status='complete', campaign=campaign, raw_plant_signs=2,
                   changed_visits=len(record['changed']), generated_files=len(files),
                   seconds=time.monotonic()-start, seed_accessed=False,
                   historical=result['real'], flip=result['flip'],
                   attribution=result['real_attributed'], flip_attribution=result['flip_attributed'],
                   scope='One saved choosing truth, not a fresh confirmation draw')
    U.save(f'bounded-plants-{campaign}.json', receipt)
    print(receipt, flush=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('campaign', choices=('g2', 'g3'))
    main(p.parse_args().campaign)
