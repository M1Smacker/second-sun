"""Fetch a TESScut FFI cutout (15 x 15 px) for one star and sector into data/t198_cut_<tic>_s<sector>/ and return the FITS path.
Position from the star's own light-curve header (RA_OBJ, DEC_OBJ). TESScut files have TIME, FLUX, QUALITY in HDU 1 and the
WCS in HDU 2, the same layout run_label.load_tpf reads. Every fetch is logged in research/downloads.csv."""
import sys, glob, io, os, zipfile, pathlib, datetime, urllib.request
from astropy.io import fits
ROOT = pathlib.Path(r"D:\\second-sun")


def radec(tic):
    for p in glob.glob(str(ROOT / "data" / "*" / str(tic) / "*.fits")):
        try:
            h = fits.getheader(p, 0)
            return float(h["RA_OBJ"]), float(h["DEC_OBJ"])
        except Exception:
            continue
    raise FileNotFoundError(f"no light-curve header for TIC {tic}")


def fetch(tic, sector, size=15):
    out = ROOT / "data" / f"t198_cut_{tic}_s{sector}"
    have = glob.glob(str(out / "*.fits"))
    if have:
        return have[0]
    ra, dec = radec(tic)
    url = f"https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra={ra}&dec={dec}&y={size}&x={size}&sector={sector}"
    data = urllib.request.urlopen(url, timeout=600).read()
    out.mkdir(parents=True, exist_ok=True)
    zipfile.ZipFile(io.BytesIO(data)).extractall(out)
    path = glob.glob(str(out / "*.fits"))[0]
    with open(ROOT / "research" / "downloads.csv", "a", encoding="utf-8") as f:
        f.write(f"{datetime.datetime.utcnow():%Y-%m-%dT%H:%MZ},TESScut {size}x{size} FFI cutout TIC {tic} S{sector},{url},{os.path.getsize(path)},{out.relative_to(ROOT).as_posix()},T198 pixel label FFI path,\n")
    return path


if __name__ == "__main__":
    print(fetch(int(sys.argv[1]), int(sys.argv[2])))
