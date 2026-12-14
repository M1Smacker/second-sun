"""D6-2 burden stage, part 1 (flag cuts, no light; Claude, 14 Dec 2026). Same pairs as d62_pairs.py; both members must pass Donnie's never-override list:
not flipmatch (mirror), not burst (common moment), not c5 (eclipse bank), not repeater (orbit repeat), not ecl_overlap, and no 'momentum dump' flag.
Held reasons ramp, step, gap edge are allowed. 'dominated' reported both ways. SEEN stars only; G1 untouched."""
import os, sys; sys.path.insert(0, os.getcwd())
import pathlib, numpy as np, pandas as pd
import stage3_core as C, stage3_report as R
ROOT = pathlib.Path(r"D:\second-sun"); S = C.DS.NAME
run = {"g2": "r1dev_g2_seen_bcd29c7aabb0", "g3": "r1dev_g3_seen_bcd29c7aabb0"}[S]
r1 = pd.read_csv(ROOT / "targets/r1_targets.csv", comment="#"); seen = r1[(r1["list"] == S) & (r1.design_seen == 1)].set_index("tic")
ev, _ = R.load(str(C.DS.RUNS / run / "groups"))
E = ev[ev.primary & ev.tic.isin(seen.index) & (ev.snr >= 7)].copy()
if os.environ.get("TRUE_PHASE") == "1":            # 7:59 pm: c5 from the measured secondary phase (FIX 114), as the D6-2 prereg must use
    import petrova_mask as PM
    phs = {}
    for c in ("g2", "g3"):
        phs.update({int(t): r["phs"] for t, r in PM.load_catalogue(c, ROOT / "targets/r1_targets.csv").items() if np.isfinite(r.get("phs", np.nan))})
    eph = C.Ephem(pd.read_csv(C.TARGETS, comment="#"), C.eb_widths())
    def d_true(tic, c):
        best = np.inf
        for t0, P, _ in eph.by.get(int(tic), []):
            ph = ((c - t0) / P) % 1.0; s2 = phs.get(int(tic), 0.5)
            best = min(best, min(ph, 1 - ph) * P, abs(((ph - s2 + 0.5) % 1.0) - 0.5) * P)
        return best
    E["c5"] = [d_true(t, c) < C.PH_D for t, c in zip(E.tic, E.center)]
E["veto"] = E.flipmatch | E.burst | E.c5 | E.repeater | E.ecl_overlap | E["flags"].astype(str).str.contains("momentum dump")
out = []
for k in ("real", "flip"):
    X = E[E.kind == k]; c0 = c1 = c2 = 0
    for (tic, sec), g in X.groupby(["tic", "sector"]):
        g = g.sort_values("center"); c = g.center.values; v = g.veto.values; d = g.dominated.values
        hi = min(12.0, 0.75 * float(seen.loc[tic, "p_bin_d"]))
        for i in range(len(c)):
            for j in range(i + 1, len(c)):
                if 0.25 <= c[j] - c[i] <= hi:
                    c0 += 1
                    if not (v[i] or v[j]):
                        c1 += 1; c2 += int(not (d[i] or d[j]))
                        if k == "flip":
                            out.append(dict(set=S, tic=tic, sector=sec, c1=c[i], c2=c[j], d1=g.dur_h.values[i], d2=g.dur_h.values[j], s1=g.snr.values[i], s2=g.snr.values[j], file=g["file"].values[i] if "file" in g else ""))
    print(S, k, "raw pairs", c0, "| both pass never-override list", c1, "| and neither dominated", c2, flush=True)
pd.DataFrame(out).to_csv(ROOT / f"data/d62_flip_pairs_{S}.csv", index=False)
