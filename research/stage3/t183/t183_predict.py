r"""T183 step 2 (Claude, 3 Dec 2026): training fits for timing15 per lane -> sealed predictions. Training files only.
Writes data/t183_qlp_2026-12-03/predictions.csv (+ .json with shapes) and predictions.sha256; commit the sha BEFORE heldout fetch."""
import sys, json, hashlib, pathlib, warnings
import pandas as pd
warnings.filterwarnings("ignore")
R = pathlib.Path("D:/second-sun"); Q = R / "data/t183_qlp_2026-12-03"
sys.path.insert(0, str(R / "research/stage3/t183")); import t183_timing as TT
d = pd.read_csv(R / "data/t183_amend2_2026-12-03/draw_120.csv"); d = d[d.timing15].sort_values(["lane", "draw_rank"])
man = pd.read_csv(Q / "manifest_train.csv"); man = man[~man.file.str.startswith(("MISSING", "FAILED", "SEARCH"))]
rows, full = [], {}
for r in d.itertuples():
    files = man[man.tic == r.tic].file.tolist()
    base = dict(lane=r.lane, draw_rank=r.draw_rank, tic=r.tic, P_cat=r.pbin, n_train_files=len(files))
    if len(files) == 0:
        rows.append({**base, "status": "unassessable", "why": "no training file"}); continue
    try:
        t, f, s = TT.prep(files)
        pred, why = TT.train(t, f, s, r.pbin)
    except Exception as e:
        pred, why = None, f"fit error {type(e).__name__}: {e}"
    if pred is None:
        rows.append({**base, "status": "unassessable", "why": why})
    else:
        rows.append({**base, "status": "predicted", "why": "", **{k: pred[k] for k in ("P", "t_pri", "t_sec", "w14_h", "n_train_ecl", "t_train_end")}})
        full[str(r.tic)] = pred
    print(r.lane, r.draw_rank, r.tic, rows[-1]["status"], rows[-1]["why"], flush=True)
p = pd.DataFrame(rows); p.to_csv(Q / "predictions.csv", index=False)
json.dump(full, open(Q / "predictions.json", "w"), indent=1)
h = hashlib.sha256((Q / "predictions.csv").read_bytes() + (Q / "predictions.json").read_bytes()).hexdigest()
(Q / "predictions.sha256").write_text(h + "\n")
print(p.groupby("lane").status.value_counts().to_string()); print("sha256", h)
