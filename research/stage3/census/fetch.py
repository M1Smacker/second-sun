"""Census: download every SPOC 2-min, TESS-SPOC and QLP light-curve file for one batch (MAST via lightkurve). Usage: fetch.py <batch>. Claude, 14 Dec 2026."""
import sys, pathlib, shutil, glob, socket
socket.setdefaulttimeout(120)
import pandas as pd, lightkurve as lk
sys.path.insert(0, str(pathlib.Path(__file__).parent)); import batch as B
k = int(sys.argv[1]); ROOT = pathlib.Path(r"D:\second-sun"); OUT = pathlib.Path(__import__("os").environ.get("CENSUS_LC", str(ROOT / "data" / "census" / "lc"))); CACHE = OUT.parent / "_cache"   # 20 Dec 2026: CENSUS_LC (Census 3 on E:); default unchanged
OUT.mkdir(parents=True, exist_ok=True); log = []
def valid(f):
    """FIX 151 (Codex 066 B1): a light file counts only if it opens, has TIME and a flux column, and is at least as long as its own headers say."""
    import os
    from astropy.io import fits as _F
    try:
        with _F.open(f, memmap=False, lazy_load_hdus=False) as h:
            cols = h[1].columns.names; h[1].data["TIME"][:1]
            if not any(c in cols for c in ("PDCSAP_FLUX", "SAP_FLUX", "KSPSAP_FLUX")): return False
            need = max(h.fileinfo(i)["datLoc"] + h.fileinfo(i)["datSpan"] for i in range(len(h)))   # end of the last data block the headers promise
            return os.path.getsize(f) >= need
    except Exception:
        return False

L = list(B.stars(k).tic.astype(int))
if len(sys.argv) > 3:                       # helper downloader i of n (9:05 pm): every n-th star from the END, so it meets the main downloader late
    i, n = int(sys.argv[2]), int(sys.argv[3]); L = L[::-1][i::n]
for tic in L:
    d = OUT / str(tic); d.mkdir(exist_ok=True)
    if (d / "_fetched").exists():
        continue
    # FIX 151 (Codex 066 B1): no manifest shortcut; files already in the folder are kept only if valid() passes, and only missing ones are downloaded
    for author in ("SPOC", "TESS-SPOC", "QLP"):
        for attempt in range(3):
            try:
                r = lk.search_lightcurve(f"TIC {tic}", author=author)
                if author == "SPOC":
                    r = r[[e == 120 for e in r.exptime.value]] if len(r) else r
                if len(r):
                    names = [str(x) for x in r.table["productFilename"]]
                    need = [i for i, nm in enumerate(names) if not ((d / nm).exists() and valid(d / nm))]   # FIX 151: keep valid files already here (e.g. Donnie 067)
                    if need: r[need].download_all(download_dir=str(CACHE))
                log.append((tic, author, len(r))); break
            except Exception as e:
                if attempt == 2:
                    log.append((tic, author, "ERROR " + repr(e)[:100]))
    bad = 0
    for f in glob.glob(str(CACHE / "**" / f"*{tic:016d}*.fits"), recursive=True):
        try:                                     # 15 Dec 2026: a cut-short download (TIC 167526485 S96, 0.59 of 1.87 MB) broke a whole star-sector; check every file
            from astropy.io import fits as _F
            with _F.open(f, memmap=False) as _h: _h[1].data["TIME"][:1]
            if not valid(f): raise ValueError("invalid (FIX 151)")
        except Exception:
            bad += 1; pathlib.Path(f).unlink(missing_ok=True); (d / pathlib.Path(f).name).unlink(missing_ok=True); continue
        shutil.copy2(f, d / pathlib.Path(f).name)
    if bad: log.append((tic, "check", f"ERROR {bad} truncated file(s) deleted; run fetch again"))
    if not any(str(x[2]).startswith("ERROR") for x in log if x[0] == tic):
        (d / "_fetched").write_text("ok")
    print(tic, "files", len(list(d.glob("*.fits"))), flush=True)
pd.DataFrame(log, columns=["tic", "author", "n"]).to_csv(ROOT / "data" / "census" / (f"fetch_log_b{k}.csv" if len(sys.argv) <= 3 else f"fetch_log_b{k}_h{sys.argv[2]}.csv"), index=False)
