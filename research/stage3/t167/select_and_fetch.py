r"""T167: choose the items (seeded), estimate the download, then fetch the cutouts. Rules: T167-PREREG-2026-11-30.md (written first).
--plan   choose the items, print counts and the size estimate, save data/t167/plan.json (private, star ids; never in the repo)
--fetch  download the cutouts (2 at a time, each saved whole) into data/t167/cutouts/. It stops at 10 GB and can be restarted.
Run: .venv\Scripts\python.exe -I -B -u research\stage3\t167\select_and_fetch.py --plan"""
import collections, concurrent.futures as cf, csv, glob, io, json, math, os, random, re, sys, time, urllib.request, zipfile
import numpy as np
from astropy.io import fits

D = "D:/second-sun/data"
A = D + "/astra/031"
OUT = D + "/t167"
TYPES = {"step", "dump", "gap_edge", "ramp", "dominated"}
LIMIT = {"g2": dict(P=100, K=80, O=80, B=60), "g3": dict(P=10 ** 6, K=40, O=40, B=40)}
CAP = 10e9
load = lambda p: json.load(open(p, encoding="utf-8"))


def frames(sec):
    """Full-frame images per sector, rounded up: 30-minute to sector 26, 10-minute to 55, 200-second from 56."""
    return 1350 if sec <= 26 else 4050 if sec <= 55 else 12200


def bytes_est(sec):
    return frames(sec) * (121 * 24 + 60) + 1e6      # six 4-byte planes per pixel plus the table columns, not compressed


def header(c, star):
    for p in sorted(glob.glob(f"{D}/{c}/{star}/*.fits")):
        try:
            h = fits.getheader(p, 0)
            r, d, m = h.get("RA_OBJ"), h.get("DEC_OBJ"), h.get("TESSMAG")
            if all(x is not None and np.isfinite(x) for x in (r, d, m)):
                return float(r), float(d), float(m)
        except Exception:
            continue
    return None


def plan():
    rad = {}
    for r in csv.DictReader(open("D:/second-sun/targets/host_radii_g2_g3.csv", encoding="utf-8-sig")):
        try:
            x = float(r["radius_rsun"])
            if math.isfinite(x) and x > 0:
                rad[(r["set"], int(r["tic"]))] = x
        except ValueError:
            pass
    import pandas as pd
    t = pd.read_csv("D:/second-sun/targets/r1_targets.csv", comment="#")
    fenced = {int(x.tic) for x in t.itertuples() if x.list == "g1" or (x.list in ("g2", "g3") and x.design_seen == 0)}
    design = {(x.list, int(x.tic)) for x in t.itertuples() if x.design_seen == 1} - {(c, s) for c in ("g2", "g3") for s in fenced}
    rng = random.Random(2026113003)
    items, pool_n, left = [], {}, collections.Counter()
    for c in ("g2", "g3"):
        groups = collections.defaultdict(list)
        ev = load(f"{A}/scored/choosing-{c}-B.json")["candidates"]
        mom = {}
        kc = sorted([e for e in ev if e["kind"] == "real"], key=lambda e: (e["sector"], e["camera"], e["center"]))
        last = {}
        for e in kc:                                           # moments as in known_fakes_count.py, over every K candidate below
            pass
        for e in ev:
            fl = {k for k, v in e["holds"][0].items() if v is True}
            if e["options"][0] or e["snr"] < 7 or not fl & TYPES:
                continue
            g = "K" if fl & {"known", "common"} else "O"
            if e["kind"] == "flip":
                if g == "K":
                    continue
                g = "B"
            groups[g].append(dict(c=c, g=g, star=int(e["tic"]), sec=int(e["sector"]), cam=int(e["camera"]), t=float(e["center"]), d=e["dur_h"] / 24, depth=None))
        for x in sorted(groups["K"], key=lambda x: (x["sec"], x["cam"], x["t"])):
            k = (x["sec"], x["cam"])
            mom[id(x)] = last[k][1] if k in last and x["t"] - last[k][0] <= 0.25 else len(mom) + 1
            last[k] = (x["t"], mom[id(x)])
        rec = {r["trial"]: r for r in load(f"{A}/records/choosing-{c}.json")}
        held = set()
        for r in load(f"{A}/scored/choosing-{c}-B.json")["rows"]:
            dep, R = rec[r["trial"]]["depth_ppm"], rad.get((c, r["star"]))
            types = any({k for k, v in h.items() if v is True} & TYPES for h in r["real_holds"])
            if types and r["real_found"] and not r["real"][0] and (R is None or dep <= 1e6 * min(1.0, (0.2009 / R) ** 2)):
                held.add(r["trial"])
        best = {}
        for l in open(f"{D}/fable/f2/x4-{c}.jsonl", encoding="utf-8"):
            if l.strip():
                j = json.loads(l)
                for x in j["rows"]:
                    if x["trial"] in held and x["snr"] is not None and x["snr"] >= 7 and (x["trial"] not in best or x["snr"] > best[x["trial"]][0]):
                        best[x["trial"]] = (x["snr"], j["star"], x)
        for trial, (snr, star, x) in best.items():
            groups["P"].append(dict(c=c, g="P", star=int(star), sec=int(x["sec"]), cam=None, t=float(x["c"]), d=float(x["d"]), depth=float(x["depth"])))
        for g in ("P", "K", "O", "B"):
            pool = [x for x in groups[g] if (c, x["star"]) in design]
            left["not a design star"] += len(groups[g]) - len(pool)
            pool_n[c, g] = len(pool)
            rng.shuffle(pool)
            seen, per, pm, n = set(), collections.Counter(), collections.Counter(), 0
            for x in pool:
                if n >= LIMIT[c][g]:
                    break
                if (x["star"], x["sec"]) in seen or per[x["star"]] >= 3 or (g == "K" and pm[mom[id(x)]] >= 2):
                    continue
                h = header(c, x["star"])
                if h is None:
                    left[f"no position or magnitude ({g})"] += 1
                    continue
                seen.add((x["star"], x["sec"])); per[x["star"]] += 1
                if g == "K":
                    pm[mom[id(x)]] += 1
                x.update(ra=h[0], dec=h[1], tmag=h[2])
                items.append(x); n += 1
            print(f"{c} {g}: pool {pool_n[c, g]}, chosen {n}")
    ids = rng.sample(range(100000, 999999), len(items))
    for x, i in zip(items, ids):
        x["id"] = i
    cut = {(x["star"], x["sec"]): x for x in items}
    est = sum(bytes_est(s) for _, s in cut)
    print("left out:", dict(left))
    print(f"items {len(items)}, distinct cutouts {len(cut)}, saturated stars (Tmag under 6.8) {sum(x['tmag'] < 6.8 for x in cut.values())}")
    print("cutouts by cadence:", dict(collections.Counter("30 min" if s <= 26 else "10 min" if s <= 55 else "200 s" for _, s in cut)))
    print(f"size estimate before compression: {est / 1e9:.2f} GB (limit {CAP / 1e9:.0f} GB)")
    os.makedirs(OUT, exist_ok=True)
    json.dump(dict(items=items, est_bytes=est), open(OUT + "/plan.json", "w"))
    print("PLAN OK" if est <= CAP else "STOP: the estimate is over the 10 GB limit; nothing may be downloaded")


