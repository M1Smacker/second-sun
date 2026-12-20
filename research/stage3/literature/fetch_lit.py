"""Local literature store (Claude, 20 Dec 2026; Ahmed: keep the literature on our disk, at most 100 GB, on E:).
Downloads catalogue files into E:\\second-sun-data\\literature\\<name>_<YYYYMMDD>\\ with a SOURCE.txt (url, time, rows, bytes, sha256).
Usage: python fetch_lit.py <name> [<name> ...]   names: toi ctoi pscomppars gaia_ecl"""
import sys, os, time, hashlib, pathlib, datetime, urllib.request
ROOT = pathlib.Path(r"E:\second-sun-data\literature")
DAY = datetime.date.today().strftime("%Y%m%d")
URL = {
    "toi": "https://exofop.ipac.caltech.edu/tess/download_toi.php?sort=toi&output=csv",
    "ctoi": "https://exofop.ipac.caltech.edu/tess/download_ctoi.php?sort=ctoi&output=csv",
    "pscomppars": "https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+*+from+pscomppars&format=csv",
}
def save(name, data, url, rows):
    d = ROOT / f"{name}_{DAY}"; d.mkdir(parents=True, exist_ok=True); f = d / f"{name}.csv"; f.write_bytes(data)
    (d / "SOURCE.txt").write_text(f"url {url}\nutc {datetime.datetime.utcnow().isoformat(timespec='seconds')}Z\nrows {rows}\nbytes {len(data)}\nsha256 {hashlib.sha256(data).hexdigest()}\n", encoding="utf-8")
    print(f"{name}: {rows} rows, {len(data)/1e6:.1f} MB -> {f}", flush=True)
def http(url, tries=3):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "second-sun-literature-cache/1.0"})
            with urllib.request.urlopen(req, timeout=600) as r: return r.read()
        except Exception as e:
            print(f"  try {i+1} failed: {str(e)[:100]}", flush=True); time.sleep(30)
    raise RuntimeError("download failed")
for name in sys.argv[1:]:
    try:
        if name in URL:
            b = http(URL[name]); save(name, b, URL[name], b.count(b"\n") - 1)
        elif name == "gaia_ecl":   # Gaia DR3 eclipsing-binary candidates (Mowlavi et al. 2023), ESA archive, async TAP
            from astroquery.gaia import Gaia; Gaia.ROW_LIMIT = -1
            q = "SELECT * FROM gaiadr3.vari_eclipsing_binary"
            j = Gaia.launch_job_async(q, dump_to_file=False); t = j.get_results()
            import io; buf = io.StringIO(); t.write(buf, format="csv"); b = buf.getvalue().encode("utf-8"); save(name, b, "ESA Gaia archive TAP: " + q, len(t))
        else: print("unknown", name)
    except Exception as e: print(f"{name}: FAILED {str(e)[:150]}", flush=True)
