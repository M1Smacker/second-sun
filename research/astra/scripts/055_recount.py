"""055 input-sufficiency check and raw census, NOT a final primary-event recount.

Usage: approved-python -B research/astra/scripts/055_recount.py RUN_FOLDER OUT_DIR
Reads only groups/*.json, groups_sap/*.json and v7.json inside the run.
Exit 2 means missing evidence prevents the requested final recount. No leads
are emitted: saved tiers precede readout-time union and cross-sector flags.
"""
import argparse
from collections import Counter
import ctypes
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
OUTPUT_ROOT = (ROOT / 'data/astra/055').resolve()


def memory_floor():
    class Memory(ctypes.Structure):
        _fields_ = [('length', ctypes.c_ulong), ('load', ctypes.c_ulong),
                    ('total', ctypes.c_ulonglong), ('available', ctypes.c_ulonglong),
                    ('rest', ctypes.c_ulonglong * 5)]
    m = Memory()
    m.length = ctypes.sizeof(m)
    if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)):
        raise RuntimeError('Cannot verify free RAM')
    if m.available < 3 * 2**30:
        raise RuntimeError('Free RAM below 3 GiB; no input scan started or continued')


def census(run):
    # Test the explicitly authorized completion sentinel before listing groups.
    if not (run / 'v7.json').is_file():
        raise RuntimeError('Completion marker absent; run contents not read')
    memory_floor()
    v7 = json.loads((run / 'v7.json').read_text(encoding='utf-8'))
    out = {'v7': v7, 'folders': {}, 'final_recount_available': False}
    digest = hashlib.sha256()
    for folder in ('groups', 'groups_sap'):
        counts = Counter()
        status, arms, tiers = Counter(), Counter(), Counter()
        keys = {'root': set(), 'meta': set(), 'events': set()}
        visits, stars = set(), set()
        for index, path in enumerate(sorted((run / folder).glob('*.json'))):
            if index % 100 == 0:
                memory_floor()
            raw = path.read_bytes()
            digest.update(folder.encode('ascii') + hashlib.sha256(raw).digest())
            g = json.loads(raw.decode('utf-8'))
            counts['group_files'] += 1
            keys['root'].update(g)
            visits.add((g['tic'], g['sector']))
            stars.add(g['tic'])
            counts['groups_with_explicit_best'] += int('best' in g)
            counts['groups_with_multiple_products'] += int(
                len({m['product'] for m in g['meta']}) > 1)
            counts['groups_with_pdc_check_v7u'] += int(g.get('pdc_check') == 'v7u')
            for m in g['meta']:
                keys['meta'].update(m)
                counts['meta_rows'] += 1
                status[m['status']] += 1
                counts['meta_rows_with_best'] += int('best' in m)
            for e in g['events']:
                keys['events'].update(e)
                counts['event_rows_all_products'] += 1
                arms[e['kind']] += 1
                tiers[e.get('tier', 'missing')] += 1
                for field in ('best', 'primary', 'common', 'orbit_lock', 'p1_veto'):
                    counts['events_with_' + field] += int(field in e)
        out['folders'][folder] = dict(
            counts= dict(counts), status=dict(status), raw_arms=dict(arms),
            saved_pre_readout_tiers=dict(tiers), group_visits=len(visits),
            group_stars=len(stars), schema={k: sorted(v) for k, v in keys.items()})
    out['input_content_digest'] = digest.hexdigest()
    out['blockers'] = [
        'Primary-product assignment is absent. The readout uses an external best-product table.',
        'Saved tiers precede final SAP union, common-moment, c6 and p1 flags.',
        'v7.json is written before pdc_pass; marker presence alone does not prove completion.'
    ]
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('run_folder', type=Path)
    parser.add_argument('out_dir', type=Path)
    args = parser.parse_args()
    run, outdir = args.run_folder.resolve(), args.out_dir.resolve()
    if not outdir.is_relative_to(OUTPUT_ROOT):
        parser.error('OUT_DIR must be under data/astra/055')
    allowed = [
        ROOT / 'data/stage3_g2/r1_g2_unseen_bcd29c7aabb0',
        ROOT / 'data/stage3_g3/r1_g3_unseen_bcd29c7aabb0',
        ROOT / 'data/stage3/r1_g1_unseen_bcd29c7aabb0',
    ]
    if run not in [p.resolve() for p in allowed] and not run.is_relative_to(OUTPUT_ROOT):
        parser.error('RUN_FOLDER is not an authorized finished run or 055 fixture')
    print('Run:', args.run_folder, 'Output:', args.out_dir, flush=True)
    result = census(run)
    outdir.mkdir(parents=True, exist_ok=True)
    (outdir / 'input-audit.json').write_text(
        json.dumps(result, indent=2, sort_keys=True) + '\n', encoding='utf-8')
    print(json.dumps({k: v['counts'] for k, v in result['folders'].items()}, sort_keys=True))
    print('BLOCKED: primary products and final tiers cannot be recovered from permitted inputs alone.')
    return 2


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (RuntimeError, ValueError, OSError, KeyError) as error:
        # Do not echo exceptions containing event values or individual filenames.
        print('REFUSED:', type(error).__name__, '(no final recount or lead sheet written)')
        sys.exit(2)
