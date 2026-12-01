r"""T174: the picture numbers for every possible item (reproduced-2.json, the items that could be made again exactly). It chooses nothing, makes no picture and shows nothing.
  build g2 | build g3    one process each (Petrova's code is set up for one campaign). Saves data/t174/panels-<campaign>.json and prints totals by kind only.
draw.py then uses candidates() and make_light(). Those two read only the saved numbers and replace the empty id with the item's private id.
The light is made as in reproduce_items_2.py: the loader (or Petrova's SAP loader), planet or bump, safe windows and mask. Upside-down items (kinds A and B) are turned over last, as Petrova searches them.
T175 example stars are left out without being named. Items without a catalogue eclipse time and length are refused by panels.make and counted."""
import collections, glob, json, os, pathlib, sys

ROOT = "D:/second-sun"
D = pathlib.Path(f"{ROOT}/data/t174")
sys.path[:0] = [f"{ROOT}/research/stage3/t174", f"{ROOT}/research/stage3/t173"]


def key_of(c):
    return json.dumps(c, sort_keys=True)


def candidates():
    hidden = {int(json.load(open(p))["star"]) for p in glob.glob(f"{ROOT}/data/t175/truth-*.json")}          # never printed
    hidden |= {300446210, 267542728, 151267228, 441794509}             # old G2 leads, checked openly in T180
    return [c for c in json.loads((D / "reproduced-2.json").read_text(encoding="utf-8")) if c["star"] not in hidden]


_saved = {}


def make_light(c, item_id):
    if not _saved:
        for camp in ("g2", "g3"):
            _saved.update(json.loads((D / f"panels-{camp}.json").read_text(encoding="utf-8")))
    x = _saved[key_of(c)]                               # a candidate with no saved result is an error, not a skip
    return None if x is None else dict(x, id=item_id)


def group_job(a):
    """all items that share one file, planet and direction"""
    import compare as C
    import panels
    import sap_twin as T
    (camp, star, file, prod, trial, arm), plant, items = a
    sign = 1 if arm == "real" else -1
    T.MODE["sap"] = prod.endswith("-SAP")
    try:
        tf = C.masked(star, f"{ROOT}/data/{camp}/{star}/{file}", [(c, d, sign * depth) for c, d, depth in plant])
    finally:
        T.MODE["sap"] = False
    if tf is None:
        raise RuntimeError("light that could be made before cannot be made now")
    t, f = tf
    f = f if sign == 1 else 2 - f
    t0, P, _ = E["ephem"].by.get(star, [(float("nan"),) * 3])[0]
    wp, ws = E["ephem"].widths.get(star, (float("nan"),) * 2)
    return [(key_of(c), panels.make("", t, f, c["c"], c["dur_h"], t0, P, wp, ws)) for c in items]


E = {}


def start(camp):
    import compare as C
    C.init(camp)
    import pandas as pd
    import stage3_core as S
    E["ephem"] = S.Ephem(pd.read_csv(S.TARGETS, comment="#"), S.eb_widths())


def build(camp):
    out = D / f"panels-{camp}.json"
    if out.exists():
        sys.exit("already built")
    depth = {(t["campaign"], t["trial"]): t["depth_ppm"] * 1e-6 for t in json.load(open("D:/second-sun-astra/data/astra/006/planet-design.json"))["trials"]}
    cross = collections.defaultdict(list)
    for l in open(f"{ROOT}/data/fable/f2/census-{camp}.jsonl", encoding="utf-8"):
        for x in (json.loads(l)["crossings"] if l.strip() else []):
            if x["kind"] == "P":
                cross[x["trial"]].append((x["c"], x["d"]))
    groups = collections.defaultdict(list)
    for c in candidates():
        if c["camp"] == camp:
            groups[camp, c["star"], c["file"], c["prod"], c["trial"], c["arm"]].append(c)
    jobs = [(k, [] if k[4] is None else [(c, d, depth[camp, k[4]]) for c, d in cross[k[4]]], v) for k, v in groups.items()]
    import multiprocessing as mp
    res, n, no = {}, collections.Counter(), collections.Counter()
    kind = {key_of(c): c["kind"] for v in groups.values() for c in v}
    with mp.Pool(1, initializer=start, initargs=(camp,)) as pool:
        for i, r in enumerate(pool.imap_unordered(group_job, jobs, chunksize=2)):
            for k, x in r:
                assert k not in res
                res[k] = x
                n[kind[k]] += 1
                no[kind[k]] += x is None
            if i % 100 == 99:
                print(camp, i + 1, "of", len(jobs), flush=True)
    out.write_text(json.dumps(res), encoding="utf-8")
    print(camp, "items", dict(sorted(n.items())), "| with no usable picture", dict(sorted(no.items())))


if __name__ == "__main__":
    build(sys.argv[2])
