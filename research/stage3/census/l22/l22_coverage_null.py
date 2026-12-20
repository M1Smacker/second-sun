"""Does the L22 significance (_light_at_phase, frozen 1.6/1.7) stay calibrated when the predicted windows have uneven coverage? (Claude, 20 Dec 2026,
after Codex 065 A1 found this flaw in L25.) Invented white noise, no dip anywhere; E0 = 0, P = 10, event at T = 1.5 (so windows at 11.5, 21.5, ...).
Cases: every window full (2-min cadence over +-1.6 h), and half the windows cut to 3 cadences. A calibrated null has z spread near 1."""
import ast, sys, numpy as np
SRC = sys.argv[1] if len(sys.argv) > 1 else r"D:\second-sun\research\stage3\census_runner\pinned_p16\stage2_search.py"
tree = ast.parse(open(SRC, encoding="utf-8").read()); ns = dict(np=np)
exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "_light_at_phase"], type_ignores=[]), SRC, "exec"), ns)
f = ns["_light_at_phase"]
def light(rng, sparse):
    t = [np.arange(30, 40, 2 / 1440)]                              # a quiet stretch for the noise estimate
    for k, c in enumerate(np.arange(11.5, 101.5, 10)):
        n = 3 if (sparse and k % 2) else 230
        t.append(c + np.linspace(-0.065, 0.065, n))
    t = np.concatenate(t); return t, 1 + rng.normal(0, 1e-3, len(t))
out = {}
for sparse in (False, True):
    z = []
    for s in range(400):
        t, y = light(np.random.default_rng(s), sparse); z.append(f(t, y, 10.0, 0.0, 1.5, 4.0)[1])
    z = np.array(z); out[sparse] = (float(np.std(z, ddof=1)), int((z >= 3).sum()))
    print(f"{'half windows sparse' if sparse else 'all windows full'}: null z spread {out[sparse][0]:.2f}, z >= 3 in {out[sparse][1]} of 400")
