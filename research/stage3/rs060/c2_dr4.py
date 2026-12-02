r"""RS-060 (Claude, 2 Dec 2026): C2 rerun on Gaia DR4 slow eclipsing binaries, rules in RULES-2026-12-02.md (committed first).
Same references, classes and landing test as census_gaia/c2_ttc_check.py. `dr3` reruns the old DR3 pool through THIS code as a
reproduction check (it must give C2's numbers); `dr4` is the new test. Counts and shares only, never a star.
.venv\Scripts\python.exe -I research\stage3\rs060\c2_dr4.py dr4"""
import sys
import numpy as np, pandas as pd
from scipy.spatial import cKDTree

R = "D:/second-sun"
which = sys.argv[1]
if which == "dr3":
    g = pd.read_csv(f"{R}/data/ffi_door_2026-11-08/gaia_pool_p5.csv")
    g["ref_epoch"] = 2016.0; g["G"] = g["phot_g_mean_mag"]
else:
    g = pd.read_csv(f"{R}/data/gaia_dr4_2026-12-02/dr4_slow_ebs.csv")
    print("DR4 rows", len(g), "| ref_epoch values", g["ref_epoch"].value_counts(dropna=False).to_dict(),
          "| no position", int(g["ra"].isna().sum()), "| no proper motion", int(g["pmra"].isna().sum()))
    eps = set(g["ref_epoch"].dropna().unique())
    if eps - {2017.5}:
        sys.exit("STOP: a ref_epoch other than 2017.5")
    g = g[g["ra"].notna()].reset_index(drop=True); g["G"] = g["g_median"]
print("frequency < 0.2 check:", bool((g["frequency"] < 0.2).all()), "| reference_time range", g["reference_time"].min(), g["reference_time"].max())


def fixed(path, cols, minlen):
    rows = []
    for l in open(path, encoding="utf-8"):
        if len(l) < minlen or not l[:10].strip().isdigit(): continue
        try: rows.append({n: float(l[a:b]) if l[a:b].strip() else np.nan for a, b, n in cols})
        except ValueError: pass
    return pd.DataFrame(rows)


t = fixed(f"{R}/data/g3/catalog_ttc/table3_new_ebs.txt", [(0, 10, "TIC"), (11, 23, "ra"), (24, 36, "dec"), (44, 53, "Per"), (54, 63, "T0"), (68, 72, "Dur")], 60)
t["w_phase"] = t["Dur"] / 24 / t["Per"]; t["src"] = "TTC3"
t4 = fixed(f"{R}/data/g3/catalog_ttc/table4_known_ebs.txt", [(0, 10, "TIC"), (11, 23, "ra"), (24, 36, "dec"), (37, 46, "Per"), (47, 58, "T0")], 58)
t4["w_phase"] = 0.04; t4["src"] = "TTC4"
p = pd.read_csv(f"{R}/data/xmatch/ebs.csv").rename(columns={"RAJ2000": "ra", "DEJ2000": "dec", "BJD0": "T0", "Wp-pf": "w_phase"}); p["src"] = "Prsa"
ref = pd.concat([x[["ra", "dec", "Per", "T0", "w_phase", "src"]] for x in (t, t4, p)])
ref = ref[(ref["Per"] > 5) & ref["T0"].notna()].reset_index(drop=True)
print("reference rows P>5:", ref["src"].value_counts().to_dict())


def xyz(ra, dec):
    ra, dec = np.radians(ra), np.radians(dec)
    return np.c_[np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)]


dt = 2000.0 - g["ref_epoch"]                      # years back to the TIC / catalogue epoch 2000.0
dec0 = g["dec"] + np.nan_to_num(g["pmdec"]) * dt / 3.6e6
ra0 = g["ra"] + np.nan_to_num(g["pmra"]) * dt / 3.6e6 / np.cos(np.radians(g["dec"]))
d, i = cKDTree(xyz(ra0, dec0)).query(xyz(ref["ra"].values, ref["dec"].values), distance_upper_bound=np.radians(3 / 3600))
ok = np.isfinite(d)
m = ref[ok].reset_index(drop=True); gi = g.iloc[i[ok]].reset_index(drop=True)
print("pairs:", m["src"].value_counts().to_dict())
Pg = 1 / gi["frequency"]; ratio = Pg / m["Per"]
m["cls"] = np.select([abs(ratio - 1) < 0.002, abs(ratio - 2) < 0.004, abs(ratio - 0.5) < 0.001], ["same", "double", "half"], "other")
tprim = gi["reference_time"] - 1802.5 + gi["derived_primary_ecl_phase"] * Pg
off = ((tprim - m["T0"]) / m["Per"]) % 1.0
m["aoff"] = np.abs(np.where(off > 0.5, off - 1, off))
m["inw"] = m["aoff"] < 0.5 * m["w_phase"]
m["swap"] = np.abs(m["aoff"] - 0.5) < 0.5 * m["w_phase"]
m["G"] = gi["G"]; m["rank"] = gi["global_ranking"]; m["P"] = m["Per"]
if which == "dr4":
    rv = gi["frequency_rv_consistency_flag"].values                         # 3 Dec, 1:30 am, before any DR4 result (Donnie pass 3, B3): the rule is flag 1 AGAINST ALL OTHER VALUES (missing counts as other)
    m["rvflag"] = np.where(rv == 1, "1", "not 1"); m["rvflag_each"] = pd.Series(rv).fillna(-99).astype(int).astype(str).values; m["sclass"] = gi["sample_classification"].astype(str).str.split("-").str[0].values
