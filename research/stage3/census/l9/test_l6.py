"""Lesson L6 test (Claude, 17 Dec 2026, 12:12 am): would showing tier-2 events change a lead verdict? For every planet-sized no-repeat Census 2
survivor, list the star's other primary events of the REAL arm, any tier (l11 dumps), and count those at the same depth class (0.5x to 2x) -
a same-star echo is evidence of a repeat or a recurring artefact that the tier-1-only view hides."""
import glob, numpy as np, pandas as pd
E = pd.concat([pd.read_csv(f) for f in glob.glob("data/census/l11/ev_c_census1*.csv")], ignore_index=True); E = E[E.kind == "real"]
F = pd.read_csv("data/census2_fold_PRIVATE.csv"); F = F[F.verdict.str.startswith("no repeat") & (F.depth.abs() < 5000)]
n_any = n_echo = 0
for r in F.itertuples():
    o = E[(E.tic == r.tic) & (np.abs(E.center - r.center) > 0.5)]
    echo = o[(o.depth_ppm > 0.5 * r.depth) & (o.depth_ppm < 2 * r.depth)]
    n_any += len(o) > 0; n_echo += len(echo) > 0
    if len(echo): print(r.tic, r.center, r.depth, "->", list(zip(echo.center.round(3), echo.tier, echo.depth_ppm)))
print(f"{len(F)} planet-sized survivor events: {n_any} have other events on the star, {n_echo} have a same-depth echo")
