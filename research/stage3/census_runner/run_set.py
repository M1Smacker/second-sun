"""Run pinned Petrova 1.0 (T205 copy) on a prepared census set. Usage (cwd anywhere): python run_set.py <set> <workers>
Steps: own SPOC windows + G3 union table merged; Stage 1 audit; best-product table; search (PDCSAP/QLP, SAP twins, PDC check) exactly as r1_run.run_search. Claude, 14 Dec 2026."""
import os, sys, json, pickle, pathlib, subprocess, datetime
HERE = pathlib.Path(__file__).resolve().parent; PIN = HERE / os.environ.get("CENSUS_PIN", "pinned_p11")   # 9:59 pm: Census Petrova 1.1 (FIX 114) by default; CENSUS_PIN=pinned for 1.0
HASHF = HERE / ("PINNED-HASH.txt" if PIN.name == "pinned" else f"PINNED-HASH-{PIN.name}.txt"); ROOT = pathlib.Path(r"D:\second-sun"); PY = str(ROOT / ".venv/Scripts/python.exe")
name, n = sys.argv[1], int(sys.argv[2])
env = dict(os.environ, SS_SET=name, VESPER_OPTS=os.environ.get("CENSUS_OPTS", "c6,p1"), PYTHONPATH=str(PIN), OMP_NUM_THREADS="1", MKL_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", NUMEXPR_NUM_THREADS="1", NUMBA_NUM_THREADS="1", PYTHONUNBUFFERED="1")
cfg = {k: ROOT / v for k, v in json.load(open(HERE / "sets" / f"{name}.json")).items()}
def step(*a):
    print(">>", *a, flush=True); r = subprocess.run([PY, "-W", "ignore", *a], cwd=str(PIN), env=env)
    if r.returncode: sys.exit(f"step failed: {a}")
step("audit_all.py", "windows", str(n))
db = pickle.load(open(cfg["AUDIT"] / "spoc_windows.pkl", "rb")); un = pickle.load(open(ROOT / "data/g3/audit/spoc_windows.pkl", "rb"))
for k, v in un.items():
    db.setdefault(k, {}).update({t: w for t, w in v.items() if t not in db.get(k, {})})
pickle.dump(db, open(cfg["AUDIT"] / "spoc_windows.pkl", "wb")); print("windows table: own + G3 union,", len(db), "groups", flush=True)
step("audit_all.py", "run", str(n))
if subprocess.run([PY, "-W", "ignore", "audit_all_summary.py"], cwd=str(PIN), env=env).returncode: print("summary printout failed (report only, search continues)", flush=True)   # FIX 15 Dec: set with no TESS-SPOC crashed here
code = f"""
import sys, json, pathlib, datetime
sys.path.insert(0, r'{PIN}')
import dataset as DS, stage3 as S3, stage3_core as C, stage2_search as S2
stars = DS.TIC_LIST; dst = DS.RUNS / ('{name}_pinned_' + open(r'{HASHF}').read().strip()); dst.mkdir(parents=True, exist_ok=True)
(dst / 'settings.json').write_text(json.dumps(dict(set='{name}', pinned_hash=open(r'{HASHF}').read().strip(), frozen_petrova='bcd29c7aabb0', when=datetime.datetime.now().isoformat(timespec='seconds'), opts=__import__('os').environ.get('VESPER_OPTS', 'c6,p1')), indent=1))
S2.STARS = stars
S3.search(stars, dst, DS.NAME, {n}, C.GRID_V5); S3.search(stars, dst, DS.NAME + 'sap', {n}, C.GRID_V5, sap=True)
(dst / 'v7.json').write_text(json.dumps(S3.V7)); S3.pdc_pass(dst, stars, {n}); print('SEARCH DONE', dst, flush=True)
"""
r = subprocess.run([PY, "-W", "ignore", "-c", code], cwd=str(PIN), env=env); sys.exit(r.returncode)
