"""FIX 124 step 2 NULL: same count at the event time shifted by +-2.0 d (ordinary moments of the same sector and camera), which is the rate at which a planted transit would be hit by chance.
ORIGINAL DOC: FIX 124 step 2 (Claude, 14 Dec 2026): for each tier-1 event (recovered light, PDCSAP half) of the stored Petrova 1.0 dev runs of the SEEN stars, count OTHER seen stars
on the same sector and camera whose best-product light moves the SAME way as the event at that time (dip for a real event, bump for an upside-down event: arm-symmetric),
by at least 3 sigma in a box of the event's length. Fence B: other stars are SEEN stars only (r1_targets design_seen == 1); G1 never touched.
Run: SS_SET=g2|g3 VESPER_OPTS=c6,p1, cwd pipeline. Output data/fix124/shared_<set>.csv."""
import os, sys; sys.path.insert(0, os.getcwd())
import pathlib, numpy as np, pandas as pd
import stage3_core as C, stage3_report as R, detect_v2 as D
ROOT = pathlib.Path(r"D:\second-sun"); OUT = ROOT / "data" / "fix124"; OUT.mkdir(exist_ok=True)
S = C.DS.NAME; T1 = ["1A", "1L", "1B"]
run = {"g2": "r1dev_g2_seen_bcd29c7aabb0", "g3": "r1dev_g3_seen_bcd29c7aabb0"}[S]
r1 = pd.read_csv(ROOT / "targets/r1_targets.csv", comment="#"); seen = set(r1[(r1["list"] == S) & (r1.design_seen == 1)].tic.astype(int))
ev, _ = R.load(str(C.DS.RUNS / run / "groups"))
E = ev[ev.primary].copy(); E = E[E.recovered.fillna(False).astype(bool) & E.tier.isin(T1)]
E = pd.concat([R.pdc_half(E[E.kind == "real"]), R.pdc_half(E[E.kind == "flip"])])
best = pd.read_csv(C.DS.BEST); best = best[best.tic.isin(seen)]
cache = {}
def light(tic, sec, file):
    k = (tic, sec)
    if k not in cache:
        try:
            t, f = D.load(str(C.DS.DATA / str(tic) / file))[:2]
            ok = np.isfinite(t) & np.isfinite(f); cache[k] = (t[ok], f[ok] / np.nanmedian(f[ok]))
        except Exception as e:
            cache[k] = None; print("LOAD FAIL", tic, sec, repr(e)[:80], flush=True)
    return cache[k]
rows, fails = [], 0
for SH, e in [(sh, x) for sh in (-2.0, 2.0) for x in E.itertuples()]:
    oth = best[(best.sector == e.sector) & (best.camera == e.camera) & (best.tic != e.tic)]
    n = same = 0; hw = e.dur_h / 48
    for o in oth.itertuples():
        L = light(int(o.tic), int(o.sector), o.file)
        if L is None:
            fails += 1; continue
        t, f = L; cc = e.center + SH; ib = np.abs(t - cc) < hw; ob = (np.abs(t - cc) > 2 * hw) & (np.abs(t - cc) < 1.0)
        if ib.sum() < 3 or ob.sum() < 20:
            continue
        z = (np.median(f[ob]) - f[ib].mean()) / (np.std(f[ob]) / np.sqrt(ib.sum()))
        n += 1; same += int(z >= 3)
    rows.append(dict(set=S, shift=SH, kind=e.kind, tic=int(e.tic), sector=int(e.sector), camera=int(e.camera), snr=e.snr, others=n, same_way=same))
d = pd.DataFrame(rows); d.to_csv(OUT / f"shared_null_{S}.csv", index=False)
print(S, "events", len(d), "load fails", fails)
for k, g in d.groupby("kind"):
    fr = g.same_way / g.others.clip(lower=1)
    print(f"  {k}: n {len(g)}, median others {g.others.median():.0f}, median same-way {g.same_way.median():.0f}, events with >=3 same-way {int((g.same_way>=3).sum())}, with >=10% of others {int((fr>=0.1).sum())}")
