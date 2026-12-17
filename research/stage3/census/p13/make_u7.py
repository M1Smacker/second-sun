"""Book Unit 7 "Judging a dip" (Claude, 17 Dec 2026): plot data from real CLOSED Census leads (star data not private, Ahmed 14 Nov 2026;
closed leads only, no open lead or claim). One JSON per plot in book/docs/assets/data/lessons/u7-*.json, same format as units 1 to 6, plus
'marks' (vertical lines: the dip, eclipses, momentum dumps). Light binned to 30 minutes. Usage: make_u7.py"""
import glob, json, pathlib, numpy as np
from astropy.io import fits
OUT = pathlib.Path("book/docs/assets/data/lessons")

def light(tic, sector, col=None, prefer="qlp"):
    f = [x for x in glob.glob(f"data/census/lc/{tic}/*.fits") if f"s{sector:04d}" in x or f"-s{sector:04d}-" in x]
    f = sorted(f, key=lambda x: (prefer not in x, x))[0]
    with fits.open(f) as h:
        d = h[1].data; c = d.columns.names; t = np.asarray(d["TIME"], float); q = np.asarray(d["QUALITY"])
        col = col or next(x for x in ("PDCSAP_FLUX", "KSPSAP_FLUX", "SAP_FLUX") if x in c)
        y = np.asarray(d[col], float)
        dumps = t[(q & 32) > 0]
    ok = np.isfinite(t) & np.isfinite(y) & (q == 0)
    return t[ok], y[ok] / np.nanmedian(y[ok]), dumps[np.isfinite(dumps)], col

def binned(t, y, w=1 / 48):
    k = np.floor((t - t[0]) / w); u = np.unique(k)
    return np.array([t[k == i].mean() for i in u]), np.array([np.median(y[k == i]) for i in u])

def save(name, tic, sector, t, y, title, note, marks, y_label="Brightness (1 = normal)", source="TESS light curve from MAST, binned to 30 minutes; plot data research/stage3/census/p13/make_u7.py"):
    tb, yb = binned(t, y)
    d = dict(tic=int(tic), sector=int(sector), title=title, note=note, source=source, x="Days", y=y_label, unit="",
             read=dict(x="Day", xu="", y="brightness", yu=""), star=f"TIC {tic}, sector {sector}",
             t=[round(float(v), 4) for v in tb], f=[round(float(v), 5) for v in yb],
             marks=[dict(t=round(float(m["t"]), 4), label=m["label"], kind=m["kind"]) for m in marks])
    (OUT / f"u7-{name}.json").write_text(json.dumps(d, separators=(",", ":")), encoding="utf-8")
    print(name, len(tb), "points")

def window(t, y, c, half):
    m = np.abs(t - c) < half; return t[m], y[m]

# 1. Momentum dump and image shift: TIC 201521488, S17 QLP, dip 1782.650, dump 1781.79 (pixels: research/stage3/census/LEADS-B137-150-CHECK-2026-12-17.md)
t, y, dumps, col = light(201521488, 17, "KSPSAP_FLUX")
tw, yw = window(t, y, 1782.65, 2.5)
save("dump", 201521488, 17, tw, yw, "A dip right after a thruster firing",
     "TIC 201521488, sector 17, corrected light (QLP). The orange line marks a momentum dump; the blue line is the dip Petrova flagged.",
     [dict(t=1782.65, label="dip", kind="dip")] + [dict(t=d, label="momentum dump", kind="dump") for d in dumps if abs(d - 1782.65) < 2.5])

# 2. Too deep for a planet: TIC 469524265, S77 QLP 3396.631, 316,252 ppm, R* 2.46 (max planet about 6,600 ppm)
t, y, dumps, col = light(469524265, 77)
tw, yw = window(t, y, 3396.631, 2.5)
save("too-deep", 469524265, 77, tw, yw, "A dip a third of the star deep",
     "TIC 469524265, sector 77. The star dims by about 32%. A planet twice Jupiter's size could block at most about 0.7% of this star.",
     [dict(t=3396.631, label="dip", kind="dip")])

# 3. Wrong clock: TIC 22698381, S13 QLP 1678.235; catalogue period 10.112 d, the star's eclipses repeat every 1.685 d (one sixth)
t, y, dumps, col = light(22698381, 13)
T0, P = 3105.7330975512173, 10.112175296082365
ecl = [T0 + n * P for n in range(int((t.min() - T0) / P) - 1, int((t.max() - T0) / P) + 2) if t.min() <= T0 + n * P <= t.max()]
save("wrong-clock", 22698381, 13, t, y, "Eclipses the clock did not expect",
     "TIC 22698381, sector 13, whole sector. Grey lines: where the catalogue clock (10.11 days) puts the eclipses. The star's real eclipses come every 1.69 days.",
     [dict(t=1678.235, label="dip", kind="dip")] + [dict(t=e, label="expected eclipse", kind="eclipse") for e in ecl])

