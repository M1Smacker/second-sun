"""FIX 157 known-answer test (Claude, 20 Dec 2026): stage3_report.oae_dominated must equal the T156 bench scorer's rule
(033_planet_score.hold_details: rival snr >= own, 1.5 box lengths <= |dt| <= 6.85 d, rival carries none of c5, ecl_overlap, orbit_lock, p1_veto, repeater;
pool = same tic, sector, product, either kind). Exit 1 on failure."""
import sys, os, pathlib, random
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import numpy as np, pandas as pd
import stage3_report as R
LABELS = ("c5", "ecl_overlap", "orbit_lock", "p1_veto", "repeater")
def bench_rule(df):   # literal transcription of hold_details' dominated expression
    out = {}
    for i, e in df.iterrows():
        pool = df[(df.tic == e.tic) & (df.sector == e.sector) & (df["product"] == e["product"])].to_dict("index")
        out[i] = any(o != i and r["snr"] >= e["snr"] and 1.5 * e["dur_h"] / 24 <= abs(e["center"] - r["center"]) <= 6.85
                     and not any(bool(r.get(f)) and r.get(f) == r.get(f) for f in LABELS) for o, r in pool.items())
    return pd.Series(out)
def frame(rows):
    base = dict(primary=True, gap_dump=False, burst=False, flipmatch=False, c5=False, ecl_overlap=False, repeater=False, orbit_lock=False, p1_veto=False,
                step=False, ramp=False, dominated=False, c8_n=0, c8_best=None, tier="1B")
    return pd.DataFrame([{**base, **r} for r in rows])
fails = []
def check(name, cond):
    print(("PASS " if cond else "FAIL ") + name); cond or fails.append(name)
# hand cases: event 0 is the plant (snr 9, 10 h box, t=100)
P = dict(tic=1, sector=5, product="SPOC", kind="real", center=100.0, dur_h=10.0, snr=9.0)
cases = [("stronger opposite-kind rival 2 d away dominates", [dict(kind="flip", center=102.0, snr=12.0)], True),
         ("stronger same-kind rival 2 d away dominates", [dict(center=102.0, snr=12.0)], True),
         ("labelled rival (orbit_lock) cannot dominate", [dict(center=102.0, snr=50.0, orbit_lock=True)], False),
         ("labelled rival (repeater) cannot dominate", [dict(center=102.0, snr=50.0, repeater=True)], False),
         ("rival inside 1.5 box lengths (0.5 d) does not dominate", [dict(kind="flip", center=100.5, snr=50.0)], False),
         ("rival beyond 6.85 d does not dominate", [dict(center=107.0, snr=50.0)], False),
         ("weaker rival does not dominate", [dict(center=102.0, snr=8.0)], False),
         ("rival in another sector does not dominate", [dict(center=102.0, snr=50.0, sector=6)], False),
         ("demoted but unlabelled rival (repeat_p) still dominates, as on the bench", [dict(center=102.0, snr=50.0, repeat_p=True)], True)]
for name, riv, want in cases:
    df = frame([P] + [{**P, **r} for r in riv])
    got = R.oae_dominated(df)
    check(name, bool(got.loc[0, "dominated"]) == want and (got.loc[0, "tier"] == "2") == want)
# random frames against the literal bench rule
rng = random.Random(7); bad = 0
for k in range(300):
    rows = [dict(tic=rng.choice([1, 2]), sector=rng.choice([5, 6]), product=rng.choice(["SPOC", "QLP"]), kind=rng.choice(["real", "flip"]),
                 center=100 + rng.uniform(0, 12), dur_h=rng.uniform(2, 16), snr=rng.choice([7.0, 8.0, 9.0, 12.0, 30.0]),
                 **{f: rng.random() < 0.15 for f in LABELS}) for _ in range(rng.randint(2, 9))]
    df = frame(rows); got = R.oae_dominated(df)["dominated"].astype(bool); want = bench_rule(df)
    bad += int((got.values != want.values).any())
check(f"300 random frames equal the bench rule (mismatching frames: {bad})", bad == 0)
# non-primary events are left alone
df = frame([P, {**P, "center": 102.0, "snr": 12.0}]); df.loc[0, "primary"] = False
check("non-primary event keeps its old flag", bool(R.oae_dominated(df).loc[0, "dominated"]) is False)
print("ALL OAE 1.8 TESTS PASS" if not fails else f"{len(fails)} FAILED"); sys.exit(1 if fails else 0)
