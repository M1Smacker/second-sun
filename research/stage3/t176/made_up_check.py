r"""T176 (Claude, 1 Dec 2026): run Eleanor's REAL code (commit b9f35ae6, unchanged) on MADE-UP pixels, with no internet and no real star.
Question 1: does today's code skip its shared-trend and star-position fixes without stopping? (Reading the code says yes.)
Question 2: how much of a planted 6 to 20 hour dip is left after its cleaning?
Written before the first run. What each answer needs:
  1. The same made-up trend goes into the pixels AND into the shared-trend file. 'As shipped' should leave most of the trend (more than half).
     'Path filled in' (one setting added to our test object; Eleanor's code is unchanged) must remove at least 90%. If it does not, the test is wrong.
  2. Depth kept = (the cleaned light with the dip) - (the cleaned light without it), divided by the planted depth. Any dip that keeps less than 90% is a warning.
Stand-ins: the lookups, the image download and Greenwich's location (used only for the light travel time).
Safety: internet connections, os.system and subprocess are blocked; '~' points into data/; all the pixels and labels are made up.
Run: data\eleanor-venv\Scripts\python.exe -B research\stage3\t176\made_up_check.py"""
import os, pathlib, shutil, socket, subprocess, sys, warnings

ROOT = pathlib.Path("D:/second-sun/data")
BOX = ROOT / "eleanor-made-up-2026-12-01"
PKG = ROOT / "eleanor-pkg-2026-12-01"
shutil.rmtree(BOX, ignore_errors=True) if BOX.parent == ROOT and BOX.name.startswith("eleanor-made-up") else sys.exit("wrong folder")
BOX.mkdir()
for v in ("HOME", "USERPROFILE", "TMP", "TEMP", "XDG_CACHE_HOME", "XDG_CONFIG_HOME", "MPLCONFIGDIR"):
    os.environ[v] = str(BOX)
os.environ["MPLBACKEND"] = "Agg"
if not PKG.exists():
    (PKG / "eleanor").mkdir(parents=True)
    for f in (ROOT / "eleanor-src-2026-12-01").glob("eleanor__*.py.txt"):
        (PKG / "eleanor" / f.name[len("eleanor__"):-4]).write_bytes(f.read_bytes())


def no(*a, **k):
    raise RuntimeError("blocked by the test")


def offline(*a, **k):                            # an OSError, like a PC with no internet, so code that can work offline still works
    raise OSError("internet blocked by the test")


socket.socket.connect = socket.socket.connect_ex = socket.create_connection = socket.getaddrinfo = offline


class NoPopen(subprocess.Popen):                 # must stay a class, because Python's own asyncio subclasses it on import
    def __init__(self, *a, **k):
        no()

    def __del__(self, *a, **k):
        pass


subprocess.Popen = NoPopen
os.system = subprocess.run = subprocess.call = subprocess.check_output = no
for trial in (lambda: os.system("echo x"), lambda: subprocess.Popen("echo x"), lambda: subprocess.run("echo x"), lambda: socket.create_connection(("127.0.0.1", 9))):
    try:
        trial()
    except (RuntimeError, OSError) as e:
        if "blocked by the test" in str(e):
            continue
    sys.exit("STOP: a safety block does not work")
sys.path.insert(0, str(PKG))
import numpy as np
from astropy.io import fits
from astropy.utils import iers
iers.conf.auto_download = False
from astropy.coordinates import EarthLocation
GREENWICH = EarthLocation.from_geodetic(-0.0015, 51.4778, 46)
EarthLocation.of_site = classmethod(lambda cls, name, **k: GREENWICH if name == "greenwich" else no())   # astropy would download its site list here
import eleanor, eleanor.source as ES
from eleanor.targetdata import TargetData

assert pathlib.Path(eleanor.__file__).resolve().parent == (PKG / "eleanor").resolve()
SEC, CAM, CCD = 3, 1, 1                   # labels only; nothing is looked up
N_PIX = 31


def made(cad_min, dip_h, trend_amp, seed=1, depth=0.004, dip_day=6.3):
    """31 x 31 pixels, about 26 days with a gap in the middle; one star; noise that averages about 1 part in 1,000 per image"""
    r = np.random.default_rng(seed)
    dt = cad_min / 1440
    t = np.concatenate([np.arange(0, 12.5, dt), np.arange(13.6, 26, dt)]) + 1385.0
    x = (t - t[0]) / 26
    trend = np.sin(2 * np.pi * 2.3 * x) + 0.4 * np.sin(2 * np.pi * 5.1 * x + 1)
    trend /= np.std(trend)
    dip = np.zeros_like(t)
    if dip_h:
        dip = depth * np.clip((dip_h / 48 - np.abs(t - t[0] - dip_day)) / (0.1 * dip_h / 24), 0, 1)
    light = (1 + trend_amp * trend) * (1 - dip)
    yy, xx = np.mgrid[:N_PIX, :N_PIX]
    psf = np.exp(-((xx - 15) ** 2 + (yy - 15) ** 2) / (2 * 0.8 ** 2))
    psf *= 5000 / psf.sum()
    flux = light[:, None, None] * psf + 100 + r.normal(0, 1.5, (len(t), N_PIX, N_PIX))
    return t, trend, dip, flux.astype("f4")


