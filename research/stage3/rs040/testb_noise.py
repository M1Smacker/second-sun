r"""Test B (Claude, 30 Nov 2026, committed 3:04 am; the rules were written before any noise number was read): is the slow ('red') noise in our light
made by TESS, or by the binary stars themselves? Node 1.5.

Decision it feeds: if ordinary stars on the same detector in the same sector show the same red noise, it comes from TESS or its light
curves, and a better-photometry trial is worth pricing. If ours is clearly redder, the stars make it and new photometry cannot remove it.
Data on disk only (no download): ours = G2 and G3 DESIGN stars (r1_targets design_seen 1; never a fenced star) with a SPOC 2-minute file
in a witness sector. Witness = the 1,000 ordinary 2-minute stars of data/witness/w0 (10 sectors, 2 CCDs each).
Match: same sector, camera and CCD, TESS magnitude (file header) within 0.5. Each of our star-sectors is compared with the median of ALL
its matches (at least 3). The unit is one of our STARS (median over its sectors).
COUNT RULE: fewer than 30 matched stars = the test is unclear: no measurement, no build.
Measures, the same code for both (x4_faint.prep for ours, S2.load with no mask for witness stars, S2.Prod,
frozen 2-day biweight, upright arm):
  white  = 1.4826 MAD of the differences of neighbouring bins / sqrt(2), in ppm (10-minute bins; white noise)
  sig5   = scatter of the 5-hour box depths (the search's own noise for a 5-hour dip)
  red5   = sig5 / (white / sqrt(bins in 5 h))   (1 = white noise; above 1 = slow noise left after detrending)
Compared: ratio of red5 (ours over matched witness) and of sig5, median over stars, 95% bootstrap over stars (seed 2026113002, 4,000).
DECISION RULE (fixed now), using the red5 ratio's 95% interval:
  whole interval below 1.20 -> the red noise is mostly TESS (or a step common to both). A better-photometry trial is worth pricing.
  whole interval above 1.20 -> the stars add a clear part themselves. Better photometry alone cannot fix that part; no photometry build.
  otherwise -> unclear, no build.
Also printed, exploratory: the red5 of both groups on their own; the sig5 ratio (its part above the white ratio is not an SNR gain).
What it cannot say: QLP light (most of our planets' data), slower stars than our sample, or which TESS step makes the red noise.
Prediction (LIKELY): ratio 1.1 to 1.6; our binaries add some (spots, distortion, leftover eclipse edges).
Run: .venv\Scripts\python.exe -I -B research\stage3\rs040\testb_noise.py --count   (then without --count)"""
import collections, glob, json, os, re, sys, warnings
os.environ.update(SS_SET="g2", VESPER_OPTS="c6,p1", NUMBA_NUM_THREADS="1")
warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd
from astropy.io import fits

ROOT = r"D:/second-sun"
WIT = ROOT + "/data/witness/w0"


def head(p):
    h = fits.getheader(p, 0)
    return h.get("SECTOR"), h.get("CAMERA"), h.get("CCD"), h.get("TESSMAG"), h.get("TICID")


t = pd.read_csv(ROOT + "/targets/r1_targets.csv", comment="#")
design = {(r.list, int(r.tic)) for r in t.itertuples() if r.list in ("g2", "g3") and r.design_seen == 1}
fenced = {int(r.tic) for r in t.itertuples() if r.list == "g1" or (r.list in ("g2", "g3") and r.design_seen == 0)}
design = {(c, s) for c, s in design if s not in fenced}
wit = collections.defaultdict(list)
for p in sorted(glob.glob(WIT + "/s*/*_lc.fits")):
    sec, cam, ccd, mag, tic = head(p)
    if mag is not None and np.isfinite(mag):
        wit[sec, cam, ccd].append((float(mag), p))
print("witness files", sum(map(len, wit.values())), "in", len(wit), "sector-camera-CCD groups")
ours = []
secs = {k[0] for k in wit}
for c, s in sorted(design):
    for p in sorted(glob.glob(f"{ROOT}/data/{c}/{s}/tess*_lc.fits")):
        m = re.search(r"-s(\d{4})-", os.path.basename(p))
        if not m or int(m.group(1)) not in secs or "hlsp" in os.path.basename(p).lower() or "fast" in os.path.basename(p).lower():
            continue
        sec, cam, ccd, mag, tic = head(p)
        if (sec, cam, ccd) in wit and mag is not None and np.isfinite(mag):
            mates = [q for wm, q in wit[sec, cam, ccd] if abs(wm - mag) <= 0.5]
            if len(mates) >= 3:
                ours.append((c, s, sec, float(mag), p, mates))
stars = {(o[0], o[1]) for o in ours}
print(f"our star-sectors with at least 3 matches: {len(ours)}; stars: {len(stars)}; by set {dict(collections.Counter(o[0] for o in {(x[0], x[1]) for x in ours}))}; "
      f"median matches {np.median([len(o[5]) for o in ours]) if ours else 0:.0f}")
ok = len(stars) >= 30
print("COUNT RULE:", "30 or more matched stars: the test may run" if ok else "fewer than 30 matched stars: UNCLEAR, no measurement and no build")
if "--count" in sys.argv or not ok:
    sys.exit()

