"""Mutation check of clockbuild1.py (Claude, 14 Dec 2026): each mutant must turn test_clockbuild1.py red."""
import pathlib, subprocess, shutil, sys, tempfile
HERE = pathlib.Path(__file__).resolve().parent.parent
src = (HERE / "clockbuild1.py").read_text(encoding="utf-8")
M = {
 "CONTROL: unchanged (must SURVIVE)": ("def build(t, f, prior):", "def build(t, f, prior):"),
 "no local clock (nonlinear never true)": ("    if nonlinear:\n", "    if False:\n"),
 "no joint fallback": ('    if b["status"] == "REFUSE" and b["reason"].startswith("only")', '    if False and b["status"] == "REFUSE" and b["reason"].startswith("only")'),
 "last year = all years": ("    return t >= (t[gaps[-1] + 1] if len(gaps) else t.min())", "    return t >= t.min()"),
 "joint RMS gate off": ("    if rms > C.MAX_RMS_FRAC * wp:", "    if False:"),
 "joint eT0/eP x0": ("eT0=float(np.sqrt(cov[0, 0]) * scale), eP=float(np.sqrt(cov[1, 1]) * scale)", "eT0=0.0, eP=0.0"),
 "joint secondary offset ignored": ("    T0, P, S = cov @ (A.T @ (w * T))", "    T0, P, S = cov @ (A.T @ (w * T)); S = 0.5 * P"),
 "joint period off by 1e-4": ("    T0, P, S = cov @ (A.T @ (w * T))", "    T0, P, S = cov @ (A.T @ (w * T)); P = P * (1 + 1e-4)"),
}
for name, (a, b) in M.items():
    assert src.count(a) == 1 or a == b, name
    d = pathlib.Path(tempfile.mkdtemp())
    for f in HERE.glob("*.py"): shutil.copy2(f, d / f.name)
    (d / "clockbuild1.py").write_text(src.replace(a, b), encoding="utf-8")
    import os; env = {**os.environ, "PYTHONPATH": str(HERE.parent / "t197")}
    r = subprocess.run([sys.executable, "test_clockbuild1.py"], cwd=d, capture_output=True, text=True, env=env)
    out = (r.stdout + r.stderr)
    red = r.returncode != 0 or "FAIL" in out
    print(f"{'KILLED' if red else 'SURVIVED':9s} {name}")
    shutil.rmtree(d, ignore_errors=True)
