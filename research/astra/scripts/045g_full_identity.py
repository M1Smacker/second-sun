"""Zero-injection final-record identity in the full clean campaign context."""
import argparse
import hashlib
import importlib
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
D = importlib.import_module('045g_runtime')
U = D.U


def main(campaign):
    Science = importlib.import_module('045g_science')
    qualification = U.read(U.OUT/'qualification-runtime.json')
    if qualification['status'] != 'complete':
        raise RuntimeError('Bounded raw identity not complete')
    schedules = U.read(U.OUT/'qualification-schedule.json')
    runtime = D.open_runtime(campaign)
    baseline, _ = Science.saved_background(runtime)
    replacements = {}
    for slot, tasks in enumerate(schedules):
        for index, (c, star, sector) in enumerate(tasks):
            if c != campaign:
                continue
            events = []
            dest = U.OUT/f'qualification/{qualification["build"]}/slot{slot}/visit{index}'
            marker = U.read(dest/'complete.json')
            U.marker((dest/'complete.json').relative_to(U.OUT).as_posix(), marker['identity'], list(marker['sha256']))
            for kind in ('groups', 'groups_sap'):
                path = dest/kind/f'{star}_{sector}.json'
                if path.exists():
                    events.extend(Science.tag(runtime, U.read(path), kind))
            replacements[star, sector] = events
    changed = [e for e in baseline if (e['tic'], e['sector']) not in replacements]
    changed.extend(e for events in replacements.values() for e in events)
    scorer = Science.Scorer(runtime)
    before = scorer.rank(scorer.frame(baseline))
    after = scorer.rank(scorer.frame(changed))
    a, b = Science.canonical(before), Science.canonical(after)
    if a != b:
        U.save(f'full-zero-{campaign}-difference.json', dict(before=before, after=after))
        raise RuntimeError('Full-context zero-injection final identity differs')
    result = dict(status='passed', campaign=campaign, replaced_visits=len(replacements),
        final_context_records=len(before), all_final_fields_equal=True,
        identity_sha256=hashlib.sha256('\n'.join(a).encode()).hexdigest(),
        recipes=['B', 'K'], seed_accessed=False,
        scope='Raw identity sample overlaid on all clean saved campaign context; both signs and both B/K acceptances')
    U.save(f'full-zero-{campaign}.json', result)
    print(result, flush=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('campaign', choices=('g2', 'g3'))
    main(p.parse_args().campaign)
