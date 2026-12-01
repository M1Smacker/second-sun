r"""T174, second version. The first (reproduce_items.py) STOPPED at 7:36 pm: real held items matched 63.9%, under the 80% limit. That result stays.
Cause: it never opened SAP light. Every untouched SAP item was unmatched, and real held standard-light items matched 543 of 543. The only change here is how SAP items are opened:
through Petrova's own SAP loader (sap_twin, which the workers already set up). The match rule and the 80% limit are the same, and they are committed again before this run.

T174: can each possible item be made again exactly as it was judged? (written before any result). It prints totals only, makes no picture and chooses nothing.
The light is made the way Petrova searched it: the loader, planet, safe windows and mask. T173's compare.masked does this and matched x4_faint.prep in 132 of 132 cases (dips only).
Planted bumps were not covered by that check. Their saved events are the check here: the same code adds the planet with the opposite sign, then the search is run upside-down (sign -1).
MATCH RULE: one of the star's files for that product and sector gives an event with its middle within 0.02 days, the same length (within 0.01 h) and strength within 1%.
The planted light also uses every 'P' crossing of its trial, as the 006 test did. A crossing outside the light changes nothing.
Only matched items can be chosen. The share matched is printed for each kind, and for SAP and standard light. If any kind, or either type of light, has under 80%, stop and find the cause before choosing anything.
The list of matches is saved as data/t174/reproduced-2.json and never shown. Run: .venv\Scripts\python.exe -B -u -X utf8 research\stage3\t174\reproduce_items_2.py <workers>"""
import collections, glob, json, os, pathlib, sys

ROOT = "D:/second-sun"
sys.path.insert(0, f"{ROOT}/research/stage3/t173")
import compare as C

OUT = pathlib.Path(f"{ROOT}/data/t174/reproduced-2.json")


def kind_of(i):
    """A and C are planted; B and D are untouched"""
    return ("C planted, normal light" if i["arm"] == "real" else "A planted, upside-down light") if i["trial"] is not None else ("D real held" if i["arm"] == "real" else "B upside-down fake")


def match(ev, i):
    return any(abs(e["center"] - i["c"]) <= 0.02 and abs(e["dur_h"] - i["dur_h"]) <= 0.01 and abs(e["snr"] - i["snr"]) <= 0.01 * i["snr"] for e in ev)


def job(a):
    tic, sec, prod, trial, arm, plant, items = a
    from astropy.io import fits
    import sap_twin as T
    sign = 1 if arm == "real" else -1
    sap, prod0 = prod.endswith("-SAP"), prod.removesuffix("-SAP")
    best, why, notes = {}, [], collections.Counter()
    for p in sorted(glob.glob(f"{ROOT}/data/{C.G['camp']}/{tic}/*.fits")):
        n = p.lower()
        if ("QLP" if "qlp" in n else "TESS-SPOC" if "tess-spoc" in n else "SPOC") != prod0 or int(fits.getheader(p, 0)["SECTOR"]) != sec:
            continue
        T.MODE["sap"] = sap
        try:
            tf = C.masked(tic, p, [(c, d, sign * depth) for c, d, depth in plant])  # a bump is a planet with the opposite sign
        finally:
            T.MODE["sap"] = False
        if tf is None:
            notes["no light"] += 1
            continue
        ev = C.G["S2"].Prod(*tf, sign).events(4.0)
        for k, i in items:
            if k not in best and match(ev, i):
                best[k] = os.path.basename(p)
            elif k not in best:
                near = [e for e in ev if abs(e["center"] - i["c"]) <= 0.02]
                notes["no event at that time" if not near else "an event there, but a different length or strength"] += 1
    return [(k, best.get(k)) for k, _ in items], notes


def main(workers):
    if OUT.exists():
        sys.exit("already done")
    depth = {(t["campaign"], t["trial"]): t["depth_ppm"] * 1e-6 for t in json.load(open("D:/second-sun-astra/data/astra/006/planet-design.json"))["trials"]}
    pc = json.load(open(f"{ROOT}/data/fable/f2/planet-census.json"))
    cls = {(r["campaign"], int(r["trial"])): r["cat"] for r in json.load(open(f"{ROOT}/data/fable/f1/f1_trial_classes.json"))}
    pool = {(p["camp"], int(p["trial"])) for p in pc if p["inP"] and cls[p["camp"], int(p["trial"])] != "above"}      # the 968 choosing planets
    import multiprocessing as mp
    accepted, total, good, notes, saved, seen_dup = collections.Counter(), collections.Counter(), collections.Counter(), collections.Counter(), [], 0
    for camp in ("g2", "g3"):
        j = json.loads(pathlib.Path(f"{ROOT}/data/t174/items-{camp}.txt").read_text(encoding="utf-8")[7:])
        accepted.update(j["accepted"])
        ok = {(t, arm): v for t, r, f in j["rows"] for arm, v in (("real", r), ("flip", f))}
        cross = collections.defaultdict(list)
        for l in open(f"{ROOT}/data/fable/f2/census-{camp}.jsonl", encoding="utf-8"):
            for x in (json.loads(l)["crossings"] if l.strip() else []):
                if x["kind"] == "P":
                    cross[x["trial"]].append((x["c"], x["d"]))
        use, dup = {}, 0
        for i in j["items"]:
            if i["trial"] is not None and ((camp, i["trial"]) not in pool or ok.get((i["trial"], i["arm"]))):
                continue                                                       # only planets that were not found
            key = json.dumps(i, sort_keys=True)
            dup += key in use
            use[key] = i
        groups = collections.defaultdict(list)
        for key, i in use.items():
            groups[i["star"], i["sec"], i["prod"], i["trial"], i["arm"]].append((key, i))
        jobs = [(s, sec, prod, tr, arm, [] if tr is None else [(c, d, depth[camp, tr]) for c, d in cross[tr]], its) for (s, sec, prod, tr, arm), its in groups.items()]
        with mp.Pool(workers, initializer=C.init, initargs=(camp,)) as pool_:
            for k, (res, nt) in enumerate(pool_.imap_unordered(job, jobs, chunksize=4)):
                notes += nt
                for key, f in res:
                    i = use[key]
                    for key2 in (kind_of(i), "SAP light" if i["prod"].endswith("-SAP") else "standard light"):
                        total[key2] += 1
                        good[key2] += f is not None
                    if f:
                        saved.append(dict(i, camp=camp, file=f, kind=kind_of(i)[0]))
                if k % 100 == 99:
                    print(camp, k + 1, "of", len(jobs), "light curves", flush=True)
        seen_dup += dup
    print("untouched accepted:", dict(accepted), "(must be 174 real and 79 upside-down) | repeated records dropped:", seen_dup)
    print("notes on files without a match:", dict(notes) or "none")
    ok = accepted["real"] == 174 and accepted["flip"] == 79
    for k in sorted(total):
        share = good[k] / total[k]
        ok &= share >= 0.8
        print(f"{'pass' if share >= .8 else 'FAIL'} | {k}: {good[k]} of {total[k]} made again ({100 * share:.1f}%)")
    OUT.write_text(json.dumps(saved), encoding="utf-8")
    print("RESULT:", "PASS" if ok else "STOP: find the cause before choosing anything")


if __name__ == "__main__":
    main(int(sys.argv[1]))
