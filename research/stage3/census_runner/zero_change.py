"""T205 gate: the pinned copy (SS_SET=g3) must reproduce the stored frozen Petrova 1.0 dev run event-for-event on 3 seen G3 stars.
Run with cwd = the pinned folder, SS_SET=g3, VESPER_OPTS=c6,p1. Claude, 14 Dec 2026."""
import sys, json, pathlib, os
import pandas as pd
sys.path.insert(0, os.getcwd())
import stage3 as S3, stage3_core as C
ROOT = pathlib.Path(r"D:\second-sun"); REF = ROOT / "data" / "stage3_g3" / "r1dev_g3_seen_bcd29c7aabb0"
OUT = ROOT / "data" / "census_runner" / os.environ.get("ZC_OUT", "zero_change"); OUT.mkdir(parents=True, exist_ok=True)
r1 = pd.read_csv(ROOT / "targets" / "r1_targets.csv", comment="#"); seen = set(r1[(r1["list"] == "g3") & (r1.design_seen == 1)].tic.astype(int))
have = sorted({int(p.name.split("_")[0]) for p in (REF / "groups").glob("*.json")} & seen)
pick = have[:3]
tg = pd.read_csv(C.TARGETS, comment="#").drop_duplicates("tic"); st = tg[tg.tic.isin(pick)][["tic", "kic", "tmag", "morph"]]
sf = OUT / "stars.csv"; st.to_csv(sf, index=False)
if __name__ == "__main__":
    S3.search(sf, OUT, "g3", 3, C.GRID_V5)
    same = diff = 0
    for p in sorted((OUT / "groups").glob("*.json")):
        a, b = json.load(open(p)), json.load(open(REF / "groups" / p.name))
        if a == b:
            same += 1
        else:
            diff += 1; print("DIFFERS", p.name, [k for k in set(a) | set(b) if a.get(k) != b.get(k)][:8])
    print(f"stars {pick}; groups identical {same}, differ {diff}")
