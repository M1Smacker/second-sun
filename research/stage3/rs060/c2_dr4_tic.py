r"""RS-060 under Amendment 2 (Claude, 3 Dec 2026): DR4 against TESS references, joined by TIC id (bright subset G < 13, P > 5 d).
Same classes and landing test as c2_dr4.py; TTC3 stays the old negative control, plus the Amendment 2 hashed-shift control.
Counts and shares only. Run after research/stage3/t183/t183_dr4_tic.py:  .venv\Scripts\python.exe research\stage3\rs060\c2_dr4_tic.py"""
import glob, hashlib
import numpy as np, pandas as pd, pyarrow.dataset as ds

R = "D:/second-sun"
x = pd.read_csv(f"{R}/data/t183_dr4_tic_2026-12-03/dr4_p5_g13_tic.csv", dtype={"source_id": str})
n_all = x.source_id.nunique()
x = x[x.tic.notna() & (x.disposition.fillna("") != "ARTIFACT")]
dup = x.source_id.duplicated(keep=False)
print("DR4 rows", n_all, "| with a TIC", x.source_id.nunique(), "| dropped (2+ TICs)", int(x[dup].source_id.nunique()))
x = x[~dup].copy(); x["tic"] = x.tic.astype("int64")
fs = sorted(set(glob.glob(f"{R}/data/gaia_dr4_cdn_2026-12-03/**/*.parquet", recursive=True)))
extra = ds.dataset(fs).to_table(columns=["source_id", "global_ranking", "frequency_rv_consistency_flag"],
                                filter=(ds.field("frequency") < 0.2) & (ds.field("g_median") < 13.0)).to_pandas()
extra["source_id"] = extra.source_id.astype("int64").astype(str)
g = x.merge(extra, on="source_id", how="left")


def fixed(path, cols, minlen):
    rows = []
    for l in open(path, encoding="latin-1"):
        if len(l) < minlen or not l[:10].strip().isdigit(): continue
        try: rows.append({n: float(l[a:b]) if l[a:b].strip() else np.nan for a, b, n in cols})
        except ValueError: pass
    return pd.DataFrame(rows)


t = fixed(f"{R}/data/g3/catalog_ttc/table3_new_ebs.txt", [(0, 10, "TIC"), (44, 53, "Per"), (54, 63, "T0"), (68, 72, "Dur")], 60)
t["w_phase"] = t["Dur"] / 24 / t["Per"]; t["src"] = "TTC3"
t4 = fixed(f"{R}/data/g3/catalog_ttc/table4_known_ebs.txt", [(0, 10, "TIC"), (37, 46, "Per"), (47, 58, "T0")], 58)
t4["w_phase"] = 0.04; t4["src"] = "TTC4"
p = pd.read_csv(f"{R}/data/xmatch/ebs.csv").rename(columns={"BJD0": "T0", "Wp-pf": "w_phase"}); p["src"] = "Prsa"
ref = pd.concat([z[["TIC", "Per", "T0", "w_phase", "src"]] for z in (t, t4, p)])
ref = ref[(ref.Per > 5) & ref.T0.notna()].copy(); ref["TIC"] = ref.TIC.astype("int64")


def judge(m, gi):
    Pg = gi["P"].values; ratio = Pg / m["Per"].values
    cls = np.select([abs(ratio - 1) < 0.002, abs(ratio - 2) < 0.004, abs(ratio - 0.5) < 0.001], ["same", "double", "half"], "other")
    tprim = gi["reference_time"].values - 1802.5 + gi["derived_primary_ecl_phase"].values * Pg
    off = ((tprim - m["T0"].values) / m["Per"].values) % 1.0
    aoff = np.abs(np.where(off > 0.5, off - 1, off))
    inw = aoff < 0.5 * m["w_phase"].values
    return cls, inw, np.abs(aoff - 0.5) < 0.5 * m["w_phase"].values


m = ref.merge(g, left_on="TIC", right_on="tic", how="inner").reset_index(drop=True)
m["cls"], m["inw"], m["swap"] = judge(m, m)
m["good"] = (m.cls == "same") & m.inw
m["G"] = m.g_median; m["rank"] = m.global_ranking; m["P_ref"] = m.Per
print("pairs by source:", m.src.value_counts().to_dict())
q = m[m.src != "TTC3"]
print(f"\nTTC4 + Prsa pairs: n {len(q)} | same period {(q.cls == 'same').mean():.3f} | same AND lands {q.good.mean():.3f} | classes {q.cls.value_counts().to_dict()}")
s = q[q.cls == "same"]
print(f"among same-period pairs: lands within half a width {s.inw.mean():.3f} | on the other eclipse {s.swap.mean():.3f}")
c3 = m[m.src == "TTC3"]
print(f"old negative control TTC3: n {len(c3)} | same period {(c3.cls == 'same').mean() if len(c3) else float('nan'):.3f}")

# Amendment 2 shifted control: each DR4 row against a hash-chosen reference of ANOTHER TIC
refs = q[["TIC", "Per", "T0", "w_phase"]].drop_duplicates("TIC").reset_index(drop=True)
pick = [int(hashlib.sha256(f"RS060A2|{r}".encode()).hexdigest(), 16) % len(refs) for r in q.TIC]
pick = [(k + 1) % len(refs) if refs.TIC[k] == tic else k for k, tic in zip(pick, q.TIC)]
sh = refs.iloc[pick].reset_index(drop=True); gq = q.reset_index(drop=True)
cls_c, inw_c, _ = judge(sh, gq)
ctrl = (cls_c == "same").mean()
print(f"shifted control: n {len(sh)} | same period {ctrl:.3f} | same AND lands {((cls_c == 'same') & inw_c).mean():.3f} | {'OK (<= 5%)' if ctrl <= 0.05 else 'NOT CLEAR (> 5%)'}")

usable = []
for by, bins, labels in (("G", [0, 11, 12, 13], ["<11", "11-12", "12-13"]),
                         ("P_ref", [5, 7, 10, 15, 25, 60, 1e4], ["5-7", "7-10", "10-15", "15-25", "25-60", ">60"]),
                         ("rank", [0, 0.3, 0.4, 0.5, 0.6, 1], ["<.3", ".3-.4", ".4-.5", ".5-.6", ">.6"])):
    tb = q.groupby(pd.cut(q[by], bins, labels=labels), observed=True).agg(n=("cls", "size"), same_period=("cls", lambda c: (c == "same").mean()), good=("good", "mean"))
    print(f"\nby {by}:\n" + tb.round(3).to_string())
    usable += [f"{by} {ix}" for ix, r in tb.iterrows() if r.n >= 30 and r.good >= 0.9]
rv = q.frequency_rv_consistency_flag.fillna(-99).astype(int)
tb = q.groupby(np.where(rv == 1, "rv flag 1", "not 1")).agg(n=("cls", "size"), same_period=("cls", lambda c: (c == "same").mean()), good=("good", "mean"))
print("\nby rv flag:\n" + tb.round(3).to_string())
usable += [f"rv {ix}" for ix, r in tb.iterrows() if r.n >= 30 and r.good >= 0.9]
print("\nVERDICT:", ("DR4 may give WHEN for: " + ", ".join(usable)) if usable and ctrl <= 0.05 else
      ("NOT CLEAR (control failed)" if ctrl > 0.05 else "DR4 stays WHO only (no subset reaches 90% of 30+ pairs)"))
