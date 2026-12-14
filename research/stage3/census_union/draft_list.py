"""Census step 2 DRAFT list (Claude, 14 Dec 2026, a proposal for Ahmed, NOT adopted). From data/census_depth/eb_union_snr.csv:
eligible = has radius and S/N, Tmag < 13, binary period >= 5 d (plan: 7 d and up first), not a TIC giant, NOT in any targets/*.csv list (G1, G2, G3, R1 stay out: fences and spent hunts).
Rank: single-transit S/N for 6 R_earth (snr1_6Re), period >= 7 d first. Output counts only on screen; list to data/census_depth/census_draft.csv."""
import glob, pathlib
import numpy as np, pandas as pd
ROOT = pathlib.Path(r"D:\second-sun")
u = pd.read_csv(ROOT / "data/census_depth/eb_union_snr.csv")
used = set()
for p in glob.glob(str(ROOT / "targets/*.csv")):
    d = pd.read_csv(p, comment="#")
    for c in d.columns:
        if c.lower() in ("tic", "tic_id", "ticid"):
            used |= set(pd.to_numeric(d[c], errors="coerce").dropna().astype(int))
used.add(1883519478)
e = u[u.snr1_6Re.notna() & (u.tic_tmag < 13) & (u.p_bin_d >= 5) & (u.lumclass != "GIANT") & ~u.tic.isin(used)].copy()
print("union", len(u), "| in old target lists", int(u.tic.isin(used).sum()), "| eligible", len(e))
e["p7"] = e.p_bin_d >= 7
e = e.sort_values(["p7", "snr1_6Re"], ascending=[False, False])
for lo in (20, 10, 7, 5):
    print(f"  S/N1 >= {lo:>2}: {int((e.snr1_6Re >= lo).sum()):5d} (P >= 7 d: {int(((e.snr1_6Re >= lo) & e.p7).sum())})")
print("has ephemeris:", int(e.has_ephemeris.astype(str).eq('True').sum()), "| has width:", int(e.has_width.astype(str).eq('True').sum()))
top = e[e.snr1_6Re >= 7]
print("S/N1 >= 7 set: median Tmag", round(top.tic_tmag.median(), 1), "median P", round(top.p_bin_d.median(), 1), "d; sources", top.source.value_counts().head(5).to_dict())
e.to_csv(ROOT / "data/census_depth/census_draft.csv", index=False)
