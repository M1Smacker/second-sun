r"""RS-059 (Claude, 1 Dec 2026): could a changing star mixed into the target's light cause its slow wiggles? Committed before any crowding number was read for it.
WHY: this is the main reason left to build light from pixels (T176 step B). RS-057 was almost blind to it. Reads file headers (CROWDSAP) and saved numbers only.
IDEA: let c be the target's share of the light (CROWDSAP, SPOC-type files). To make a wiggle of size w (relative to the target), ALL the other light
 together must change by V = w * c / (1 - c). w = sqrt(N^2 - L^2), from RS-056: N is the lowest 10-hour noise of the star-sector, L its physical limit.
 Use only T 12 to 14 targets where c is known. Take the middle V of each star.
YARDSTICK: how much real stars wiggle: the 90% point of the 10-hour noise of all RS-057 comparison stars (middle for each star, T under 11, so
 photon noise is small). Those are eclipsing binaries, probably livelier than ordinary neighbours, so this yardstick favours blends.
RULE: f = the share of target stars with V at or under the yardstick (one light source has to make all of the wiggle).
 f under 25% -> BLENDS ARE UNLIKELY TO BE THE MAIN CAUSE; step B stays on hold.  f 50% or more -> BLENDS ARE POSSIBLE; design a small pixel check.
 In between -> UNCLEAR, step B stays on hold. Fewer than 15 target stars or 50 yardstick stars -> NOT TESTED.
LIMITS: a very lively neighbour (for example a pulsating star) can break the yardstick. CROWDSAP is for the SPOC aperture, but N may come from QLP.
 The sample has SPOC-type light, so QLP-only targets are not covered. The catalogue can miss faint neighbours. No P, filter or old verdict changes.
Run: .venv\Scripts\python.exe -I -B research\stage3\rs059\blend_bound.py selftest | report"""
import collections, csv, glob, json, math, sys
import numpy as np

ROOT = "D:/second-sun"
sys.path.insert(0, f"{ROOT}/research/stage3/rs057")
import camera_or_star as C


def need(N, L, c):
    return math.sqrt(max(N * N - L * L, 0)) * c / (1 - c) if c < 1 else math.inf


def decide(f, n, m):
    return "NOT TESTED" if n < 15 or m < 50 else "BLENDS ARE UNLIKELY TO BE THE MAIN CAUSE" if f < .25 else "BLENDS ARE POSSIBLE" if f >= .5 else "UNCLEAR"


def selftest():
    chk = [abs(need(5, 3, .5) - 4) < 1e-12, abs(need(5, 3, .8) - 16) < 1e-9, need(2, 3, .5) == 0, need(1, 0, 1.0) == math.inf,
           [decide(.2, 20, 60), decide(.5, 20, 60), decide(.3, 20, 60), decide(.2, 14, 60), decide(.2, 20, 49)] ==
           ["BLENDS ARE UNLIKELY TO BE THE MAIN CAUSE", "BLENDS ARE POSSIBLE", "UNCLEAR", "NOT TESTED", "NOT TESTED"]]
    # 100 ppm of target light changing by 10% in a neighbour with a quarter of the light: wiggle = 0.1 * 0.25 / 0.75
    chk.append(abs(need(0.1 * 0.25 / 0.75, 0, .75) - 0.1) < 1e-12)
    print("checks passed:", sum(chk), "of", len(chk))
    sys.exit(0 if all(chk) else 1)


def report():
    from astropy.io import fits
    _, _, _, des = C.sample()
    _, mag, _, _ = C.sample()
    tm = {}
    with open(f"{ROOT}/targets/r1_targets.csv", encoding="utf-8-sig") as f:
        for r in csv.DictReader(l for l in f if not l.startswith("#")):
            if int(r["tic"]) in des and r["design_seen"] == "1":
                tm[int(r["tic"])] = float(r["tmag"])
    V, W, share, skipped = collections.defaultdict(list), collections.defaultdict(list), collections.defaultdict(list), 0
    for camp in ("g2", "g3"):
        for x in json.loads((C.L.OUT / f"rows-{camp}.json").read_text(encoding="utf-8"))["rows"]:
            t = x["tic"]
            if t not in des or not 12 <= mag.get(t, 0) < 14:
                continue
            best = min(((d["n"]["10"], d["lim"]["10"]) for d in x.get("L1", {}).values() if np.isfinite(d["n"]["10"]) and d["n"]["10"] > 0), default=None)
            c = None
            for p in sorted(glob.glob(f"{ROOT}/data/{camp}/{t}/*.fits")):
                if "qlp" not in p.lower() and fits.getheader(p, 0).get("SECTOR") == x["sec"]:
                    c = fits.getheader(p, 1).get("CROWDSAP")
                    if c is not None:
                        break
            if best is None or c is None or not 0 < c <= 1:
                skipped += 1
                continue
            V[t].append(need(*best, c))
            W[t].append(best[0])
            share[t].append(c)
    quiet = collections.defaultdict(list)
    for camp in ("g2", "g3"):
        for s in json.loads((C.OUT / f"series-{camp}.json").read_text(encoding="utf-8"))["rows"]:
            if tm.get(s["tic"], 99) < 11:
                quiet[s["tic"]].append(s["s"])
    q = np.array([np.median(v) for v in quiet.values()])
    y = float(np.quantile(q, .9))
    v = np.array([np.median(x) for x in V.values()])
    f = float((v <= y).mean())
    print(f"target stars {len(v)} ({sum(map(len, V.values()))} star-sectors; {skipped} left out); middle 10 h noise {1e6 * np.median([np.median(x) for x in W.values()]):.0f} ppm; "
          f"middle share of the light that is the target's {np.median([np.median(x) for x in share.values()]):.3f}")
    print(f"yardstick: {len(q)} stars of T under 11; middle {1e6 * np.median(q):.0f} ppm, 90% point {1e6 * y:.0f} ppm")
    print(f"all the neighbours' light together would need to change by: middle {100 * np.median(v):.2f}% (half between {100 * np.quantile(v, .25):.2f}% and {100 * np.quantile(v, .75):.2f}%)")
    print(f"target stars where the yardstick is enough: {(v <= y).sum()} of {len(v)} = {100 * f:.0f}%")
    print("DECISION:", decide(f, len(v), len(q)))


if __name__ == "__main__":
    {"selftest": selftest, "report": report}[sys.argv[1]]()
