r"""T183 post-verdict DIAGNOSIS only (Claude, 3 Dec 2026, after the gate-2 FAIL; changes no outcome): for each scored star,
how many predicted primary and secondary eclipses fell inside held-out data at all (any cadence within W14/2)."""
import sys, json, pathlib, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
R = pathlib.Path("D:/second-sun"); Q = R / "data/t183_qlp_2026-12-03"
sys.path.insert(0, str(R / "research/stage3/t183")); import t183_timing as TT
o = pd.read_csv(Q / "heldout_results.csv"); p = pd.read_csv(Q / "predictions.csv").set_index("tic"); full = json.load(open(Q / "predictions.json"))
man = pd.read_csv(Q / "manifest_heldout.csv")
for r in o.itertuples():
    if str(r.tic) not in full: continue
    files = man[(man.tic == r.tic) & ~man.file.str.startswith(("MISSING", "FAILED", "SEARCH"))].file.tolist()
    if not files: continue
    t, f, s = TT.prep(files); pr = full[str(r.tic)]; P = pr["P"]; cnt = {}
    for lab, t0, sh in (("pri", pr["t_pri"], pr["shape_pri"]), ("sec", pr["t_sec"], pr["shape_sec"])):
        cs = [t0 + n * P for n in range(int(np.floor((t.min() - t0) / P)), int(np.ceil((t.max() - t0) / P)) + 1)]
        cnt[lab] = sum(np.any(np.abs(t - c) < sh["w14"] / 2) for c in cs)
    print(r.lane, r.draw_rank, r.tic, r.outcome, f"P {P:.2f} d", f"span {t.max() - t.min():.1f} d", "in data pri", cnt["pri"], "sec", cnt["sec"], "| measured", r.n_meas)
