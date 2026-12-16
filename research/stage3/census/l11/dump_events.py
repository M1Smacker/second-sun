"""Lesson L11 test, step 1 (Claude, 16 Dec 2026): dump primary events of BOTH kinds for one Census set (run with cwd pinned_p11, SS_SET set),
so the shared-time flag can be recomputed across the whole hunt, not one batch. Output: data/census/l11/ev_<set>.csv (private: star ids)."""
import os, sys, glob, pathlib
sys.path.insert(0, os.getcwd()); import dataset as DS, stage3_report as R
run = sorted(glob.glob(str(DS.RUNS / f"{DS.NAME}_pinned_*")))[-1]; ev, _ = R.load(run + "/groups")
E = ev[ev.primary][["tic", "sector", "camera", "center", "kind", "tier", "snr", "depth_ppm", "product"]]
out = pathlib.Path("D:/second-sun/data/census/l11"); out.mkdir(parents=True, exist_ok=True); E.to_csv(out / f"ev_{DS.NAME}.csv", index=False); print(DS.NAME, len(E))
