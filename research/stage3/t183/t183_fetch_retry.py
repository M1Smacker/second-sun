r"""T183: retry FAILED rows of a manifest one at a time (same product, same sectors). python t183_fetch_retry.py train"""
import sys, pathlib, warnings
import pandas as pd, lightkurve as lk
warnings.filterwarnings("ignore")
Q = pathlib.Path("D:/second-sun/data/t183_qlp_2026-12-03"); mode = sys.argv[1]
m = pd.read_csv(Q / f"manifest_{mode}.csv")
for i, r in m[m.file.str.startswith("FAILED")].iterrows():
    for a in range(3):
        try:
            sr = lk.search_lightcurve(f"TIC {r.tic}", author="QLP")
            k = [j for j, x in enumerate(sr.mission) if str(x).split()[-1] == str(r.sector)][0]
            m.loc[i, "file"] = str(sr[k].download(download_dir=str(Q / mode / str(r.tic)), quality_bitmask="none").meta.get("FILENAME")); break
        except Exception as e:
            m.loc[i, "file"] = f"FAILED {type(e).__name__}"
m.to_csv(Q / f"manifest_{mode}.csv", index=False)
print(m.file.where(~m.file.str.startswith(("MISSING", "FAILED")), m.file.str.split().str[0]).where(m.file.str.startswith(("MISSING", "FAILED")), "ok").value_counts().to_dict())
