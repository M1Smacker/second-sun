"""Independent metadata count and bounded throughput projection, no pipeline."""
from collections import Counter, defaultdict
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT/'data/astra/045h'


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def main():
    runtime = read(OUT/'qualification-runtime.json')
    if runtime['status'] != 'complete' or runtime['exit_codes'] != [0]*7:
        raise RuntimeError('No successful seven-worker measurement')
    counts = Counter()
    for path in (OUT/'qualification'/runtime['build']).glob('worker*.json'):
        counts.update(read(path)['counts'])
    if counts['resumed_visits']:
        raise RuntimeError('Resume skip time is not raw replay throughput')
    seconds = runtime['wall_seconds']
    rate = counts['new_visits']/seconds
    visits = read(ROOT/'data/astra/045/visits.json')
    hosts = read(ROOT/'data/astra/045/hosts.json')
    by_host = defaultdict(set)
    for v in visits:
        if v['available']:
            by_host[v['campaign'], v['tic']].add(v['sector'])
    nbackground = sum(map(len, by_host.values()))
    worst = []
    for lo, hi in ((5, 10), (10, 14), (14, 20), (20, 27.4), (27.4, float('inf'))):
        eligible = [h for h in hosts if lo <= float(h['period']) < hi and h['possible_input_eligible']]
        # Upper bound, assign the 400 slots to the largest visit inventories
        # under cap nine. Does not inspect a seed, light, or any recovery.
        inventory = sorted((len(by_host[h['campaign'], h['tic']]) for h in eligible), reverse=True)
        weights = [n for n in inventory for _ in range(9)]
        if len(weights) < 400:
            raise RuntimeError('Insufficient locked capacity')
        worst.append(sum(weights[:400]))
    work_upper = nbackground+4*sum(worst)+2*2400
    raw_background_hours = nbackground/rate/3600
    projection = dict(status='BOUNDED_MEASUREMENT_ONLY', workers=7,
        wall_seconds=seconds, counts=dict(counts), host_visits_per_second=rate,
        available_background_visits=nbackground,
        background_only_hours_at_sample_rate=raw_background_hours,
        raw_work_inventory_upper_visits=work_upper,
        raw_work_inventory_upper_hours_at_sample_rate=work_upper/rate/3600,
        possible_all_visit_upper_by_bin=worst,
        expected_complete_confirmation_wall_time='UNCERTAIN, not established',
        limitations=['Warm caches, predetermined small identity slice',
                     'Same source produces B/K, raw replay not doubled by recipe',
                     'Upper inventory assumes every geometry affects every visit and both parent depths differ',
                     'Excludes inference, context scoring, journals, preflight and I/O contention',
                     'Not a full-run timing or a confidence interval'])
    (OUT/'throughput.json').write_text(json.dumps(projection, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(projection))


if __name__ == '__main__':
    main()
