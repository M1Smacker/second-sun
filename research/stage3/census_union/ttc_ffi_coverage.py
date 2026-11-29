r"""Do the 495 TTC table 3 stars (bright, unsearched, P over 5 d, time and width) have full-frame light curves? (Claude, 30 Nov 2026)

Archive listings only (MAST HLSP observation rows for QLP and TESS-SPOC, the two full-frame products Petrova already reads). No light
curve is downloaded. Control that can fail: 40 G3 stars with QLP or TESS-SPOC files on our disk go through the same query, in the same
batches, and at least 95% must be found, or the run stops without a result. A star with no row means 'no row under this exact target
name', not 'no light exists'.
Output (new folder): data/census_ttc_ffi/rows.csv, summary.json. Run: .venv\Scripts\python.exe -B -u research\stage3\census_union\ttc_ffi_coverage.py
"""
import json, pathlib, re, sys, time
import pandas as pd
from astroquery.mast import Observations

D = pathlib.Path(r"D:\second-sun\data")
OUT = D / "census_ttc_ffi"
OUT.mkdir(exist_ok=True)
u = pd.read_csv(D / "census_union" / "eb_union.csv")
b = u[u.searched.isna() & (u.p_bin_d > 5) & u.has_ephemeris & u.has_width & (u.tmag <= 13.5) & (u.source == "ttc_t3")]
want = sorted(int(t) for t in b.tic)
if len(want) != 495:
    sys.exit(f"expected 495 stars, got {len(want)}")

# Control: G3 stars with a full-frame file on disk. Folder and file names only; nothing is opened. Fence B stars (unseen G3) are left
# out even though only their names would be used; the list used is the design-seen G3 stars of targets/r1_targets.csv.
r1 = pd.read_csv(r"D:\second-sun\targets\r1_targets.csv", comment="#")
seen = sorted(int(t) for t in r1[(r1.list == "g3") & (r1.design_seen == 1)].tic)
ctrl = []
for t in seen:
    d = D / "g3" / str(t)
    if d.is_dir() and any(re.search(r"hlsp_(qlp|tess-spoc)", x.name, re.I) for x in d.iterdir()):
        ctrl.append(t)
    if len(ctrl) == 40:
        break
print("targets", len(want), "| control stars", len(ctrl), flush=True)
if len(ctrl) < 20:
    sys.exit("too few control stars")

ids = want + ctrl
rows, failed = [], []
for i in range(0, len(ids), 45):
    chunk = ids[i:i + 45]
    names = sorted({n for t in chunk for n in (str(t), f"{t:016d}")})
    for attempt in range(4):
        try:
            q = Observations.query_criteria(obs_collection="HLSP", provenance_name=["QLP", "TESS-SPOC"], target_name=names)
            break
        except Exception as e:
            print("retry", i, attempt, type(e).__name__, str(e)[:80], flush=True)
            time.sleep(15)
    else:
        failed += chunk
        print("batch failed", i, flush=True)
        continue
    if len(q):
        rows.append(q["target_name", "provenance_name", "sequence_number", "t_exptime", "obsid"].to_pandas())
    print("batch", i // 45 + 1, "asked", len(chunk), "rows", len(q), flush=True)
if failed:
    sys.exit(f"STOP: {len(failed)} stars were never asked (failed batches); no result")
x = pd.concat(rows) if rows else pd.DataFrame(columns=["target_name", "provenance_name", "sequence_number"])
x["tic"] = x.target_name.astype(str).str.lstrip("0").astype("int64")
found = {p: set(x[x.provenance_name.str.upper() == p].tic) for p in ("QLP", "TESS-SPOC")}
either = found["QLP"] | found["TESS-SPOC"]
hit = sum(t in either for t in ctrl)
print(f"control: {hit} of {len(ctrl)} found", flush=True)
if hit < 0.95 * len(ctrl):
    sys.exit("check failed: the query does not find full-frame light that is already on our disk; no result")
w = x[x.tic.isin(want)]
nsec = w.groupby("tic").sequence_number.nunique()
s = dict(targets=len(want), control_found=hit, control=len(ctrl), any_ffi=sum(t in either for t in want),
         qlp=sum(t in found["QLP"] for t in want), tess_spoc=sum(t in found["TESS-SPOC"] for t in want),
         both=sum(t in found["QLP"] and t in found["TESS-SPOC"] for t in want), none=sum(t not in either for t in want),
         median_sectors_of_found=float(nsec.median()) if len(nsec) else None, rows=len(w))
w.to_csv(OUT / "rows.csv", index=False)
(OUT / "summary.json").write_text(json.dumps(s, indent=1), encoding="utf-8")
print(json.dumps(s, indent=1))
print("bytes saved:", sum(p.stat().st_size for p in OUT.iterdir()))
