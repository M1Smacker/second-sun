"""Silent-skip audit (Claude, 14 Dec 2026): how often does the research loader (run_t197.load, used by run_all, fresh_run, run_t197, etv_fakes) raise or return nothing on the design stars' picked files?"""
import sys, pathlib, collections
import numpy as np
ROOT = pathlib.Path(r"D:\second-sun"); sys.path[:0] = [str(ROOT / "research/stage3/t197"), str(ROOT / "research/stage3/clocks"), str(ROOT / "pipeline")]
import run_design as R
n = 0; kinds = collections.Counter(); ex = {}
for r in R.stars().itertuples():
    files = R.L.pick_files(ROOT / "data" / r.list / str(int(r.tic)))
    for s in files:
        n += 1
        try:
            t, f = R.L.load(files[s][1], files[s][0])
            k = "None" if t is None else ("<100 points" if len(t) < 100 else "ok")
        except Exception as e:
            k = "EXC " + type(e).__name__; ex.setdefault(k, (int(r.tic), s, repr(e)[:120]))
        kinds[k] += 1
print("picked star-sector files", n)
for k, v in kinds.most_common():
    print(f"  {k}: {v} ({100*v/n:.2f}%)", ex.get(k, ""))
