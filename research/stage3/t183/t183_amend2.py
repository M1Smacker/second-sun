r"""T183 Amendment 2 (Claude, 3 Dec 2026, 5:05 pm; metadata only, before any T183 light is downloaded).
The Day 1 TESS-lane acquire30 were all CALNet rows with no period (29 of 30 have none in DR3 or DR4), so no timing prediction is possible.
Rule, same for both lanes: a row with a period but no Tmag gets Tmag from TIC v8.2 (MAST, metadata, saved in the output folder) and is re-screened
with the frozen t183_score.screen; then keep only rows whose period AND magnitude are known and whose screen is pass or provisional. The frozen hash
order of eligible_ordered.csv is kept; ranks are renumbered after the filter. No new randomness. Writes a NEW folder."""
import hashlib, json, pathlib, pandas as pd, numpy as np
R = pathlib.Path("D:/second-sun"); IN = R / "data/t183_day1_2026-12-03"; OUT = R / "data/t183_amend2_2026-12-03"
E = pd.read_csv(IN / "eligible_ordered.csv")
import sys; sys.path.insert(0, str(R / "research/stage3/t183")); import t183_score as S
from astroquery.mast import Catalogs
need = E[E.pbin.notna() & E.tmag.isna()].tic.astype(int).tolist()
OUT.mkdir(exist_ok=False)
tic = Catalogs.query_criteria(catalog="Tic", ID=need).to_pandas()[["ID", "Tmag"]] if need else pd.DataFrame(columns=["ID", "Tmag"])
tic.to_csv(OUT / "tic_tmag_fill.csv", index=False)
fill = dict(zip(tic.ID.astype("int64"), tic.Tmag))
E.loc[E.tmag.isna(), "tmag"] = E.loc[E.tmag.isna(), "tic"].map(fill)
det = lambda v: None if v != v or v is None else bool(v)
st = [S.screen(dict(tmag=r.tmag if r.tmag == r.tmag else None, pbin=r.pbin if r.pbin == r.pbin else None, detached=det(r.detached))) for r in E.itertuples()]
E["screen"] = [a for a, _ in st]; E["why"] = [b for _, b in st]
print("TIC Tmag asked", len(need), "| returned", len(tic))
assert E.groupby("lane").draw_rank.apply(lambda r: (r.diff().dropna() == 1).all()).all()   # frozen order intact
keep = E.pbin.notna() & E.tmag.notna() & E.screen.isin(["pass", "provisional"])
out, summ = [], {}
for lane, L in E.groupby("lane", sort=False):
    L = L.sort_values("draw_rank"); K = L[keep[L.index]].copy()
    summ[lane] = dict(eligible_day1=len(L), kept=len(K), dropped_no_period=int(L.pbin.isna().sum()),
                      dropped_no_mag_only=int((L.pbin.notna() & L.tmag.isna()).sum()), by_src=K.src.value_counts().to_dict())
    K["day1_rank"] = K.draw_rank; K["draw_rank"] = np.arange(1, len(K) + 1)
    K["drawn60"] = K.draw_rank <= 60; K["acquire30"] = K.draw_rank <= 30; K["timing15"] = K.draw_rank <= 15
    out.append(K)
F = pd.concat(out)
F[F.drawn60].to_csv(OUT / "draw_120.csv", index=False)
summ["draw_sha256"] = hashlib.sha256((OUT / "draw_120.csv").read_bytes()).hexdigest()
summ["drawn_screen"] = {f"{a}|{b}": int(n) for (a, b), n in F[F.drawn60].groupby("lane").screen.value_counts().items()}
summ["drawn_P_median"] = F[F.drawn60].groupby("lane").pbin.median().to_dict()
json.dump(summ, open(OUT / "summary.json", "w"), indent=1, default=str)
print(json.dumps(summ, indent=1, default=str))
