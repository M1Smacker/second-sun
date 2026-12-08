"""Choosing-manifest closure regression using the actual read audit hook."""
import importlib
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
Q = importlib.import_module('048j_qualification')
U = Q.U


def child(campaign, include):
    Q.install()
    run = importlib.import_module('048jq_run')
    seal = U.read(U.OUT/'execution-seal.json')
    key = f'data/astra/033/records/choosing-{campaign}.json'
    if not include:
        del seal['sha256'][key]
    run.read_guard(seal)
    (U.ROOT/key).read_bytes()


def main():
    rows = {}
    for campaign in ('g2', 'g3'):
        for label in ('missing', 'sealed'):
            result = subprocess.run([sys.executable, '-I', '-B', __file__, campaign, label],
                                    cwd=U.ROOT, capture_output=True)
            (U.OUT/f'manifest-{campaign}-{label}.stderr.log').write_bytes(result.stderr)
            assert result.returncode == 0 if label == 'sealed' else result.returncode != 0
            if label == 'missing':
                assert b'Unsealed project read refused' in result.stderr
        rows[campaign] = dict(missing_input_refused=True, sealed_input_allowed=True)
    U.save('choosing-manifest-checks.json', dict(status='passed', campaigns=rows,
                                               seed_accessed=False))
    print(json.dumps(dict(status='passed', campaigns=2, red_green_pairs=2)))


if __name__ == '__main__':
    if len(sys.argv) == 3:
        child(sys.argv[1], sys.argv[2] == 'sealed')
    else:
        main()
