"""COMBINED package (Petrova 1.1 candidate, Claude 14 Dec 2026): union of v1 clock-builder windows and T197 V5 secondary windows (catalogue clock), added to Petrova 1.0 windows. Usage: python score_combo.py clocks_all_v1.csv data/t197/secondary.csv
Score clock-builder windows (added to Petrova 1.0 windows, never replacing them) on the saved T156 and planets bench.
Copied from research/stage3/t197/score_t197.py; only the window rule and the input change. Original doc:
Score T197 on the saved T156 bench (event-level emulation). Claude, 13 Dec 2026.
A new window removes cadences. To first order, a planted dip or a background alarm whose centre falls in a NEW window
(not already inside a Petrova 1.0 window) is lost; everything else is unchanged. This ignores second-order changes
(flattening and repeat-lane shifts after more cadences are cut), so it is an estimate; a raw-light rerun is needed
before a freeze. Inputs: data/t197/secondary.csv, Codex 033 saved baseline (T156 trials and planets-bench background).
Usage: python score_t197.py [secondary.csv]"""
import sys, json, pathlib
import numpy as np, pandas as pd
ROOT = pathlib.Path(r"D:\second-sun")
sys.path.insert(0, str(ROOT / "pipeline")); sys.path.insert(0, str(pathlib.Path(__file__).parent))
import petrova_mask as PM
sys.path.insert(0, str(ROOT / 'research/stage3/t197')); import secfind as S
sec = pd.read_csv(sys.argv[2]); SEC = {(r.list, int(r.tic)): dict(found=bool(r.found), phs=r.phs, ws=r.ws) for r in sec.itertuples() if r.found}

A = ROOT / "data" / "astra" / "033"
clk = pd.read_csv(sys.argv[1] if len(sys.argv) > 1 else ROOT / "data" / "clocks" / "clocks_all.csv")
cats = {c: PM.load_catalogue(c, ROOT / "targets" / "r1_targets.csv") for c in ("g2", "g3")}
found = {}
for r in clk.itertuples():
    if r.status == "OK":
        found[(r.list, int(r.tic))] = dict(P=r.P, T0=r.T0, eT0=r.eT0, eP=r.eP, wp=r.wp, ws=r.ws, phs=r.phs)


def lost(campaign, tic, times):
    key = (campaign, int(tic))
    if int(tic) not in cats[campaign] or (key not in found and key not in SEC):
        return np.zeros(len(times), bool)
    t = np.asarray(times, float); c = cats[campaign][int(tic)]
    old, _ = PM.windows(t, c)
    new = np.zeros(len(t), bool)
    if key in found:
        new |= PM.windows(t, found[key])[0]
    if key in SEC:
        new |= S.extra_windows(t, c, SEC[key])
    return new & ~old


out = {}
rows_all, alarms = [], []
for camp in ("g2", "g3"):
    base = json.load(open(A / f"baseline-T156-{camp}-V0.json"))
    rec = {r["trial"]: r for r in json.load(open(A / "records" / f"T156_old-{camp}.json"))}
    miss = 0
    for r in base["rows"]:
        d = rec.get(r["trial"])
        if d is None or d["star"] != r["star"]:
            miss += 1; continue
        gone = bool(lost(camp, r["star"], [d["time"]])[0])
        rows_all.append(dict(camp=camp, bin=r["bin"], real=r["real"][0], flip=r["flip"][0], gone=gone, star=r["star"]))
    out[f"{camp}_trial_id_mismatch"] = miss
    bg = json.load(open(A / f"baseline-planets-{camp}-V0.json"))["background"]
    for e in bg:
        if e["options"][0]:
            alarms.append(dict(camp=camp, kind=e["kind"], tic=e["tic"], gone=bool(lost(camp, e["tic"], [e["center"]])[0])))

R = pd.DataFrame(rows_all); B = pd.DataFrame(alarms)
def rate(df, col):
    return 20 * sum(df[df.bin == b][col].mean() for b in range(5))
R["real_new"] = R.real & ~R.gone; R["flip_new"] = R.flip & ~R.gone
out.update(
    trials=len(R), plants_in_new_windows=int(R.gone.sum()), caught_plants_lost=int((R.real & R.gone).sum()),
    R_baseline=round(rate(R, "real"), 2), R_t197=round(rate(R, "real_new"), 2),
    flip_caught_baseline=int(R.flip.sum()), flip_caught_t197=int(R.flip_new.sum()),
    bg_real_baseline=int((B.kind == "real").sum()), bg_real_t197=int(((B.kind == "real") & ~B.gone).sum()),
    bg_flip_baseline=int((B.kind == "flip").sum()), bg_flip_t197=int(((B.kind == "flip") & ~B.gone).sum()),
    stars_with_new_window=len(found),
    stars_losing_alarms=int(B[B.gone].tic.nunique()) if len(B) else 0)

# planets bench (official P): a planet is caught if any of its observed transits reached tier 1; which one is not saved,
# so report bounds: lower = lost if ANY observed transit is in a new window, upper = lost only if ALL are.
P_rows = []
for camp in ("g2", "g3"):
    base = json.load(open(A / f"baseline-planets-{camp}-V0.json"))["rows"]
    rec = {r["trial"]: r for r in json.load(open(A / "records" / f"choosing-{camp}.json"))}
    for r in base:
        d = rec[r["trial"]]; assert d["star"] == r["star"]
        g = lost(camp, r["star"], [o[0] for o in d["observed"]]) if d["observed"] else np.zeros(0, bool)
        P_rows.append(dict(bin=r["bin"], real=r["real"][0], any_gone=bool(g.any()), all_gone=bool(len(g) and g.all()), frac=float(g.mean()) if len(g) else 0.0))
PR = pd.DataFrame(P_rows)
PR["low"] = PR.real & ~PR.any_gone; PR["high"] = PR.real & ~PR.all_gone
PR["mid"] = PR.real * (1 - PR.frac)      # expected value if the detected transit is any one of the observed ones at random
out.update(P_trials=len(PR), P_baseline=round(rate(PR, "real"), 2), P_t197_worst=round(rate(PR, "low"), 2), P_t197_best=round(rate(PR, "high"), 2), P_t197_expected=round(rate(PR, "mid"), 2), P_caught_with_any_transit_masked=int((PR.real & PR.any_gone).sum()))
print(json.dumps(out, indent=1))
(ROOT / "data" / "clocks" / "score_combo.json").write_text(json.dumps(out, indent=1))