# 4. Shared-time moment: Sector 34, BTJD 2247.3 to 2247.9, 29 Census stars dip at once (L11). Three of them, different stars.
for name, tic in (("shared-c", 178152545),):
    t, y, dumps, col = light(tic, 34, prefer="tess-spoc")
    tw, yw = window(t, y, 2247.6, 1.5)
    save(name, tic, 34, tw, yw, f"TIC {tic}, sector 34", "Same three days as the other two plots (TESS-SPOC light). Blue line: BTJD 2247.6, when 29 Census stars dipped together.",
         [dict(t=2247.6, label="shared moment", kind="dip")] + [dict(t=d, label="momentum dump", kind="dump") for d in dumps if abs(d - 2247.6) < 2.5])

# 5. Dips that keep time: TIC 5343763, sector 99 QLP. Deep eclipses (9%) at the clock's primary and secondary (masked); a second set of
# shallow dips (1.6 to 2.3%) at 4052.97, 4065.44, 4069.60 = every 4.17 d (half the 8.33 d period), at quarter phases; Petrova flagged 4065.433 and 4069.600.
t, y, dumps, col = light(5343763, 99)
save("repeat", 5343763, 99, t, y, "Small dips that keep time",
     "TIC 5343763, sector 99, whole sector. The deep dips are the pair's own eclipses (hidden before the search). Blue: the two small dips Petrova flagged. Grey: a third small dip, earlier, 12.5 days (three half-periods) before.",
     [dict(t=4065.433, label="flagged dips", kind="dip"), dict(t=4069.600, label="flagged dips", kind="dip"), dict(t=4052.97, label="same rhythm", kind="eclipse")])

# 6. Quarter-phase hump of a close binary: TIC 257687262 (HD 32124, known eclipsing binary), sector 32, dip 2178.013, binary period 3.83 d (L9).
t, y, dumps, col = light(257687262, 32)
tw, yw = window(t, y, 2178.013, 4)
save("quadrature", 257687262, 32, tw, yw, "A dip between the eclipses of a close pair",
     "TIC 257687262 (HD 32124), sector 32. The two stars are so close they are stretched; their light rises and falls between eclipses. Blue: the dip Petrova flagged, a quarter of an orbit after an eclipse.",
     [dict(t=2178.013, label="dip", kind="dip")])

# 7. Right after a data gap: TIC 283950549, sector 65 QLP, dip 3076.441 (OPEN5 check, closed as a gap-edge ramp).
t, y, dumps, col = light(283950549, 65)
tw, yw = window(t, y, 3076.441, 3)
save("gap-edge", 283950549, 65, tw, yw, "A dip that starts where the data starts again",
     "TIC 283950549, sector 65 (QLP). The light stops, then restarts low and climbs for a day. Blue: the dip Petrova flagged.",
     [dict(t=3076.441, label="dip", kind="dip")])

# 4b. The 29 stars of the sector 34 shared moment, averaged (median of each star's normalised light, 30-minute bins, BTJD 2245.6 to 2249.6).
import pandas as pd
EV = pd.concat([pd.read_csv(f) for f in glob.glob("data/census/l11/ev_c_census*.csv")])
S = sorted(set(EV[(EV.sector == 34) & EV.center.between(2247.3, 2247.9)].tic.astype(int)))
grid = np.arange(2245.6, 2249.6, 1 / 48); stack = []
for tic in S:
    try:
        t, y, dumps, col = light(tic, 34, prefer="tess-spoc")
    except Exception: continue
    m = np.abs(t - 2247.6) < 2.1
    if m.sum() < 50: continue
    k = np.floor((t[m] - grid[0]) * 48).astype(int); row = np.full(len(grid), np.nan)
    for i in np.unique(k):
        if 0 <= i < len(grid): row[i] = np.median(y[m][k == i])
    stack.append(row / np.nanmedian(row))
stack = np.array(stack); med = np.nanmedian(stack, 0); ok = np.isfinite(med)
print("stack: stars", len(S), "used", len(stack))
save("shared-stack", 0, 34, grid[ok], med[ok], f"All {len(stack)} stars, averaged",
     f"The middle value of {len(stack)} Census stars' light, sector 34, every 30 minutes. Their own noise averages away; what they share remains.",
     [dict(t=2247.6, label="shared moment", kind="dip")] + [dict(t=d, label="momentum dump", kind="dump") for d in dumps if abs(d - 2247.6) < 2])
