r"""FIX 109 check (Claude, 1 Dec 2026): are dips shallower in QLP light than in SPOC light? Committed before any light was opened for it.
WHY: Huang et al. 2020 (section IV) says QLP's smallest aperture (1.75 pixels) underestimates signals for many stars. QLP note 004 says
that QLP changed size at T 6.5, 8.5 and 11.5, with the smallest above 11.5. From Sector 94, QLP uses TGLC (3 x 3 pixels). Our bench
plants full-depth dips in both products. If QLP dips are really shallower, QLP planets are too easy in our bench, and P may be too high.
METHOD: design stars only, no G1 or hold-out; T175 example stars are left out without being named. For star-sectors with QLP and SPOC
(2-minute or TESS-SPOC) light: the frozen loader, the frozen safe windows for QLP, and the same times (average 2-minute points over one QLP
exposure; otherwise the nearest point within 0.6 of an exposure). Cut eclipses with the frozen mask on the SPOC light. On cut points more than
5 scatters below normal in SPOC (at least 5 points), ratio = the slope through zero of QLP's drop against SPOC's. Keep 0.2 to 5. SPOC
PDCSAP is corrected for light outside the aperture and from nearby stars. QLP adds back the expected star light.
Up to 120 star-sectors in each group, in a fixed hash order. Groups: T under 8.5 | 8.5 to 11.5 | 11.5 to 14, each in Sectors 1 to 93 and from 94.
Take the middle of each star's ratios, then the middle of the stars, with 4,000 whole-star bootstraps (seed 2026120109). Under 15 stars = NOT TESTED.
DECISION (T 11.5 to 14, Sectors 1 to 93): whole interval below 0.97 = QLP dips ARE SHALLOWER, so the bench needs a correction in a NEW version and
P on faint stars is likely too high. Whole interval inside 0.97 to 1.03 = NO IMPORTANT DIFFERENCE. Anything else = UNCLEAR. Nothing is re-scored here.
LIMITS: SPOC may have its own errors; eclipses are deeper than planet dips; wrong TIC magnitudes change QLP depths in both directions.
Run g2, then g3, then report: .venv\Scripts\python.exe -I -B research\stage3\rs054\qlp_depth.py <g2|g3|report>"""
import collections, csv, glob, hashlib, json, pathlib, sys
import numpy as np

ROOT = "D:/second-sun"
OUT = pathlib.Path(f"{ROOT}/data/qlp-depth-2026-12-01")
sys.path.insert(0, f"{ROOT}/research/stage3/t176")
from step_a import frozen, mad, rel_depth, summary

BANDS = (("under 8.5", 0, 8.5), ("8.5 to 11.5", 8.5, 11.5), ("11.5 to 14", 11.5, 14))
CAP = 120


def at_times(tq, t, f, cad_q, cad):
    out = np.full(len(tq), np.nan)
    if cad < 2.5 and cad_q > 2.5:
        h = cad_q / 2880
        lo, hi = np.searchsorted(t, tq - h), np.searchsorted(t, tq + h)
        need = max(1, int(0.6 * cad_q / cad))
        for i, (a, b) in enumerate(zip(lo, hi)):
            if b - a >= need:
                out[i] = f[a:b].mean()
    else:
        j = np.searchsorted(t, tq).clip(1, len(t) - 1)
        j = np.where(np.abs(t[j - 1] - tq) < np.abs(t[j] - tq), j - 1, j)
        ok = (np.abs(t[j] - tq) < 0.6 * cad_q / 1440) & (abs(cad - cad_q) < 0.2 * cad_q)      # only the same exposure length
        out[ok] = f[j[ok]]
    return out


