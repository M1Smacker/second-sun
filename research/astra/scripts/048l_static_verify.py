"""Bounded final byte/inventory check; never opens FITS, events or seed contents."""
import ast
import importlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
P = importlib.import_module('048l_preflight')


def main():
    old = P.read(P.ROOT/'data/astra/048j/execution-seal.json')
    current = P.read(P.OUT/'execution-seal.json')
    old_source_changes = [name for name, expected in old['sources'].items()
                          if P.digest(P.ROOT/name) != expected]
    new_source_changes = [name for name, expected in current['sources'].items()
                          if P.digest(P.ROOT/name) != expected]
    frozen = ('stage2_search', 'detect_v2', 'audit_all', 'audit_paths', 'common_time',
              'stage3_core', 'stage3', 'sap_twin', 'stage3_report', 'dataset', 'vopts', 'petrova_mask')
    pins = P.read(P.ROOT/'data/astra/045/input-hashes.json')
    frozen_matches = sum(P.digest(P.ROOT/f'pipeline/{name}.py') ==
                         pins['sources'][f'pipeline/{name}.py'] for name in frozen)
    overlap = set(current['dump-only-references']) & (set(pins['files']) | set(pins['sources']))
    evidence_matches = sum(P.digest(P.member(P.ROOT, name)) == expected
                           for name, expected in current['qualification_evidence'].items())
    # Existence only. Never open a real seed or journal.
    untouched_seed_locations = {name: not any((P.ROOT/f'data/astra/{name}'/file).exists()
        for file in ('seed.bin', 'seed-journal.json')) for name in ('045', '045h', '048j', '048l')}
    parsed = []
    for path in sorted(HERE.glob('048l*.py')):
        ast.parse(path.read_text(encoding='utf-8'), filename=str(path))
        parsed.append(path.name)
    result = dict(status='passed', inherited_source_pins=len(old['sources']),
        inherited_source_changes=old_source_changes, candidate_source_pins=len(current['sources']),
        candidate_source_changes=new_source_changes, frozen_byte_matches=frozen_matches,
        conservative_python_pins=sum(name.endswith('.py') for name in current['sha256']),
        inherited_evidence_matches=evidence_matches, inherited_evidence_count=len(current['qualification_evidence']),
        original_package_dump_pin_overlap=len(overlap),
        no_root_seed_or_journal=untouched_seed_locations, parsed_sources=parsed,
        candidate_status=current['status'], candidate_digest=P.digest(P.OUT/'execution-seal.json'),
        free_ram_gib=P.free_gib(), full_input_byte_scan=False, science_imported=False)
    assert not old_source_changes and not new_source_changes
    assert frozen_matches == 12 and not overlap
    assert evidence_matches == len(current['qualification_evidence'])
    assert all(untouched_seed_locations.values())
    assert current['status'] == 'INCOMPLETE_NO_SEED'
    (P.OUT/'static-verification.json').write_text(json.dumps(result, indent=2)+'\n',
                                                encoding='utf-8', newline='\n')
    print(json.dumps(result), flush=True)


if __name__ == '__main__':
    main()
