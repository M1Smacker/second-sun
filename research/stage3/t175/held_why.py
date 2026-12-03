r"""T175 follow-up (Claude, 3 Dec 2026, 8:02 pm): which check holds back the planets Petrova saw (best crossing signal 7 or more) but did not keep.
Same planet set as split_losses.py bucket 1. Reads the injection run's tier files (Codex 006, planted arm "1"). Prints counts only, no stars.
Per planet: the strongest real event within half a dip length of a planted crossing; its flag text (or 'no event within reach').
Run: .venv\Scripts\python.exe -I -B research\stage3\t175\held_why.py"""
import collections, csv, glob, json
H = "D:/second-sun/data/fable"; A = "D:/second-sun-astra/data/astra/006"
pc = {(p["camp"], int(p["trial"])): p for p in json.load(open(f"{H}/f2/planet-census.json"))}
cls = {(r["campaign"], int(r["trial"])): r for r in json.load(open(f"{H}/f1/f1_trial_classes.json"))}
best = {}
for camp in ("g2", "g3"):
    for l in open(f"{H}/f2/x4-{camp}.jsonl", encoding="utf-8"):
        if l.strip():
            for x in json.loads(l)["rows"]:
                if x["snr"] is not None:
                    k = camp, int(x["trial"]); best[k] = max(best.get(k, 0), x["snr"])
mag = {}
with open("D:/second-sun/targets/r1_targets.csv", encoding="utf-8-sig") as f:
    for r in csv.DictReader(l for l in f if not l.startswith("#")):
        if r["list"] in ("g2", "g3") and r["design_seen"] == "1":
            mag[r["list"], int(r["tic"])] = float(r["tmag"])
obs = {}
for camp in ("g2", "g3"):
    for fn in glob.glob(f"{A}/planet-*-{camp}/results.jsonl"):
        for l in open(fn, encoding="utf-8"):
            if l.strip():
                d = json.loads(l); obs[camp, int(d["trial"])] = (fn.replace("\\", "/").rsplit("/", 1)[0], d["observed"])
tally = {"bright": collections.Counter(), "faint": collections.Counter()}; n = collections.Counter()
for k, p in pc.items():
    if not (p["inP"] and cls[k]["cat"] != "above" and not p["found"] and best.get(k, 0) >= 7):
        continue
    st = int(cls[k]["star"]); g = "bright" if mag[k[0], st] < 12 else "faint"; n[g] += 1
    folder, cr = obs[k]
    top = None
    for f in glob.glob(f"{folder}/trial-{k[1]}/1/groups/{st}_*.json"):
        for e in json.load(open(f, encoding="utf-8"))["events"]:
            if e["kind"] == "real" and any(abs(e["center"] - c) < max(d / 2, 0.1) for c, d in cr):
                if top is None or e["snr"] > top["snr"]:
                    top = e
    tally[g]["no event within reach" if top is None else f"{top['flags'] or '(no flag)'} | tier {top['tier']}"] += 1
for g in ("bright", "faint"):
    print(f"{g}: {n[g]} planets seen (signal 7+) then not kept")
    for why, c in tally[g].most_common():
        print(f"  {c:4d} {100*c/n[g]:5.1f}%  {why}")

# part 2: for "(no flag) | tier 2" events, which yes/no fields are set (what else demotes them)
print("\n(no flag) tier 2, bright and faint together: fields that are true or set")
cnt = collections.Counter(); m = 0
for k, p in pc.items():
    if not (p["inP"] and cls[k]["cat"] != "above" and not p["found"] and best.get(k, 0) >= 7):
        continue
    st = int(cls[k]["star"]); folder, cr = obs[k]; top = None
    for f in glob.glob(f"{folder}/trial-{k[1]}/1/groups/{st}_*.json"):
        for e in json.load(open(f, encoding="utf-8"))["events"]:
            if e["kind"] == "real" and any(abs(e["center"] - c) < max(d / 2, 0.1) for c, d in cr):
                if top is None or e["snr"] > top["snr"]:
                    top = e
    if top and not top["flags"] and top["tier"] == "2":
        m += 1
        for f_ in ("c5", "second_product", "qlp_only_star", "ecl_overlap", "repeater", "step", "ramp", "dominated", "burst", "flipmatch", "gap_dump", "recovered"):
            if top.get(f_) is True: cnt[f_] += 1
        cnt[f"snr<{'7' if top['snr']<7 else '7+'}"] += 1
        cnt[f"repeat_n={min(top.get('repeat_n',0),3)}"] += 1
print(f"  {m} events:", dict(cnt.most_common()))
