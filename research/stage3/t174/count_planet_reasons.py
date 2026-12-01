r"""T174 step 1c: which checks hold the planted planets back? Totals only. Same method as count_reasons.py, but now the planets part of 023_score.py runs to its end,
and its own identity checks stay on (every planet's result must equal the saved one, or the run stops). Its output file is not written. No light, no pictures.
Counted: the 968 choosing planets of RS-056 that were not found. An event counts if it is the best product's, strength 7 or more, at a planted crossing (the scorer's own match).
A planet is 'near' if at least one of its events was held for ONE reason only. Reasons are counted once per planet.
Run in two processes (g2, then g3); keep only the RESULT line in data/t174/reasons-CAMPAIGN.txt, then run join_planet_reasons.py. It prints the totals."""
import collections, pathlib, sys

camp = sys.argv[1]
here = pathlib.Path("D:/second-sun/research/stage3/t174")
txt = (here / "count_reasons.py").read_text(encoding="utf-8")
head = txt[txt.index("FLAGS = ["):txt.index("ranked, flags, periods = ")].replace('g["decision"] = watch', "")      # the same reason reader, unchanged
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
exec(head, globals())


def outer(row, index, *a):
    out = watch(row, index, *a)
    if g["NOW"]:
        got[g["NOW"][0]].append(why[index])
    return out


g["decision"] = outer
out = g["main"](camp, "planets", "V0")
# The guarded part opens no planet list: the guard refused that at 6:56 pm, and it stays on. Its results go to standard output, and join_planet_reasons.py reads the list in its own process.
import json
print("RESULT " + json.dumps(dict(camp=camp, rows=[[r["trial"], bool(r["real"][0]), bool(r["flip"][0])] for r in out["rows"]],
                                  events=[[t, arm, [[w[0], w[1]] for w in ws]] for (t, arm), ws in got.items()])))
