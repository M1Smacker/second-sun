"""THIRD fresh set (fresh3, Claude 14 Dec 2026 6:57 pm, for T206 v1c): identical rules, fresh and fresh2 (60 stars) excluded, next 30 in the same sha256 order.
Fresh-star selection for the clock builder's fresh test (Donnie 056 step 2, taken over by Claude). Claude, 13 Dec 2026.
METADATA ONLY: catalogue rows and MAST product lists; no light is opened here.
Rules (from inbox 056): NEW binaries from the TESS Ten Thousand Catalog table 3, P over 5 d (and at most 40 d), Tmag under 13,
light after sector 26, not in any targets/*.csv, not Fence B, not TIC 1883519478, not Donnie's 15 post-G1 hosts or the 203 reserve.
Order: sha256 of the TIC id. Held-out sector = the latest sector with a product, chosen from the file list and the catalogue
ephemeris BEFORE any light: it must contain a predicted primary, and at least 2 earlier sectors spanning 300+ days must exist.
Output: data/clocks/fresh/selection.csv (first 30 qualifying)."""
import glob, hashlib, pathlib, re
import numpy as np, pandas as pd
from astroquery.mast import Observations
ROOT = pathlib.Path(r"D:\second-sun"); OUT = ROOT / "data" / "clocks" / "fresh3"; OUT.mkdir(parents=True, exist_ok=True)

excl = {1883519478}
for p in glob.glob(str(ROOT / "targets" / "*.csv")):
    try:
        d = pd.read_csv(p, comment="#")
        for c in d.columns:
            if c.lower() in ("tic", "tic_id", "ticid"):
                excl |= set(pd.to_numeric(d[c], errors="coerce").dropna().astype(int))
    except Exception as e:
        print("skip", p, e)
for name in ("POST-G1-FIFTEEN-FOR-CLAUDE.md", "POST-G1-RESERVE-INDEX.md"):
    txt = open(rf"D:\second-sun-donnie\outbox\{name}", encoding="utf-8", errors="replace").read()
    excl |= {int(x) for x in re.findall(r"(?<!\d)(\d{6,10})(?!\d)", txt)}      # over-excludes on purpose
excl |= set(pd.read_csv(ROOT / "data" / "clocks" / "fresh" / "selection.csv").tic.astype(int)) | set(pd.read_csv(ROOT / "data" / "clocks" / "fresh2" / "selection.csv").tic.astype(int))
print("excluded ids", len(excl))

rows = []
for l in open(ROOT / "data" / "g3" / "catalog_ttc" / "table3_new_ebs.txt", encoding="latin-1"):
    if not l[:10].strip().isdigit():
        continue
    def num(a, b):
        try:
            return float(l[a:b])
        except ValueError:
            return np.nan
    tic = int(l[0:10]); tm = num(37, 43); P = num(44, 53); T0 = num(54, 63); dp = num(68, 72)
    if tic in excl or not (5 < P <= 40) or not (tm < 13) or not (dp > 0) or not np.isfinite(T0):
        continue
    rows.append(dict(tic=tic, Tmag=tm, P=P, T0=T0, dur_h=dp, key=hashlib.sha256(str(tic).encode()).hexdigest()))
cand = pd.DataFrame(rows).sort_values("key").reset_index(drop=True)
print("catalogue candidates", len(cand))

chosen = []
for r in cand.itertuples():
    if len(chosen) >= 30:
        break
    try:
        obs = Observations.query_criteria(target_name=str(r.tic), provenance_name=["SPOC", "TESS-SPOC", "QLP"])
    except Exception as e:
        print(r.tic, "query failed", e); continue
    secs = {}
    for o in obs:
        s = int(o["sequence_number"]) if o["sequence_number"] else None
        if s and s <= 200:      # 7:03 pm fix before any light: a TESS-SPOC product carries sequence 1751 (not a sector)
            secs.setdefault(s, (float(o["t_min"]), float(o["t_max"])))
    if not secs or max(secs) <= 26:
        continue
    order = sorted(secs)
    ho = order[-1]
    lo_mjd, hi_mjd = secs[ho]
    lo, hi = lo_mjd + 2400000.5 - 2457000.0, hi_mjd + 2400000.5 - 2457000.0       # MJD to BTJD
    n0, n1 = np.ceil((lo - r.T0) / r.P), np.floor((hi - r.T0) / r.P)
    earlier = order[:-1]
    span = (secs[earlier[-1]][1] - secs[earlier[0]][0]) if len(earlier) >= 2 else 0
    if n1 < n0 or len(earlier) < 2 or span < 300:
        continue
    chosen.append(dict(tic=r.tic, Tmag=r.Tmag, P=r.P, T0=r.T0, dur_h=r.dur_h, sectors=" ".join(map(str, order)), heldout=ho,
                       n_pred_primaries_heldout=int(n1 - n0 + 1)))
    print(len(chosen), r.tic, "held-out S", ho, "sectors", len(order), flush=True)
pd.DataFrame(chosen).to_csv(OUT / "selection.csv", index=False)
print("chosen", len(chosen))
