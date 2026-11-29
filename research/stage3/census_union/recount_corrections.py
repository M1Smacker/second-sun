r"""Recount of two Census numbers that were filed wrongly on 24 and 25 Nov (Claude, 30 Nov 2026).

1. TIC cross-match: the filed 5,192 counted ROWS (42 Gaia ids have two TIC rows). Here: unique Gaia stars.
2. The 582 'ready to search' bright unsearched stars: how many pass the detached rule (Prsa morphology 0 to 0.5 exclusive of sentinels).
Reads only our own files, writes nothing. Run: .venv\Scripts\python.exe -I -B research\stage3\census_union\recount_corrections.py
"""
import pandas as pd
D = r"D:\second-sun\data"
x = pd.read_csv(D + r"\census_tic_xmatch\gaia_slow_bright_tic.csv", dtype={"source_id": str})
g = x.groupby("source_id").agg(has=("tic", lambda v: v.notna().any()), two=("twomin_s27plus", "any"))
print("rows", len(x), "| unique Gaia stars", len(g), "| with a TIC id", int(g.has.sum()), f"({100*g.has.mean():.1f}%)",
      "| without", int((~g.has).sum()), "| 2-minute target in any sector from 27 on", int(g.two.sum()),
      f"({100*g.two.sum()/g.has.sum():.1f}% of matched)")
print("unique TIC ids", x.tic.nunique(), "| TIC ids shared by two Gaia stars", int(x.dropna(subset=["tic"]).drop_duplicates(["tic", "source_id"]).tic.duplicated().sum()))
assert len(g) == 5382 and g.has.sum() + (~g.has).sum() == 5382

u = pd.read_csv(D + r"\census_union\eb_union.csv")
b = u[u.searched.isna() & (u.p_bin_d > 5) & u.has_ephemeris & u.has_width & (u.tmag <= 13.5)]
print("\nbright, unsearched, P > 5 d, time and width:", len(b), "| by source:", b.source.value_counts().to_dict())
for s, r in b.groupby("source"):
    m = r.morph
    print(f"  {s}: n {len(r)}; morph missing {int(m.isna().sum())}; sentinel (<= 0) {int((m <= 0).sum())}; 0 to 0.5 {int(((m > 0) & (m <= 0.5)).sum())}; over 0.5 {int((m > 0.5).sum())}")
