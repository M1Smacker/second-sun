"""T183 Day 1 step 1 (Claude, 3 Dec 2026): build both lanes, screen, exclude, dedupe and freeze the hash draw.
Catalogue columns only, no light. Rules: RULES-2026-12-03.md with AMENDMENT 1. Scorer functions: t183_score.py.
Lanes: TESS = Prsa 2022 (TESS EB catalogue) > TTC table 3 > CALNet (source priority in that order; CALNet period from its
Gaia DR3 match); Gaia = Gaia DR4 VariEclipsingBinary matched to TIC by id (t183_dr4_tic.py), minus anything in the TESS lane.
Detached: Prsa Morph < 0.5 (Prsa et al. 2022 morphology scale); DR4 model ELLIPSOIDAL only = not detached; anything else
undocumented = missing = provisional (never a pass). Output: data/t183_day1_2026-12-03/ (frozen lists + summary)."""
import hashlib, json, pathlib, re, sys
import numpy as np, pandas as pd
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import t183_score as S

R = pathlib.Path(r"D:\second-sun"); D = R / "data"; OUT = D / "t183_day1_2026-12-03"
SEED = "T183|2026-12-03"


def num(v):
    try:
        v = float(v)
        return v if np.isfinite(v) else None
    except (TypeError, ValueError):
        return None


# ---------------------------------------------------------------- exclusions (our lists)
excl = set()
for f in ("g1_targets.csv", "g2_targets.csv", "g3_targets.csv", "r1_targets.csv"):
    excl |= set(pd.read_csv(R / "targets" / f, comment="#").tic.astype("int64"))
pos = pd.read_csv(R / "research/astra/tools/fence_catalog/r1_crossmatch_2026-12-03.csv")
ours = list(zip(pos.ra_deg, pos.dec_deg))

# ---------------------------------------------------------------- TESS lane
rows = []
p = pd.read_csv(D / "xmatch/ebs.csv")
for r in p.itertuples():
    m = num(r.Morph)
    rows.append(dict(tic=int(r.TIC), src="Prsa", ra=r.RAJ2000, dec=r.DEJ2000, tmag=num(r.Tmag), pbin=num(r.Per),
                     detached=None if m is None else bool(m < 0.5)))
for l in open(D / "g3/catalog_ttc/table3_new_ebs.txt", encoding="latin-1"):
    if l[:10].strip().isdigit():
        rows.append(dict(tic=int(l[0:10]), src="TTC3", ra=num(l[11:23]), dec=num(l[24:36]), tmag=num(l[37:43]),
                         pbin=num(l[44:53]), detached=None))
lines = (D / "calnet_2026-11-07/newecl.dat").read_text(encoding="utf-8", errors="replace").splitlines()
spans = [(m.start(), m.end()) for m in re.finditer(r"-+", lines[1])]
names = [lines[0][a:b].strip() for a, b in spans]
cal = pd.DataFrame([{n: l[a:b].strip() for n, (a, b) in zip(names, spans)} for l in lines[2:] if l.strip()])
gp = pd.read_csv(D / "calnet_2026-11-07/gaia_dr3_vari_eb_for_calnet.csv", dtype={"source_id": str})
per = dict(zip(gp.source_id, 1 / gp.frequency)) if "frequency" in gp else {}
for r in cal.itertuples():
    if r.TIC.isdigit():
        rows.append(dict(tic=int(r.TIC), src="CALNet", ra=num(r.RAJ2000), dec=num(r.DEJ2000), tmag=None,
                         pbin=num(per.get(r.Gaia)), detached=None))
tess = pd.DataFrame(rows).drop_duplicates("tic", keep="first")      # source priority = row order

# ---------------------------------------------------------------- Gaia lane
g = pd.read_csv(D / "t183_dr4_tic_2026-12-03/dr4_p5_g13_tic.csv", dtype={"source_id": str})
g = g[g.tic.notna() & (g.disposition.fillna("") != "ARTIFACT")]
g = g[~g.duplicated("source_id", keep=False)]                         # one DR4 source -> 2+ TICs: ambiguous, dropped and counted
gaia = pd.DataFrame(dict(tic=g.tic.astype("int64"), src="GaiaDR4", ra=g.ra, dec=g.dec, tmag=g.Tmag.map(num), pbin=g.P.map(num),
                         detached=np.where(g.model_type == "ELLIPSOIDAL", False, None), gaia=g.source_id))
gaia = gaia.drop_duplicates("tic", keep="first")
gaia = gaia[~gaia.tic.isin(set(tess.tic))]                            # cross-listed: TESS-validated ephemeris wins

# ---------------------------------------------------------------- screen, exclude, dedupe, draw
summary = {}
frozen = []
for lane, L in (("tess", tess), ("gaia", gaia)):
    c = dict(rows=len(L))
    L = L[~L.tic.isin(excl)].copy(); c["after_tic_exclusion"] = len(L)
    st = [S.screen(dict(tmag=num(r.tmag), pbin=num(r.pbin), detached=None if r.detached is None or r.detached != r.detached else bool(r.detached))) for r in L.itertuples()]   # NaN in the table = missing, not invalid (fixed 4:12 pm after a voided first freeze)
    L["screen"] = [s[0] for s in st]; L["why"] = [s[1] for s in st]
    c["screen"] = L.screen.value_counts().to_dict()
    c["period_5_to_7_counted_apart"] = int(((L.pbin > 5) & (L.pbin <= 7)).sum())
    L = L[L.screen.isin(["pass", "provisional"])]
    near = [any(S.sep_arcsec((r.ra, r.dec), o) <= 3.0 for o in ours if abs(o[1] - r.dec) < 0.001)
            if r.ra is not None and r.dec is not None and r.ra == r.ra else False for r in L.itertuples()]
    L = L[~np.array(near, bool)]; c["quarantined_near_our_lists"] = int(sum(near))
    L = L[L.ra.notna() & L.dec.notna()]
    kept, quar, coll = S.dedupe([dict(id=int(r.tic), tic=int(r.tic), gaia=getattr(r, "gaia", "") or "", ra=r.ra, dec=r.dec)
                                 for r in L.itertuples()])
    c["quarantined_3arcsec_pairs"] = len(quar)
    L = L[L.tic.isin(kept)].copy()
    L["h"] = [hashlib.sha256(f"{SEED}|{lane}|{t}".encode()).hexdigest() for t in L.tic]
    L = L.sort_values("h").reset_index(drop=True)
    L["draw_rank"] = np.arange(1, len(L) + 1)
    L["drawn60"] = L.draw_rank <= 60; L["acquire30"] = L.draw_rank <= 30; L["timing15"] = L.draw_rank <= 15
    c["eligible"] = len(L); c["drawn"] = int(L.drawn60.sum())
    summary[lane] = c
    frozen.append(L.assign(lane=lane))
OUT.mkdir(exist_ok=False)
F = pd.concat(frozen)
F[F.drawn60].drop(columns=["h"]).to_csv(OUT / "draw_120.csv", index=False)
F.drop(columns=["h"]).to_csv(OUT / "eligible_ordered.csv", index=False)
summary["seed"] = SEED
summary["draw_sha256"] = hashlib.sha256((OUT / "draw_120.csv").read_bytes()).hexdigest()
json.dump(summary, open(OUT / "summary.json", "w"), indent=1, default=str)
print(json.dumps(summary, indent=1, default=str))
