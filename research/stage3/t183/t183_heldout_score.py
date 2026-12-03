r"""T183 step 4 (Claude, 3 Dec 2026): held-out measurement (centre only, shape fixed) and scoring with t183_score.
Refuses unless predictions.sha256 matches the files and is committed in git."""
import sys, json, hashlib, pathlib, subprocess, warnings
import pandas as pd
warnings.filterwarnings("ignore")
R = pathlib.Path("D:/second-sun"); Q = R / "data/t183_qlp_2026-12-03"
sys.path.insert(0, str(R / "research/stage3/t183")); import t183_timing as TT, t183_score as S
h = hashlib.sha256((Q / "predictions.csv").read_bytes() + (Q / "predictions.json").read_bytes()).hexdigest()
committed = subprocess.run(["git", "-C", str(R), "log", "--all", "-S", h, "--oneline"], capture_output=True, text=True).stdout.strip()
assert (Q / "predictions.sha256").read_text().strip() == h and committed, "prediction hash not matching or not committed"
p = pd.read_csv(Q / "predictions.csv"); full = json.load(open(Q / "predictions.json"))
man = pd.read_csv(Q / "manifest_heldout.csv")
trials, rows = [], []
for r in p.sort_values(["lane", "draw_rank"]).itertuples():
    out, why, meas = "unassessable", r.why, []
    if r.status == "predicted":
        files = man[(man.tic == r.tic) & ~man.file.str.startswith(("MISSING", "FAILED", "SEARCH"))].file.tolist()
        if not files:
            why = "no held-out file"
        else:
            try:
                t, f, s = TT.prep(files)
                meas = TT.measure(t, f, s, full[str(r.tic)])
                out, why = S.timing_trial(full[str(r.tic)], meas)
            except Exception as e:
                out, why = "fail", f"measure error {type(e).__name__}"
    trials.append((r.lane, out)); rows.append(dict(lane=r.lane, draw_rank=r.draw_rank, tic=r.tic, outcome=out, why=why, n_meas=len(meas)))
    print(r.lane, r.draw_rank, r.tic, out, why, flush=True)
o = pd.DataFrame(rows); o.to_csv(Q / "heldout_results.csv", index=False)
g2 = S.gate2(trials)
print(o.groupby("lane").outcome.value_counts().to_string()); print("GATE 2:", g2, "(needs", S.GATE2_NEED, "of", S.GATE2_N, ")")
