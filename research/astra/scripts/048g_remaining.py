"""Sequential pre-seed qualification; halt on first failed child, never draw."""
import json
import os
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT/'data/astra/048g'
HERE = ROOT/'research/astra/scripts'
PY = r'D:\second-sun\.venv\Scripts\python.exe'


def main():
    stages = [('manifest-checks', 'manifest_checks'),
              ('plants-g3', 'qualification', 'plants', 'g3'),
              ('known', 'qualification', 'known'),
              ('mutations', 'checks'),
              ('input-guard', 'fixture_input_guard_checks'),
              ('amendments', 'fixture_amendment_checks'),
              ('synthetic', 'fixture_checks'),
              ('integration', 'fixture_integration_checks'),
              ('driver', 'fixture_driver_checks'),
              ('raw', 'qualification', 'raw'),
              ('full-g2', 'qualification', 'full_identity', 'g2'),
              ('full-g3', 'qualification', 'full_identity', 'g3'),
              ('sky', 'qualification', 'sky'),
              ('metrics', 'qualification', 'metrics')]
    receipt = dict(status='running', stages=[], seed_accessed=False)
    def save():
        (OUT/'remaining-stages.json').write_text(json.dumps(receipt, indent=2)+'\n', encoding='utf-8')
    save()
    env = dict(os.environ, NUMBA_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1',
               MKL_NUM_THREADS='1', OMP_NUM_THREADS='1')
    for label, suffix, *args in stages:
        check = subprocess.run([PY, '-I', '-B', str(HERE/'048g_source_check.py')],
                               cwd=ROOT, capture_output=True, env=env)
        source = json.loads((OUT/'source-check.json').read_text(encoding='utf-8'))
        if check.returncode or source['byte_mismatches']:
            raise RuntimeError('Source check failed before '+label)
        command = [PY, '-I', '-B', str(HERE/f'048g_{suffix}.py'), *args]
        started = time.monotonic()
        with (OUT/f'{label}.stdout.log').open('wb') as stdout, (OUT/f'{label}.stderr.log').open('wb') as stderr:
            code = subprocess.run(command, cwd=ROOT, env=env, stdout=stdout, stderr=stderr).returncode
        receipt['stages'].append(dict(label=label, command=command, exit_code=code,
                                      seconds=time.monotonic()-started))
        receipt['status'] = 'failed' if code else 'running'
        save()
        if code:
            print(json.dumps(dict(status='stopped', stage=label, exit_code=code)), flush=True)
            return code
    receipt['status'] = 'complete'
    save()
    print(json.dumps(dict(status='complete', stages=len(stages))), flush=True)
    return 0


if __name__ == '__main__':
    sys.exit(main())
