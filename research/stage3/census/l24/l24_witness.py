"""L24 test (Claude, 20 Dec 2026, 4:46 am; Donnie 066 part C2 found the defect): Petrova's L17 repeat test (rep_fields) keeps the period with
the LARGEST repeat ratio f even when its significance is tiny, so a noisy period can displace a period that passes (f >= 0.5 and s >= 8).
Fix under test: if any period passes, keep the passing one with the largest s; otherwise the old choice. Same light, same periods, same arms.
Runs on the Census 2 tier-1 events of batches 101-152 (both kinds) from data/census/l22_study_sym_PRIVATE.csv. Writes data/census/l24_witness_PRIVATE.csv."""
import os, sys, glob, numpy as np, pandas as pd
sys.path.insert(0, r"D:\second-sun\research\stage3\census_runner\pinned_p16"); os.chdir(r"D:\second-sun\research\stage3\census_runner\pinned_p16")
os.environ.setdefault("SS_SET", "c_census101"); os.environ.setdefault("VESPER_OPTS", "c6,p1")
import stage2_search as S2
def per_period(light, tic, e, kind):
    t, y = light
    Ps = list(S2.clock_periods(tic)) + S2.light_periods(tic, t, y) + S2.second_periods(tic, t, y)
    if kind == "flip": y = 2 - y
    out = []
    for P in Ps:
        c, hw, depth = e["center"], 0.4 * 4 / 24, abs(e["depth_ppm"])
        o = np.abs(t - c) > 1.0; ph = ((t[o] - c) / P + 0.5) % 1 - 0.5; m = np.abs(ph) < hw / P
        b = (np.abs(ph) > 3 * hw / P) & (np.abs(ph) < 6 * hw / P)
        if m.sum() < 10 or b.sum() < 10 or not depth: continue
        yb, ym = y[o][b], y[o][m]; d = np.median(yb) - np.median(ym)
        err = 1.4826 * np.median(np.abs(ym - np.median(ym))) * 1.25 / np.sqrt(m.sum()) + 1.4826 * np.median(np.abs(yb - np.median(yb))) * 1.25 / np.sqrt(b.sum())
        out.append((float(P), float(1e6 * d / depth), float(d / err) if err > 0 else float("nan")))
    return out
A = pd.read_csv(r"D:\second-sun\data\census\l22_study_sym_PRIVATE.csv"); rows = []
for b, g in A.groupby("b"):
    S2._CLOCK = None; S2.DS.TARGETS = rf"D:\second-sun\data\census\b{b}\chain_targets.csv"
    for r in g.itertuples():
        paths = sorted(glob.glob(rf"D:\second-sun\data\census\b{b}\lc\{r.tic}\*.fits"))
        light = S2.star_light(paths) if paths else None
        pp = per_period(light, r.tic, dict(center=r.center, depth_ppm=r.depth), r.kind) if light is not None else []
        old = max(pp, key=lambda x: x[1]) if pp else None
        ok = [x for x in pp if x[1] >= 0.5 and x[2] >= 8]
        new = max(ok, key=lambda x: x[2]) if ok else old
        rows.append(dict(b=b, tic=r.tic, kind=r.kind, center=r.center, l22=r.caught, n_P=len(pp),
                         old_P=old and old[0], old_f=old and old[1], old_s=old and old[2], old_flag=bool(old and old[1] >= .5 and old[2] >= 8),
                         new_P=new and new[0], new_f=new and new[1], new_s=new and new[2], new_flag=bool(ok)))
    print("batch", b, "done", flush=True)
D = pd.DataFrame(rows); D.to_csv(r"D:\second-sun\data\census\l24_witness_PRIVATE.csv", index=False)
for k in ("real", "flip"):
    d = D[D.kind == k]; print(f"L24 {k}: {len(d)} tier-1; L17 flag old {int(d.old_flag.sum())}, new {int(d.new_flag.sum())}; newly flagged {int((d.new_flag & ~d.old_flag).sum())}")
print("EXIT 0")
