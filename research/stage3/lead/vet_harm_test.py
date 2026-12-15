"""Harm test for the own-phase eclipse vet (Claude, 15 Dec 2026, 3:12 pm). The vet removes a tier-1 event when the star's OTHER light (> 1 d away), folded at the
light-measured binary period (periodcheck.measure, as lead_check does), dips >= 1,000 ppm over >= 5 points within +-0.4 x 4 h of the event phase.
Harm = chance that a REAL transit at a random time on a binary is removed. Measured: 60 random times per star on seen dev stars (re-hunt sets, real light),
transit-free by construction (random times; a real eclipse at that time counts as a correct removal only if the time sits on an eclipse, so we also report
the share of random times that land inside an eclipse of the star, which is the floor any eclipse vet must pay). Usage: vet_harm_test.py <n_stars>"""
import sys, glob, pathlib, numpy as np, pandas as pd
sys.path[:0] = ['research/stage3/t201', 'research/stage3/t197', 'research/stage3/clocks', 'research/stage3/census']
import seed2 as S, periodcheck as PC
rng = np.random.default_rng(15122026); dirs = sorted(glob.glob("data/rehunt/r*/lc/*"))
rng.shuffle(dirs); out = []
for d in dirs[: int(sys.argv[1])]:
    try:
        t, f = map(np.asarray, S.train(pathlib.Path(d), heldout=-1)); m = PC.measure(t, f)
    except Exception: continue
    if not m.get("ok") or len(t) < 500: continue
    P = m["P"]; base = np.nanmedian(f); w = 0.4 * 4 / 24 / P; veto = inecl = 0; n = 0
    ph_all = (t / P) % 1
    for c in rng.choice(t, 60):
        far = np.abs(t - c) > 1.0; dph = (((t - c) / P + 0.5) % 1) - 0.5; sel = far & (np.abs(dph) <= w)
        near = np.abs(t - c) < 2 / 24
        if sel.sum() < 5 or near.sum() < 3: continue
        n += 1; dip = (base - np.nanmedian(f[sel])) * 1e6
        own = (base - np.nanmedian(f[near])) * 1e6
        if own >= 1000: inecl += 1          # the random time itself sits in an eclipse: removal would be right
        elif dip >= 1000: veto += 1         # clean time, vet would remove a transit here: harm
    if n: out.append(dict(star=d.split("\\")[-1].split("/")[-1], P=P, n=n, harm=veto, in_eclipse=inecl))
O = pd.DataFrame(out); O.to_csv("data/vet_harm_PRIVATE.csv", index=False)
N = O.n.sum() - O.in_eclipse.sum()
print(f"stars {len(O)} | random clean times {N} | wrongly vetoed {O.harm.sum()} = {O.harm.sum() / N:.1%} | random times inside an eclipse {O.in_eclipse.sum() / O.n.sum():.1%}")
for lo, hi in ((0, 3), (3, 7), (7, 15), (15, 1000)):
    g = O[(O.P >= lo) & (O.P < hi)]; Ng = g.n.sum() - g.in_eclipse.sum()
    if Ng: print(f"  P {lo}-{hi} d: stars {len(g)}, harm {g.harm.sum() / Ng:.1%}")