# 30 Nov 2026, committed 3:04 am, before any noise number was read: our stars go through x4_faint.prep (Petrova's own loading, mask and windows, as
# in A12 and A15). It is set up for one campaign at a time, so the 3 matched G3 stars are dropped and only G2 is measured.
sys.path.insert(0, ROOT + "/data/fable/f2")
import x4_faint as X
X.init("g2")
S2 = X.G["S2"]
ours = [o for o in ours if o[0] == "g2"]
if len({o[1] for o in ours}) < 30:
    sys.exit("UNCLEAR: under 30 G2 stars; no build")


def measure(p, star=None):
    if star is not None:
        tf = X.prep(star, p, [])
        if tf is None:
            return None
        tt, f = tf
    else:
        tt, f = S2.load(p)[:2]
    if len(tt) < 200:
        return None
    pr = S2.Prod(tt, f)
    d = np.diff(pr.bf); d = d[np.isfinite(d)]
    if len(d) < 200:
        return None
    white = 1.4826 * np.median(np.abs(d - np.median(d))) / np.sqrt(2)
    _, _, m = pr.scores(5)
    g = np.isfinite(m)
    if g.sum() < 50:
        return None
    sig5 = 1.4826 * np.median(np.abs(m[g] - np.median(m[g])))
    w = max(int(round(5 * 60 / (pr.bd * 1440))), 1)
    return white * 1e6, sig5 * 1e6, sig5 / (white / np.sqrt(w))


# The measure must be able to see red noise: white noise must give a red factor near 1, and added slow wiggles must raise it.
_rng = np.random.default_rng(3)
_t = np.arange(0, 25, 10 / 1440) + 1000.0
_w = 1 + 3e-4 * _rng.standard_normal(len(_t))
_slow = np.convolve(_rng.standard_normal(len(_t)), np.ones(30) / np.sqrt(30), "same") * 3e-4


def _red(f):
    pr = S2.Prod(_t, f)
    d = np.diff(pr.bf); d = d[np.isfinite(d)]; white = 1.4826 * np.median(np.abs(d - np.median(d))) / np.sqrt(2)
    m = pr.scores(5)[2]; g = np.isfinite(m)
    return 1.4826 * np.median(np.abs(m[g] - np.median(m[g]))) / (white / np.sqrt(round(5 * 60 / (pr.bd * 1440))))


r0, r1 = _red(_w), _red(_w + _slow)
print(f"check on made-up light: white noise red factor {r0:.2f}, with slow wiggles {r1:.2f}")
if not (0.7 < r0 < 1.25 and r1 > 2 * r0):
    sys.exit("check failed: the red factor does not see red noise")
cache, rows, fails = {}, [], collections.Counter()
for c, s, sec, mag, p, mates in ours:
    o = measure(p, s)
    if o is None:
        fails["ours not measurable"] += 1
        continue
    ws = []
    for q in mates:
        if q not in cache:
            try:
                cache[q] = measure(q)
            except Exception as e:
                cache[q] = None
                fails["witness " + type(e).__name__] += 1
        if cache[q] is not None:
            ws.append(cache[q])
    if len(ws) < 3:
        fails["under 3 measurable matches"] += 1
        continue
    w = np.median(np.array(ws), 0)
    rows.append((c, s, sec, *o, *w))
print("measured star-sectors", len(rows), "witness files used", sum(v is not None for v in cache.values()), "failures", dict(fails))
by = collections.defaultdict(list)
for r in rows:
    by[r[0], r[1]].append(r[3:])
per_star = np.array([np.median(np.array(v), 0) for v in by.values()])
if len(per_star) < 30:
    sys.exit(f"UNCLEAR: only {len(per_star)} stars could be measured (30 needed); no build")
print(f"stars {len(per_star)}; ours (median) white {np.median(per_star[:, 0]):.0f} ppm, 5 h noise {np.median(per_star[:, 1]):.0f} ppm, red factor {np.median(per_star[:, 2]):.2f}")
print(f"matched witness      white {np.median(per_star[:, 3]):.0f} ppm, 5 h noise {np.median(per_star[:, 4]):.0f} ppm, red factor {np.median(per_star[:, 5]):.2f}")
rng = np.random.default_rng(2026113002)
res = {}
for name, i in (("white", 0), ("5 h noise", 1), ("red factor", 2)):
    q = per_star[:, i] / per_star[:, i + 3]
    b = np.median(q[rng.integers(0, len(q), (4000, len(q)))], 1)
    res[name] = (np.median(q), *np.quantile(b, [.025, .975]))
    print(f"ours / witness, {name}: median {res[name][0]:.2f} (95% {res[name][1]:.2f} to {res[name][2]:.2f}); quartiles {np.quantile(q, .25):.2f} to {np.quantile(q, .75):.2f}")
lo, hi = res["red factor"][1:]
print("DECISION:", "mostly TESS: a better-photometry trial is worth pricing" if hi < 1.2 else
      "the stars add a clear part themselves: no photometry build" if lo > 1.2 else "UNCLEAR: no build")
