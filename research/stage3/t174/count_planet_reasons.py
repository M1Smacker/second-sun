r"""T174 step 1c: which checks hold the planted planets back? Totals only. Same method as count_reasons.py, but now the planets part of 023_score.py runs to its end,
and its own identity checks stay on (every planet's result must equal the saved one, or the run stops). Its output file is not written. No light, no pictures.
Counted: the 968 choosing planets of RS-056 that were not found. An event counts if it is the best product's, strength 7 or more, at a planted crossing (the scorer's own match).
A planet is 'near' if at least one of its events was held for ONE reason only. Reasons are counted once per planet.
Run in two processes: .venv\Scripts\python.exe -I -B research\stage3\t174\count_planet_reasons.py g2 (then g3)"""
import collections, pathlib, sys

camp = sys.argv[1]
here = pathlib.Path("D:/second-sun/research/stage3/t174")
txt = (here / "count_reasons.py").read_text(encoding="utf-8")
head = txt[txt.index("FLAGS = ["):txt.index("ranked, flags, periods")]           # the same reason reader, unchanged
P = pathlib.Path("D:/second-sun/research/astra/scripts/023_score.py")
src = P.read_text(encoding="utf-8")


def swap(a, b):
    global src
    assert src.count(a) == 1, a
    src = src.replace(a, b)


swap("            hits = passing(after, star, arm, observed) if strict", "            NOW[:] = [(trial, arm)]\n            hits = passing(after, star, arm, observed) if strict")
swap("                prior = passing(before, star, arm, observed)\n", "                NOW[:] = []\n                prior = passing(before, star, arm, observed)\n")
swap("    O.write_json(", "    return output\n    O.write_json(")
g = {"__name__": "count", "__file__": str(P), "NOW": []}
exec(compile(src, str(P), "exec"), g)
got = collections.defaultdict(list)
exec(head.replace('g["decision"] = watch', ""), globals())


def outer(row, index, *a):
    out = watch(row, index, *a)
    if g["NOW"]:
        got[g["NOW"][0]].append(why[index])
    return out


g["decision"] = outer
out = g["main"](camp, "planets", "V0")
# the planet list is read after the guarded part has finished; if the guard is still on and refuses it, the script stops with an error
import json
pc = json.load(open("D:/second-sun/data/fable/f2/planet-census.json"))
cls = {(r["campaign"], int(r["trial"])): r["cat"] for r in json.load(open("D:/second-sun/data/fable/f1/f1_trial_classes.json"))}
keys = {int(p["trial"]): p["found"] for p in pc if p["camp"] == camp and p["inP"] and cls[camp, int(p["trial"])] != "above"}
res = {r["trial"]: r["real"][0] for r in out["rows"]}
print("COUNT", camp, "planets", len(keys), "found", sum(keys.values()), "| the scorer agrees on", sum(res.get(t, False) == f for t, f in keys.items()))
for arm, lab in (("real", "planets"), ("flip", "planted bumps")):
    ok = {r["trial"]: r[arm][0] for r in out["rows"]}
    ev = {t: [w for w in got.get((t, arm), []) if w[0] not in ("1A", "1L", "1B")] for t in keys if not ok.get(t)}
    ev = {t: w for t, w in ev.items() if w}
    near = {t: {x[1][0] for x in w if len(x[1]) == 1} for t, w in ev.items()}
    n = collections.Counter(r for v in near.values() for r in v)
    print("COUNT", camp, lab, "not found, with a held event:", len(ev), "| with an event held for ONE reason only:", sum(bool(v) for v in near.values()), dict(n.most_common()))
