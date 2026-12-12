"""Out-of-sample check of the T197 finder on G1 (closed and vetted). Claude, 13 Dec 2026.
Counts G1 events (all tiers, both arms, saved Petrova 1.0 run) inside the finder's NEW windows, and which of the 16
vetted tier-1 events (G1-VET-2026-12-10.md) would have been masked. A useful mask removes real-arm events (binary light)
far more than upside-down ones, and masks the two vetted secondary leaks (#1, #13) without masking anything that was not
a binary eclipse. Usage: python score_g1.py data/t197/secondary_g1.csv"""
import sys, json, glob, pathlib
import numpy as np, pandas as pd
ROOT = pathlib.Path(r"D:\second-sun")
sys.path.insert(0, str(ROOT / "pipeline")); sys.path.insert(0, str(pathlib.Path(__file__).parent))
import petrova_mask as PM
import secfind as S

sec = pd.read_csv(sys.argv[1])
cat = PM.load_catalogue("g1", ROOT / "targets" / "r1_targets.csv")
found = {int(r.tic): dict(found=True, phs=r.phs, ws=r.ws) for r in sec.itertuples() if str(r.found) == "True"}


def new_win(tic, times):
    if tic not in found or tic not in cat:
        return np.zeros(len(times), bool)
    t = np.asarray(times, float); old, _ = PM.windows(t, cat[tic])
    return S.extra_windows(t, cat[tic], found[tic]) & ~old


ev = []
for p in glob.glob(str(ROOT / "data/stage3/r1_g1_unseen_bcd29c7aabb0/groups/*.json")):
    x = json.load(open(p))
    for e in x["events"]:
        ev.append(dict(kind=e["kind"], tic=int(e["tic"]), center=float(e["center"]), tier=str(e.get("tier")), snr=e.get("snr")))
E = pd.DataFrame(ev)
E["masked"] = [bool(new_win(r.tic, [r.center])[0]) for r in E.itertuples()]
out = dict(stars=len(sec), found=len(found), events=len(E))
for k in ("real", "flip"):
    g = E[E.kind == k]
    out[k] = dict(all=len(g), masked=int(g.masked.sum()), tier1=int((g.tier.str.startswith("1")).sum()),
                  tier1_masked=int((g.masked & g.tier.str.startswith("1")).sum()))
L = pd.read_csv(ROOT / "data/g1_leads/g1_petrova_leads_PRIVATE.csv")
out["vetted16"] = [dict(i=i, tic=int(r.tic), sector=int(r.sector), masked=bool(new_win(int(r.tic), [r.center])[0])) for i, r in enumerate(L.itertuples())]
print(json.dumps(out, indent=1))
(ROOT / "data/t197" / ("g1-" + pathlib.Path(sys.argv[1]).stem + ".json")).write_text(json.dumps(out, indent=1))
