r"""How many of the 'possibly ready' Census stars have 2-minute light? (Claude, 30 Nov 2026, 2:26 am)

Uses the local TESS 2-minute target lists (data/census_targets_2m) and our union table. Reads only, writes nothing.
Check that can fail: the 24 Nov count (94 of the 582 stars with a 2-minute sector from 27 on) must come out again.
Run: .venv\Scripts\python.exe -I -B research\stage3\census_union\coverage_2min.py
"""
import pathlib, re, sys
import pandas as pd

D = pathlib.Path(r"D:\second-sun\data")
secs = {}
for f in sorted((D / "census_targets_2m").glob("all_targets_S*_v1.csv")):
    n = int(re.search(r"S(\d+)", f.name).group(1))
    for t in pd.read_csv(f, comment="#").iloc[:, 0].astype("int64"):
        secs.setdefault(int(t), set()).add(n)
have = sorted({n for v in secs.values() for n in v})
print("target lists on disk: sectors", have[0], "to", have[-1], "| how many:", len(have),
      "| not on disk in that range:", sorted(set(range(have[0], have[-1] + 1)) - set(have)))
u = pd.read_csv(D / "census_union" / "eb_union.csv")
b = u[u.searched.isna() & (u.p_bin_d > 5) & u.has_ephemeris & u.has_width & (u.tmag <= 13.5)].copy()
b["any2"] = b.tic.map(lambda t: bool(secs.get(int(t))))
b["late2"] = b.tic.map(lambda t: any(n >= 27 for n in secs.get(int(t), ())))
print("bright, unsearched, P over 5 d, time and width:", len(b), "| 2-minute sector from 27 on:", int(b.late2.sum()))
print(b.groupby("source")[["any2", "late2"]].agg(["sum", "count"]).to_string())
t3 = b[b.source == "ttc_t3"]
print("the", len(t3), "TTC table 3 stars: in any listed 2-minute sector", int(t3.any2.sum()), "| in one from 27 on", int(t3.late2.sum()))
if len(b) != 582 or int(b.late2.sum()) != 94:
    sys.exit("check failed: the 24 Nov counts (582 stars, 94 with 2-minute light from sector 27 on) do not come out again")