def run(camp):
    res = OUT / f"rows-{camp}.json"
    if res.exists():
        sys.exit("already measured")
    mag = {}
    with open(f"{ROOT}/targets/r1_targets.csv", encoding="utf-8-sig") as f:
        for r in csv.DictReader(l for l in f if not l.startswith("#")):
            if r["list"] in ("g2", "g3") and r["design_seen"] == "1":
                mag.setdefault(int(r["tic"]), (r["list"], float(r["tmag"])))          # each star counts once
    hidden = {int(json.load(open(p))["star"]) for p in glob.glob(f"{ROOT}/data/t175/truth-*.json")}
    G = frozen(camp)
    S2, A, PM = G["S2"], G["A"], G["PM"]
    from astropy.io import fits
    stars = sorted((t for t, (c, _) in mag.items() if c == camp and t not in hidden), key=lambda t: hashlib.sha256(f"FIX109|{t}".encode()).hexdigest())
    count, rows, why = collections.Counter(), [], collections.Counter()
    for tic in stars:
        band = next((b for b, lo, hi in BANDS if lo <= mag[tic][1] < hi), None)
        if band is None:
            continue
        by = collections.defaultdict(dict)
        for p in sorted(glob.glob(f"{ROOT}/data/{camp}/{tic}/*.fits")):
            n = p.lower()
            by[fits.getheader(p, 0).get("SECTOR")]["QLP" if "qlp" in n else "TESS-SPOC" if "tess-spoc" in n else "SPOC"] = p
        for sec in sorted((s for s in by if s), key=lambda s: hashlib.sha256(f"FIX109|{tic}|{s}".encode()).hexdigest()):
            key = band, "94 on" if sec >= 94 else "1 to 93"
            ref = by[sec].get("SPOC") or by[sec].get("TESS-SPOC")
            if "QLP" not in by[sec] or not ref or count[key] >= CAP // 2:                # half from each campaign
                continue
            try:
                t, f, _, info = S2.load(by[sec]["QLP"], info=True)
                _, cam, ccd = A.head(pathlib.Path(by[sec]["QLP"]))
                nbw, nn = A.neighbour_windows(sec, cam, ccd, tic)
                own = next(iter(glob.glob(f"{ROOT}/data/{camp}/{tic}/tess*-s{sec:04d}-{tic:016d}-*_lc.fits")), None)
                k = S2.in_windows(t, S2.good_windows(own)) if own else (S2.in_windows(t, nbw) if nn >= 2 else np.zeros(len(t), bool))
                t, f = t[k], f[k]
                tr, fr, _, ir = S2.load(ref, info=True)
                if len(t) < 200 or len(tr) < 200:
                    why["too little light"] += 1
                    continue
                o = np.argsort(tr)
                s = at_times(t, tr[o], fr[o], info["cadence_min"], ir["cadence_min"])
                k = np.isfinite(s)
                if k.sum() < 200:
                    why["too few shared times"] += 1
                    continue
                t, f, s = t[k], f[k] / np.median(f[k]), s[k] / np.median(s[k])
                keep = np.isin(t, PM.mask_runs(t, s, A.PER.get(tic, []), tic)[0])
                d = rel_depth(s[~keep], f[~keep], mad(s[keep])) if keep.sum() >= 100 else None
                if d is None:
                    why["no usable eclipse"] += 1
                    continue
                count[key] += 1
                rows.append(dict(tic=tic, band=band, era=key[1], ref=ir["product"], d=d))
            except Exception as e:
                why[f"error {type(e).__name__}"] += 1
    OUT.mkdir(parents=True, exist_ok=True)
    res.write_text(json.dumps(dict(rows=rows, why=why)), encoding="utf-8")
    print(camp, "measured; no result is printed here")


def report():
    both = [json.loads((OUT / f"rows-{c}.json").read_text(encoding="utf-8")) for c in ("g2", "g3")]
    rows = both[0]["rows"] + both[1]["rows"]
    print("left out:", dict(collections.Counter(both[0]["why"]) + collections.Counter(both[1]["why"])))
    print("QLP depth / SPOC depth (1 = the same)")
    for era in ("1 to 93", "94 on"):
        for band, _, _ in BANDS:
            R = [r for r in rows if r["era"] == era and r["band"] == band]
            stars = collections.defaultdict(list)
            for r in R:
                stars[r["tic"]].append(r["d"])
            if len(stars) < 15:
                print(f"  Sectors {era}, T {band}: NOT TESTED ({len(stars)} stars)")
                continue
            m, lo, hi, n = summary(stars, seed=2026120109)
            v = np.array([np.median(x) for x in stars.values()])
            tag = ""
            if (era, band) == ("1 to 93", "11.5 to 14"):
                tag = "  <== MAIN: " + ("QLP DIPS ARE SHALLOWER" if hi < 0.97 else "NO IMPORTANT DIFFERENCE" if lo > 0.97 and hi < 1.03 else "UNCLEAR")
            print(f"  Sectors {era}, T {band}: middle {m:.3f} ({lo:.3f} to {hi:.3f}); half of the stars are between {np.quantile(v, .25):.2f} and {np.quantile(v, .75):.2f}; "
                  f"{n} stars, {len(R)} star-sectors, compared with {dict(collections.Counter(r['ref'] for r in R))}{tag}")


if __name__ == "__main__":
    report() if sys.argv[1] == "report" else run({"g2": "g2", "g3": "g3"}[sys.argv[1]])
