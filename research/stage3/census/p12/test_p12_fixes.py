"""Red/green tests for Petrova 1.2 = 1.1 + FIX 134, 135, 136, 138 (Claude, 17 Dec 2026, 12:15 am; patches from Donnie free-32, unapplied diffs
in D:/second-sun-donnie/work/post062-dice). Each test must FAIL on pinned_p11 and PASS on pinned_p12. Usage: test_p12_fixes.py"""
import sys, importlib.util, types, numpy as np
ROOT = "D:/second-sun/research/stage3/census_runner/"
def mod(ver, name):
    sys.path.insert(0, ROOT + ver); spec = importlib.util.spec_from_file_location(f"{name}_{ver}", ROOT + f"{ver}/{name}.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); sys.path.pop(0); return m
def t134(M):   # catalogue secondary at phase 0.3, width missing: mask must sit at 0.3, not 0.5
    t = np.arange(0, 20, 0.01); c = dict(P=10.0, T0=0.0, eT0=np.nan, eP=np.nan, wp=0.2, ws=np.nan, phs=0.3)
    ins, _ = M.windows(t, c); at = lambda x: bool(ins[np.argmin(abs(t - x))])
    return at(3.0) and at(13.0) and at(5.0) and not at(7.0)   # 134b: true secondary 0.3 masked, 0.5 kept masked
def t135(M):   # two dips 0.1 d apart straddling a cycle boundary are NOT a recurrence; a true repeat one period apart still is
    t = np.arange(0, 20, 0.01); f = np.ones_like(t); keep = np.ones_like(t, bool)
    M.find_runs = lambda *a: [(-1, 4.95, 0.05, 6.0), (-1, 5.05, 0.05, 6.0)]
    near_boundary = M.complement(t, f, keep, None, 10.0).sum()
    M.find_runs = lambda *a: [(-1, 3.0, 0.05, 6.0), (-1, 13.0, 0.05, 6.0)]
    true_repeat = M.complement(t, f, keep, None, 10.0).sum()
    return near_boundary == 0 and true_repeat > 0
def t136(M):   # zero-noise (flat) light: no runs can be judged significant
    t = np.arange(0, 20, 2 / 1440); f = np.ones_like(t)
    for c in (4.0, 9.0, 14.0): f[np.abs(t - c) < 0.06] -= 0.001
    try: r = M.find_runs(t, f, np.ones_like(t, bool), 0.2)
    except Exception: return False
    return len(r) == 0
def t138(M):   # empty product: good_windows returns an empty list instead of crashing
    M.lk = types.SimpleNamespace(read=lambda *a, **k: types.SimpleNamespace(time=types.SimpleNamespace(value=np.array([np.nan, np.nan]))))
    try: return M.good_windows("none.fits") == []
    except Exception: return False
ok = True
for name, fn, m in (("FIX 134 secondary phase", t134, "petrova_mask"), ("FIX 135 cycle separation", t135, "petrova_mask"),
                    ("FIX 136 zero noise", t136, "petrova_mask"), ("FIX 138 empty windows", t138, "detect_v2")):
    a, b = fn(mod("pinned_p11", m)), fn(mod("pinned_p12", m)); ok &= (not a) and b
    print(f"{name}: Petrova 1.1 {'PASS' if a else 'FAIL'} | 1.2 {'PASS' if b else 'FAIL'} | {'red/green OK' if (not a and b) else 'PROBLEM'}")
print("ALL RED/GREEN OK" if ok else "SOME TEST DID NOT BEHAVE")
