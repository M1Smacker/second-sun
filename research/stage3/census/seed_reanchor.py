"""FIX 132 test (Claude, 15 Dec 2026, 3:30 am): seed (catalogue) clocks with the right period but a wrong T0 mask the wrong phase.
Fold the light at the seed P, find the deepest window (width = mask width) and compare with phase 0. Report the shift and how many deep points
the seed vs re-anchored mask covers. Usage: seed_reanchor.py <clocks csv> <lc root with {list}->{dir} or a dir>  (prints counts, writes nothing)."""
import sys, pathlib, numpy as np, pandas as pd
sys.path[:0] = [r"D:\second-sun\research\stage3\t201", r"D:\second-sun\research\stage3\t197", r"D:\second-sun\research\stage3\clocks"]
import seed2 as S


def reanchor(t, f, P, T0, w):
    ph = ((t - T0) / P) % 1; hw = max(w / 2, 0.02) / P; base = np.median(f); best = (0.0, -np.inf)
    for q in np.arange(0, 1, hw / 3):
        i = np.abs(((ph - q + 0.5) % 1) - 0.5) < hw
        if i.sum() > 10:
            d = 1 - np.median(f[i]) / base
            if d > best[1]: best = (q, d)
    i0 = np.abs(((ph + 0.5) % 1) - 0.5) < hw; d0 = 1 - np.median(f[i0]) / base if i0.sum() > 10 else np.nan
    return best[0], best[1], d0


if __name__ == "__main__":
    c = pd.read_csv(sys.argv[1]); c = c[c.how == "seed"]; root = pathlib.Path(sys.argv[2]); out = []
    for r in c.itertuples():
        d = root / str(int(r.tic))
        if not d.exists():
            hits = list(root.glob(f"r*/lc/{int(r.tic)}"))
            if not hits: continue
            d = hits[0]
        t, f = S.train(d, heldout=-1); t = np.asarray(t, float); f = np.asarray(f, float)
        w = r.wp * r.P if r.wp < 1 else r.wp
        q, dq, d0 = reanchor(t, f, r.P, r.T0, w)
        out.append((int(r.tic), round(q, 3), round(dq * 1e6), round(d0 * 1e6) if d0 == d0 else None))
    o = pd.DataFrame(out, columns=["tic", "deep_phase", "depth_there", "depth_at_0"])
    off = o[(np.minimum(o.deep_phase, 1 - o.deep_phase) > 0.05) & (o.depth_there > 2 * o.depth_at_0.clip(lower=200))]
    print("seed clocks", len(o), "| deepest fold window off phase 0 by > 0.05 and 2x deeper:", len(off))
    print(off.to_string(index=False))