def source(t, trend, flux, fill):
    """the real Source class; only its lookups and its download are replaced"""
    home = BOX / "eleanor-home"
    meta = home / "metadata" / f"s{SEC:04d}"
    shutil.rmtree(home, ignore_errors=True)
    meta.mkdir(parents=True)
    n = len(t)
    np.savetxt(meta / f"quality_s{SEC:04d}.txt", np.zeros(n), fmt="%i")
    np.savetxt(meta / f"cadences_s{SEC:04d}.txt", np.arange(n), fmt="%i")
    cb = np.zeros((n, 16))
    cb[:, 0] = trend
    np.savetxt(meta / f"cbv_components_s{SEC:04d}_{CAM:04d}_{CCD:04d}.txt", cb)                # one row per image, 16 columns, as Update.get_cbvs saves it
    cols = [fits.Column("TIME", "D", array=t), fits.Column("TIMECORR", "E", array=np.zeros(n)),
            fits.Column("FLUX", f"{N_PIX ** 2}E", dim=f"({N_PIX},{N_PIX})", array=flux),
            fits.Column("FLUX_ERR", f"{N_PIX ** 2}E", dim=f"({N_PIX},{N_PIX})", array=np.full_like(flux, 1.5)),
            fits.Column("QUALITY", "J", array=np.zeros(n, int)), fits.Column("FFI_FILE", "38A", array=["made-up"] * n)]
    h1 = fits.BinTableHDU.from_columns(cols)
    for k, v in dict(SECTOR=SEC, CAMERA=CAM, CCD=CCD).items():
        h1.header[k] = v
    h1.header["1CRV4P"], h1.header["2CRV4P"] = 100, 100
    h1.header["RA_OBJ"], h1.header["DEC_OBJ"] = 10.0, -50.0
    h0 = fits.PrimaryHDU()
    for k, v in dict(SECTOR=SEC, CAMERA=CAM, CCD=CCD).items():
        h0.header[k] = v
    f = BOX / "cutout.fits"
    fits.HDUList([h0, h1]).writeto(f, overwrite=True)

    class Tess:
        @staticmethod
        def download_cutouts(**k):
            return {"Local Path": [str(f)]}

    ES.coords_from_tic = lambda tic: ((10.0, -50.0), [12.5], "made-up", 0.0)
    ES.gaia_from_coords = lambda c: 1
    ES.Tesscut = Tess
    ES.tess_stars2px = lambda *a: (0, 0, 0, np.array([SEC]), np.array([CAM]), np.array([CCD]), np.array([115.0]), np.array([115.0]))
    ES.Source.search_tesscut = lambda self, *a: None
    s = ES.Source(tic=1, sector=SEC, metadata_path=str(home), post_dir=str(BOX), fn_dir=str(BOX))
    had = hasattr(s, "eleanorpath"), hasattr(s, "pointing")
    if fill:
        s.eleanorpath = str(home)
    return s, had


def run(cad, dip_h, trend_amp, fill, seed=1):
    t, trend, dip, flux = made(cad, dip_h, trend_amp, seed)
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        s, had = source(t, trend, flux, fill)
        d = TargetData(s, do_pca=False, do_psf=False, try_load=False)
    msg = [str(x.message) for x in w if "CBV" in str(x.message)]
    out = dict(t=t, trend=trend, dip=dip, had=had, d=d, msg=msg, raw=d.raw_flux / np.nanmedian(d.raw_flux), cor=d.corr_flux / np.nanmedian(d.corr_flux))
    s.cutout.close()
    return out


def slope(y, x):
    ok = np.isfinite(y)
    return float(np.polyfit(x[ok], y[ok], 1)[0])


print("Eleanor", eleanor.__version__, "| python", sys.version.split()[0])
print("\n1. The same made-up trend, 5 parts per thousand, is in the pixels and in the shared-trend file (30 minute light, no dip)")
for fill in (False, True):
    o = run(30, 0, 0.005, fill)
    left = slope(o["cor"], o["trend"]) / slope(o["raw"], o["trend"])
    cx = o["d"].centroid_xs
    print(f"  {'path filled in' if fill else 'as shipped    '}: trend left after cleaning {100 * left:5.1f}% | source has eleanorpath, pointing: {o['had']} | "
          f"shared trends all zero: {not np.any(o['d'].cbvs)} | star positions all zero: {not np.any(cx)}")
    print("     Eleanor's warning:", (o["msg"][0][:230] if o["msg"] else "none"))
print("\n2. Depth kept after cleaning (planted 4 parts per thousand). 'Before' = the aperture light before cleaning; the same noise in both runs")
print("   light | dip hours | aperture before | as shipped | path filled in")
for cad in (30, 10, 200 / 60):
    base = {f: run(cad, 0, 0.005, f) for f in (False, True)}
    for h in (6, 10, 14, 20):
        row = []
        for fill in (False, True):
            o = run(cad, h, 0.005, fill)
            b, full = base[fill], o["dip"] > 0.99 * o["dip"].max()
            near = (np.abs(o["t"] - o["t"][0] - 6.3) > 0.7 * h / 24) & (np.abs(o["t"] - o["t"][0] - 6.3) < 1.5 * h / 24)
            same = o["d"].best_ind == b["d"].best_ind and o["d"].bkg_type == b["d"].bkg_type
            for k in ("raw", "cor"):
                diff = b[k] - o[k]                       # only the dip and what cleaning did to it are left
                row.append((np.nanmedian(diff[full]) - np.nanmedian(diff[near])) / o["dip"].max())
            row.append(same)
        print(f"   {cad:5.1f} min | {h:2d} | {100 * row[0]:6.1f}% | {100 * row[1]:6.1f}% | {100 * row[4]:6.1f}%" + ("" if row[2] and row[5] else "   (the dip changed the chosen aperture or background, so the light differs)"))
