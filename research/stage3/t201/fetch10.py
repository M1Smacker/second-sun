"""T201 other ten: download every SPOC 2-min, TESS-SPOC and QLP light-curve file (MAST via lightkurve). Claude, 14 Dec 2026."""
import pathlib, shutil, glob, socket
socket.setdefaulttimeout(120)      # 7:07 pm: first run hung on a dead MAST socket
import pandas as pd, lightkurve as lk
ROOT = pathlib.Path(r"D:\second-sun"); OUT = ROOT / "data" / "t201" / "lc"; OUT.mkdir(parents=True, exist_ok=True)
log = []
for tic in [6926230, 306384700, 351701483, 300000680, 103098373, 277566483, 303592908, 265469420, 126700850, 52281550]:
    d = OUT / str(tic); d.mkdir(exist_ok=True)
    for author in ("SPOC", "TESS-SPOC", "QLP"):
        try:
            r = lk.search_lightcurve(f"TIC {tic}", author=author)
            if author == "SPOC":
                r = r[[e == 120 for e in r.exptime.value]] if len(r) else r
            if len(r):
                r.download_all(download_dir=str(ROOT / "data" / "t201" / "_cache"))
            log.append((tic, author, len(r)))
        except Exception as e:
            log.append((tic, author, "ERROR " + repr(e)[:100]))
    for f in glob.glob(str(ROOT / "data" / "t201" / "_cache" / "**" / f"*{tic:016d}*.fits"), recursive=True):
        shutil.copy2(f, d / pathlib.Path(f).name)
    print(tic, "files", len(list(d.glob("*.fits"))), flush=True)
pd.DataFrame(log, columns=["tic", "author", "n"]).to_csv(ROOT / "data" / "t201" / "fetch_log_other10.csv", index=False)
