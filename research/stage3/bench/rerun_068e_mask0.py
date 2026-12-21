"""Rerun of keeper bench 068e, +10 arm only, with the setting the saved 1.8 arm used (ASTRA_059_CLOCK_MASK=0). Claude, 22 Dec 2026;
Ahmed's yes 1:25 am (D1). The locked engine and package are used unchanged; output goes to a NEW folder data/astra/068e/challenger_mask0,
nothing old is overwritten. Generation only: scoring is a separate step after the full match check (rerun_068e_parity.py)."""
import os, sys, json, shutil, hashlib, subprocess, time, ctypes
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
R = Path(r'D:\second-sun-astra'); E = R/'research/astra/scripts/068ch_engine'; O = R/'data/astra/068e'; N = O/'challenger_mask0'
PY = r'D:\second-sun\.venv\Scripts\python.exe'
if not N.exists():
    N.mkdir(); shutil.copyfile(O/'challenger/chosen.json', N/'chosen.json'); shutil.copytree(O/'challenger/records', N/'records')
    p = O/'challenger/part0-probe.txt'; p.exists() and shutil.copyfile(p, N/p.name)
(N/'scored').mkdir(exist_ok=True)
for c in ('g2', 'g3'):          # the engine wants its output folders made beforehand (068e_build.py does the same)
    for r in json.loads((N/f'records/T156_new-{c}.json').read_text(encoding='utf-8')):
        for sign in ('1', '-1'):
            for kind in ('groups', 'groups_sap'): (N/f'generated-B-{c}/T156_new/trial-{r["trial"]}'/sign/kind).mkdir(parents=True, exist_ok=True)
old = json.loads((O/'run-source-hashes.json').read_text(encoding='utf-8'))
bad = [k for k, v in old.items() if hashlib.sha256((E.parent/k).read_bytes()).hexdigest() != v]; assert not bad, bad
def free():
    class M(ctypes.Structure): _fields_ = [('n', ctypes.c_uint32), ('l', ctypes.c_uint32)] + [(k, ctypes.c_uint64) for k in 'abcdefg']
    m = M(); m.n = ctypes.sizeof(m); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); return m.b / 2**30
def call(j):
    c, s = j
    while free() < 3.6: time.sleep(60)
    env = os.environ | dict(KEEPER_ARM='challenger_mask0', ASTRA_059_CLOCK_MASK='0', NUMBA_NUM_THREADS='2', OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', MKL_NUM_THREADS='1')
    env.pop('ASTRA_059_CLOCKS', None)
    with (N/f'generate-{c}-{s}.log').open('w', encoding='utf-8') as f:
        code = subprocess.run([PY, '-I', '-B', str(E/'033_planet_generate.py'), c, str(s), '3', 'T156_new', 'B'], env=env, cwd=R, stdout=f, stderr=subprocess.STDOUT, creationflags=0x4000).returncode
    print(c, s, 'exit', code, time.strftime('%I:%M %p'), flush=True); return code
with ThreadPoolExecutor(2) as ex: codes = list(ex.map(call, [(c, s) for s in range(3) for c in ('g2', 'g3')]))
print('GENERATION', 'DONE' if not any(codes) else 'FAILED', codes); sys.exit(any(codes))