def fetch():
    plan_ = load(OUT + "/plan.json")
    if plan_["est_bytes"] > CAP:
        sys.exit("STOP: estimate over the limit")
    cuts = {}
    for x in plan_["items"]:
        cuts.setdefault((x["star"], x["sec"]), x)
    os.makedirs(OUT + "/cutouts", exist_ok=True)
    total = [sum(os.path.getsize(p) for p in glob.glob(OUT + "/cutouts/*.zip"))]
    res = collections.Counter()

    def one(k):
        x = cuts[k]
        p = f"{OUT}/cutouts/{k[0]}_{k[1]}.zip"
        if os.path.exists(p):
            return "already here"
        if total[0] >= CAP:
            return "not fetched: 10 GB reached"
        u = f"https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra={x['ra']}&dec={x['dec']}&y=11&x=11&units=px&sector={k[1]}"
        for a in range(4):
            try:
                r = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=600)
                b = r.read()
                total[0] += len(b)
                z = zipfile.ZipFile(io.BytesIO(b))
                if not [n for n in z.namelist() if n.endswith(".fits")]:
                    return "no light in this sector"
                with open(p + ".part", "wb") as f:
                    f.write(b)
                os.replace(p + ".part", p)
                return "fetched"
            except Exception as e:
                err = type(e).__name__
                time.sleep(20 * (a + 1))
        return "failed " + err
    t0 = time.time()
    with cf.ThreadPoolExecutor(2) as ex:
        for i, r in enumerate(ex.map(one, sorted(cuts))):
            res[r] += 1
            if i % 20 == 0:
                print(f"{i + 1} of {len(cuts)}, {total[0] / 1e9:.2f} GB so far, {(time.time() - t0) / 60:.0f} min, {dict(res)}", flush=True)
    print(f"DONE {dict(res)}; {total[0] / 1e9:.2f} GB transferred including this run and files already here; {(time.time() - t0) / 60:.0f} min")


if __name__ == "__main__":
    plan() if "--plan" in sys.argv else fetch() if "--fetch" in sys.argv else sys.exit(__doc__)
