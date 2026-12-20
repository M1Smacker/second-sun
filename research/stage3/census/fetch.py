"""Census: download every SPOC 2-min, TESS-SPOC and QLP light-curve file for one batch (MAST via lightkurve). Usage: fetch.py <batch>. Claude, 14 Dec 2026."""
import sys, pathlib, shutil, glob, socket
socket.setdefaulttimeout(120)
import pandas as pd, lightkurve as lk
sys.path.insert(0, str(pathlib.Path(__file__).parent)); import batch as B
k = int(sys.argv[1]); ROOT = pathlib.Path(r"D:\second-sun"); OUT = pathlib.Path(__import__("os").environ.get("CENSUS_LC", str(ROOT / "data" / "census" / "lc"))); CACHE = OUT.parent / "_cache"   # 20 Dec 2026: CENSUS_LC (Census 3 on E:); default unchanged
OUT.mkdir(parents=True, exist_ok=True); log = []
L = list(B.stars(k).tic.astype(int))
if len(sys.argv) > 3:                       # helper downloader i of n (9:05 pm): every n-th star from the END, so it meets the main downloader late
    i, n = int(sys.argv[2]), int(sys.argv[3]); L = L[::-1][i::n]
for tic in L:
    d = OUT / str(tic); d.mkdir(exist_ok=True)
    if (d / "_fetched").exists():
        continue
    if __import__("os").environ.get("CENSUS_LC") and any(d.glob("*.fits")) and (OUT.parent / "MANIFEST.csv").exists() and str(tic) in (OUT.parent / "MANIFEST.csv").read_text():
        from astropy.io import fits as _F           # Census 3: Donnie 067 already downloaded this star (manifest row): check every file opens, then skip the download
        ok = True
        for f in d.glob("*.fits"):
            try:
                with _F.open(f, memmap=False) as _h: _h[1].data["TIME"][:1]
            except Exception:
                ok = False; f.unlink(missing_ok=True)
        if ok:
            (d / "_fetched").write_text("ok (Donnie 067 files)"); log.append((tic, "donnie067", len(list(d.glob("*.fits"))))); print(tic, "reused", flush=True); continue
    for author in ("SPOC", "TESS-SPOC", "QLP"):
        for attempt in range(3):
            try:
                r = lk.search_lightcurve(f"TIC {tic}", author=author)
                if author == "SPOC":
                    r = r[[e == 120 for e in r.exptime.value]] if len(r) else r
                if len(r):
                    r.download_all(download_dir=str(CACHE))
                log.append((tic, author, len(r))); break
            except Exception as e:
                if attempt == 2:
                    log.append((tic, author, "ERROR " + repr(e)[:100]))
    bad = 0
    for f in glob.glob(str(CACHE / "**" / f"*{tic:016d}*.fits"), recursive=True):
        try:                                     # 15 Dec 2026: a cut-short download (TIC 167526485 S96, 0.59 of 1.87 MB) broke a whole star-sector; check every file
            from astropy.io import fits as _F
            with _F.open(f, memmap=False) as _h: _h[1].data["TIME"][:1]
        except Exception:
            bad += 1; pathlib.Path(f).unlink(missing_ok=True); (d / pathlib.Path(f).name).unlink(missing_ok=True); continue
        shutil.copy2(f, d / pathlib.Path(f).name)
    if bad: log.append((tic, "check", f"ERROR {bad} truncated file(s) deleted; run fetch again"))
    if not any(str(x[2]).startswith("ERROR") for x in log if x[0] == tic):
        (d / "_fetched").write_text("ok")
    print(tic, "files", len(list(d.glob("*.fits"))), flush=True)
pd.DataFrame(log, columns=["tic", "author", "n"]).to_csv(ROOT / "data" / "census" / (f"fetch_log_b{k}.csv" if len(sys.argv) <= 3 else f"fetch_log_b{k}_h{sys.argv[2]}.csv"), index=False)
