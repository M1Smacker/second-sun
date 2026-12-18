"""Neural network for Petrova (T196), phase 1 step 3: training set v1 (v0 plus limb-darkened plants u 0.3-0.7 and step/ramp negatives, 18 Dec 4:08 am) (Claude, 18 Dec 2026, 1:47 am). Design: PHASE1-DATASET-DESIGN-2026-12-18.md.
Negatives: every tier-1/2 Petrova event of Census 2 batches 101-150, real and upside-down (all spent, none a planet).
Positives: one planted planet dip per negative-bearing star-sector-product and arm, at a random time with light, at least 0.5 d from the clock's
eclipses and 1 d from any Petrova event of that star; depth log-uniform 300 to 20,000 ppm, capped by the physical rule (0.2/R)^2 (L16);
duration uniform 2 to 12 h. Fold = star id parity of a hash (two folds by star). Seeded (rng 196). Writes data/t196/set_v1.npz + data card."""
import sys, glob, hashlib, json, numpy as np, pandas as pd
sys.path.insert(0, "research/stage3/t196"); import windows as W
FENCE = {172900988, 260128333}  # positive controls (TIC 172900988, TOI-1338 = TIC 260128333) never train
def fold(tic): return int(hashlib.sha1(str(int(tic)).encode()).hexdigest(), 16) % 2
def main():
    rng = np.random.default_rng(196)
    E = pd.concat([pd.read_csv(f).assign(b=int(f[-7:-4])) for f in sorted(glob.glob("data/census/l11/ev_c_census*.csv"))], ignore_index=True)
    E = E[E.tier.astype(str).isin(["1A", "1B", "1L", "2"]) & ~E.tic.isin(FENCE) & (E.b <= 150)].copy()  # b151 on hold open leads
    C = {}
    for b in E.b.unique():
        for r in pd.read_csv(f"data/census/b{b}/chain_targets.csv", comment="#").itertuples(): C[int(r.tic)] = r
    X, meta = [], []
    E = E.sort_values(["tic", "sector", "product"])
    for (tic, sec, prod), g in E.groupby(["tic", "sector", "product"]):
        k = C.get(int(tic)); P, T0, phs = (float(k.P), float(k.T0), float(k.phs)) if k is not None else (None, None, 0.5)
        R = float(k.tic_radius_rsun) if k is not None and k.tic_radius_rsun == k.tic_radius_rsun and k.tic_radius_rsun > 0 else 1.0
        for r in g.itertuples():
            w = W.cut(int(tic), r.center, sec, prod, r.kind, P, T0, phs)
            if w is not None and (w[1] > 0).sum() > 96:
                X.append(w); meta.append(dict(tic=int(tic), sector=int(sec), product=prod, kind=r.kind, tier=str(r.tier), label=0, depth=float(r.depth_ppm), dur_h=float(getattr(r, "dur_h", float("nan"))), src="petrova_event"))
        fn = W.pick(int(tic), sec, prod)
        if fn is None: continue
        t, _, _ = W.load(fn, prod)
        ev = g.center.values
        for kind in ("real", "flip"):
            for _ in range(20):
                tc = rng.uniform(t.min() + 2, t.max() - 2) if t.max() - t.min() > 5 else None
                if tc is None: break
                if np.abs(t - tc).min() > 0.02 or np.abs(ev - tc).min() < 1.0: continue
                if P and (W.cut.__defaults__ is not None):
                    d = min(abs((((tc - T0) / P - o) + 0.5) % 1 - 0.5) * P for o in (0.0, phs))
                    if d < 0.5: continue
                dmax = 1e6 * (0.2 / R) ** 2
                depth = float(np.exp(rng.uniform(np.log(300), np.log(min(20000, dmax))))); dur = float(rng.uniform(2, 12))
                w = W.cut(int(tic), tc, sec, prod, kind, P, T0, phs, inj=(tc, depth, dur, 0.15, "trap", float(rng.uniform(0.3, 0.7))))
                if w is None or (w[1][90:102] > 0).sum() < 8: continue
                X.append(w); meta.append(dict(tic=int(tic), sector=int(sec), product=prod, kind=kind, tier="plant", label=1, depth=depth, dur_h=dur, src="plant"))
                shp = "step" if rng.random() < 0.5 else "ramp"; d2 = float(np.exp(rng.uniform(np.log(300), np.log(20000)))); h2 = float(rng.uniform(2, 12))
                w2 = W.cut(int(tic), tc, sec, prod, kind, P, T0, phs, inj=(tc, d2, h2, 0.15, shp))
                if w2 is not None:
                    X.append(w2); meta.append(dict(tic=int(tic), sector=int(sec), product=prod, kind=kind, tier=shp, label=0, depth=d2, dur_h=h2, src=shp))
                break
    M = pd.DataFrame(meta); M["fold"] = M.tic.map(fold)
    import os; os.makedirs("data/t196", exist_ok=True)
    np.savez_compressed("data/t196/set_v1.npz", X=np.stack(X), label=M.label.values, fold=M.fold.values)
    M.to_csv("data/t196/set_v1_meta_PRIVATE.csv", index=False)
    card = dict(n=len(M), by_class_arm=M.groupby(["label", "kind"]).size().to_dict(), by_fold_label=M.groupby(["fold", "label"]).size().to_dict(),
                by_product=M.groupby(["product", "label"]).size().to_dict(), stars=int(M.tic.nunique()),
                stars_in_both_folds=int((M.groupby("tic").fold.nunique() > 1).sum()), fenced_present=int(M.tic.isin(FENCE).sum()),
                sha1=hashlib.sha1(open("data/t196/set_v1.npz", "rb").read()).hexdigest())
    card = {k: ({str(a): b for a, b in v.items()} if isinstance(v, dict) else v) for k, v in card.items()}
    json.dump(card, open("data/t196/set_v1_card.json", "w"), indent=1); print(json.dumps(card, indent=1))
if __name__ == "__main__":
    main()
