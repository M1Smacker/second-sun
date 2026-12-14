"""D6-2 burden stage part 2 (Claude, 14 Dec 2026): coverage and shape cuts on the pairs that pass the flag cuts, both arms, SEEN stars only.
Per member, on the event's own product light (best-product file, PDCSAP or QLP as searched; upside-down arm uses 2 - f):
coverage = fraction of the T14 box with a cadence within half a cadence; >= 2 points in transit; >= 2 points on each side within one duration;
delta chi2 = (depth / err)^2 of a fixed-centre box against a local linear baseline fitted on +-2 durations outside the box. Pass: coverage >= 0.7, points ok, each delta chi2 >= 25, joint >= 100."""
import os, sys; sys.path.insert(0, os.getcwd())
import pathlib, numpy as np, pandas as pd
import stage3_core as C, stage3_report as R, detect_v2 as D
ROOT = pathlib.Path(r"D:\second-sun"); S = C.DS.NAME
run = {"g2": "r1dev_g2_seen_bcd29c7aabb0", "g3": "r1dev_g3_seen_bcd29c7aabb0"}[S]
r1 = pd.read_csv(ROOT / "targets/r1_targets.csv", comment="#"); seen = r1[(r1["list"] == S) & (r1.design_seen == 1)].set_index("tic")
ev, _ = R.load(str(C.DS.RUNS / run / "groups"))
E = ev[ev.primary & ev.tic.isin(seen.index) & (ev.snr >= 7)].copy()
E["veto"] = E.flipmatch | E.burst | E.c5 | E.repeater | E.ecl_overlap | E["flags"].astype(str).str.contains("momentum dump")
best = pd.read_csv(C.DS.BEST).set_index(["tic", "sector"])
cache = {}
def light(tic, sec):
    if (tic, sec) not in cache:
        try:
            t, f = D.load(str(C.DS.DATA / str(tic) / best.loc[(tic, sec), "file"]))[:2]
            ok = np.isfinite(t) & np.isfinite(f); cache[(tic, sec)] = (t[ok], f[ok] / np.nanmedian(f[ok]))
        except Exception as e:
            cache[(tic, sec)] = None
    return cache[(tic, sec)]
def member(t, f, c, dur_h):
    w = dur_h / 24; cad = np.median(np.diff(t))
    ib = np.abs(t - c) <= w / 2; side_l = (t < c - w / 2) & (t >= c - 1.5 * w); side_r = (t > c + w / 2) & (t <= c + 1.5 * w)
    grid = np.linspace(c - w / 2, c + w / 2, 50); cov = np.mean(np.min(np.abs(grid[:, None] - t[None, ib]), axis=1) <= cad / 2) if ib.sum() else 0.0
    oot = (np.abs(t - c) > w / 2) & (np.abs(t - c) <= 2.5 * w)
    if ib.sum() < 2 or side_l.sum() < 2 or side_r.sum() < 2 or oot.sum() < 6:
        return cov, False, 0.0
    a = np.polyfit(t[oot] - c, f[oot], 1); res = f - np.polyval(a, t - c); s = np.std(res[oot])
    d = -res[ib].mean(); err = s / np.sqrt(ib.sum())
    return cov, True, (d / err) ** 2 if d > 0 else 0.0
for k in ("real", "flip"):
    X = E[E.kind == k]; n = npass = 0; fails = 0
    for (tic, sec), g in X.groupby(["tic", "sector"]):
        g = g.sort_values("center"); hi = min(12.0, 0.75 * float(seen.loc[tic, "p_bin_d"]))
        rows = list(g.itertuples())
        for i in range(len(rows)):
            for j in range(i + 1, len(rows)):
                a, b = rows[i], rows[j]
                if not (0.25 <= b.center - a.center <= hi) or a.veto or b.veto:
                    continue
                n += 1; L = light(tic, sec)
                if L is None:
                    fails += 1; continue
                t, f = L; f = f if k == "real" else 2 - f
                ca, oa, xa = member(t, f, a.center, a.dur_h); cb, ob, xb = member(t, f, b.center, b.dur_h)
                npass += int(ca >= 0.7 and cb >= 0.7 and oa and ob and xa >= 25 and xb >= 25 and xa + xb >= 100)
    print(S, k, "flag-cut pairs", n, "| pass coverage + shape", npass, "| load fails", fails, flush=True)