m["good"] = (m["cls"] == "same") & m["inw"]
q = m[m.src != "TTC3"]                              # TTC3 is the negative control, not a test pair


def table(by, bins, labels):
    k = pd.cut(q[by], bins, labels=labels)
    s = q.groupby(k, observed=True).agg(n=("cls", "size"), same_period=("cls", lambda c: (c == "same").mean()), good=("good", "mean"))
    print(f"\nby {by} (TTC4 + Prsa):\n" + s.round(3).to_string())
    return s


print("\nTTC4 + Prsa pairs: n", len(q), "| same period", round((q.cls == "same").mean(), 3), "| same AND lands", round(q.good.mean(), 3),
      "| classes", q.cls.value_counts().to_dict())
s = q[q.cls == "same"]
print("among same-period pairs: lands within half a width", round(s.inw.mean(), 3), "| on the other eclipse", round(s.swap.mean(), 3))
usable = []
for by, bins, labels in (("G", [0, 11, 12, 13, 14, 16, 21], ["<11", "11-12", "12-13", "13-14", "14-16", ">16"]),
                         ("P", [5, 7, 10, 15, 25, 60, 1e4], ["5-7", "7-10", "10-15", "15-25", "25-60", ">60"]),
                         ("rank", [0, 0.3, 0.4, 0.5, 0.6, 1], ["<.3", ".3-.4", ".4-.5", ".5-.6", ">.6"])):
    tb = table(by, bins, labels)
    usable += [f"{by} {ix}" for ix, r in tb.iterrows() if r.n >= 30 and r.good >= 0.9]
if which == "dr4":                                   # Amendment 1 groups
    for by in ("rvflag", "sclass"):
        s2 = q.groupby(by).agg(n=("cls", "size"), same_period=("cls", lambda c: (c == "same").mean()), good=("good", "mean"))
        print(f"\nby {by} (TTC4 + Prsa):\n" + s2.round(3).to_string())
        usable += [f"{by} {ix}" for ix, r in s2.iterrows() if r.n >= 30 and r.good >= 0.9]
    s3 = q.groupby("rvflag_each").agg(n=("cls", "size"), good=("good", "mean"))
    print("\nby each rv flag value (diagnostic only, never decides; -99 = missing):\n" + s3.round(3).to_string())
for src in ("TTC3", "TTC4", "Prsa"):
    x = m[m.src == src]
    print(f"{src}: n {len(x)}, same period {(x.cls == 'same').mean() if len(x) else float('nan'):.3f}, good {x.good.mean() if len(x) else float('nan'):.3f}")
print("\nsubsets passing the rule (n >= 30 and >= 90% same period AND landing):", usable or "NONE")

if which == "dr4":                                   # rule item 4: the same star in DR3 and DR4, same period?
    g3 = pd.read_csv(f"{R}/data/ffi_door_2026-11-08/gaia_pool_p5.csv")
    d3 = g3["dec"] + np.nan_to_num(g3["pmdec"]) * -16 / 3.6e6
    r3 = g3["ra"] + np.nan_to_num(g3["pmra"]) * -16 / 3.6e6 / np.cos(np.radians(g3["dec"]))
    dd, ii = cKDTree(xyz(ra0, dec0)).query(xyz(r3.values, d3.values), distance_upper_bound=np.radians(1 / 3600))
    k = np.isfinite(dd)
    rr = (1 / g.iloc[ii[k]]["frequency"].values) / (1 / g3["frequency"].values[k])
    print(f"\nDR3 slow pool {len(g3)} rows; found in DR4 slow table within 1 arcsec: {k.sum()} ({k.mean():.3f})")
    print("DR4/DR3 period ratio: same", round(float((abs(rr - 1) < 0.002).mean()), 3), "| double", round(float((abs(rr - 2) < 0.004).mean()), 3),
          "| half", round(float((abs(rr - 0.5) < 0.001).mean()), 3))
    print("DR4 slow rows with no DR3 slow row within 1 arcsec:", len(g) - len(set(ii[k])))
