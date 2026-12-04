"""Metadata-only availability check. Never opens keys, events or light.

This is NOT a seal/answer-commit verifier. It must refuse when inputs are absent.
Writes only data/astra/046/preflight.json in the authorized physical directory.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = Path('D:/second-sun/data/astra/046')


def main():
    assert ROOT == Path('D:/second-sun-astra4')
    assert OUT.is_dir()
    checks = {
        'shared_data_link': (ROOT/'data').is_symlink() or (ROOT/'data').is_junction(),
        't174_key_available': (ROOT/'data/t174/key.json').is_file(),
        't174_training_available': (ROOT/'data/t174').is_dir(),
        'raw_g2_available': (ROOT/'data/g2').is_dir(),
        'raw_g3_available': (ROOT/'data/g3').is_dir(),
        'bench_metadata_available': (ROOT/'data/astra/044b/visits.json').is_file(),
    }
    result = dict(checks=checks, ready=all(checks.values()),
                  status='PREPARATION ONLY; no draw or scoring authorized by this check')
    (OUT/'preflight.json').write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')
    for name, ok in checks.items():
        print(('yes' if ok else 'NO')+' | '+name)
    print('READY: '+('yes' if result['ready'] else 'NO'))
    return 0 if result['ready'] else 2


if __name__ == '__main__':
    raise SystemExit(main())
