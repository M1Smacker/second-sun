"""Known-answer tests for Petrova 1.7 (Claude, 20 Dec 2026, 12:03 pm). Exits 1 on any failure.
L25: two real Census 2 tier-1 events the L25 study flagged must be flagged; the same events upside-down must not be; a dip planted at a
quiet time must not be. L24: the two real events the L24 study newly flagged (period that passes both repeat tests) must give repeat_p."""
import os, sys, glob, numpy as np, pandas as pd
os.environ.setdefault("SS_SET", "c_census101"); os.environ.setdefault("VESPER_OPTS", "c6,p1")
import stage2_search as S2
def main():
    bad = []
    L25 = pd.read_csv(r"D:\second-sun\data\census\l25_offset_PRIVATE.csv")
    for tic, b in ((201521488, 150), (358794875, 147)):
        r = L25[(L25.tic == tic) & (L25.kind == "real") & L25.flag].iloc[0]
        dl = S2.deep_light(sorted(glob.glob(rf"D:\second-sun\data\census\b{b}\lc\{tic}\*.fits"))); S2._DPL.pop(tic, None)
        S2.deep_rep_fields(dl, tic, dict(center=r.center, depth_ppm=r.depth), "real")   # fills the deep-dip times, as in the event loop
        for kind, want in (("real", True), ("flip", False)):
            q = S2.offset_fields(dl, tic, dict(center=r.center, depth_ppm=r.depth), kind); got = bool(q["of_f"] is not None and q["of_z"] is not None and q["of_f"] >= .5 and q["of_z"] >= 3)
            print(f"L25 {tic} {kind}: of_f {q['of_f']}, of_z {q['of_z']} -> {got} (want {want})"); bad += [f"L25 {tic} {kind}"] if got != want else []
        t = dl[0]; quiet = float(np.median(t)) + 0.37
        q = S2.offset_fields(dl, tic, dict(center=quiet, depth_ppm=3000), "real"); got = bool(q["of_f"] is not None and q["of_z"] is not None and q["of_f"] >= .5 and q["of_z"] >= 3)
        print(f"L25 {tic} planted at {quiet:.2f}: {q} -> {got} (want False)"); bad += [f"L25 {tic} planted flagged"] if got else []
    W = pd.read_csv(r"D:\second-sun\data\census\l24_witness_PRIVATE.csv")
    for r in W[(W.kind == "real") & W.new_flag & ~W.old_flag].itertuples():
        S2._CLOCK = None; S2.DS.TARGETS = rf"D:\second-sun\data\census\b{r.b}\chain_targets.csv"
        lt = S2.star_light(sorted(glob.glob(rf"D:\second-sun\data\census\b{r.b}\lc\{r.tic}\*.fits")))
        A = pd.read_csv(r"D:\second-sun\data\census\l22_study_sym_PRIVATE.csv"); dep = float(A[(A.tic == r.tic) & (A.kind == "real") & (abs(A.center - r.center) < 1e-3)].depth.iloc[0])
        q = S2.rep_fields(lt, r.tic, dict(center=r.center, depth_ppm=dep), "real"); got = bool(q["rep_f"] >= .5 and q["rep_s"] >= 8)
        print(f"L24 {r.tic}: rep_f {q['rep_f']:.3f} rep_s {q['rep_s']:.2f} -> {got} (want True)"); bad += [f"L24 {r.tic}"] if not got else []
    print("ALL 1.7 TESTS PASS" if not bad else "FAILURES: " + "; ".join(bad))
    if bad: raise SystemExit(1)
if __name__ == "__main__":
    main()
