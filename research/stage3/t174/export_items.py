r"""T174: the private list of possible items (events set B holds for exactly one reason). Nothing is chosen, no light is opened and no picture is made.
The known scorer (023_score.py, planets, V0) runs unchanged to its end, with its guard and identity checks on; its own output file is not written. Each event is recorded as it is judged.
Untouched events must give 174 real and 79 upside-down accepted over both campaigns (checked by reproduce_items.py).
It prints one RESULT line, which is saved as data/t174/items-<campaign>.txt and never shown.
Run in two processes: .venv\Scripts\python.exe -I -B research\stage3\t174\export_items.py g2 (then g3)"""
import json, pathlib, sys

camp = sys.argv[1]
here = pathlib.Path("D:/second-sun/research/stage3/t174")
txt = (here / "count_reasons.py").read_text(encoding="utf-8")
head = txt[txt.index("FLAGS = ["):txt.index("ranked, flags, periods = ")].replace('g["decision"] = watch', "")     # the same reason reader, unchanged
P = pathlib.Path("D:/second-sun/research/astra/scripts/023_score.py")
src = P.read_text(encoding="utf-8")


def swap(a, b):
    global src
    assert src.count(a) == 1, a
    src = src.replace(a, b)


swap("            hits = passing(after, star, arm, observed) if strict", "            NOW[:] = [(trial, arm, star)]\n            hits = passing(after, star, arm, observed) if strict")
swap("                prior = passing(before, star, arm, observed)\n", "                NOW[:] = []\n                prior = passing(before, star, arm, observed)\n")
swap("    O.write_json(", "    return output\n    O.write_json(")
g = {"__name__": "count", "__file__": str(P), "NOW": [None]}             # [None] = untouched light, judged before the first planet
exec(compile(src, str(P), "exec"), g)
exec(head, globals())
items, accepted = [], {"real": 0, "flip": 0}


def outer(row, index, *a):
    out = watch(row, index, *a)
    if g["NOW"]:
        tier, reasons = why[index]
        key = g["NOW"][0]
        if key is None and out[0]:
            accepted[row["kind"]] += 1
        if not out[0] and len(reasons) == 1:
            items.append(dict(trial=key and key[0], arm=row["kind"], star=int(row["tic"]), sec=int(row["sector"]), prod=str(row["product"]),
                              c=float(row["center"]), dur_h=float(row["dur_h"]), snr=float(row["snr"]), why=reasons[0]))
            assert key is None or (key[1] == row["kind"] and key[2] == int(row["tic"]))
    return out


g["decision"] = outer
out = g["main"](camp, "planets", "V0")
print("RESULT " + json.dumps(dict(camp=camp, accepted=accepted, items=items, rows=[[r["trial"], bool(r["real"][0]), bool(r["flip"][0])] for r in out["rows"]])))
