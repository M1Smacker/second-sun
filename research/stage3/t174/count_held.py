r"""T174 step 1: how many events does Petrova (set B) hold back in untouched design light? Totals only, no pictures, no light opened, nothing written.
It runs the first part of 023_score.py unchanged (its guard, design stars and adopted rules) and stops before any planet is scored.
Check: the accepted events must be 174 real and 79 upside-down, as already published. Otherwise the count is not used.
'Held' = the best product's events with strength 7 or more that set B does not accept.
Run in two processes: .venv\Scripts\python.exe -I -B research\stage3\t174\count_held.py g2 (then g3)"""
import collections, pathlib, sys

camp = sys.argv[1]
P = pathlib.Path("D:/second-sun/research/astra/scripts/023_score.py")
src = P.read_text(encoding="utf-8")
mark = "        fields = ('tic', 'sector', 'camera', 'kind', 'product', 'center', 'dur_h', 'depth_ppm', 'snr',\n"
assert src.count(mark) == 1
src = src.replace(mark, "        return ranked, flags, periods\n" + mark)
g = {"__name__": "count", "__file__": str(P)}
exec(compile(src, str(P), "exec"), g)
ranked, flags, periods = g["main"](camp, "planets", "V0")
n, stars, tops = collections.Counter(), collections.defaultdict(set), collections.Counter()
for i, acc in flags.items():
    e = ranked.loc[i]
    k = (e["kind"], "accepted" if acc[0] else "held")
    n[k] += 1
    stars[k].add(e["tic"])
    if k[1] == "held":
        tops[e["kind"], "strength 7 to 10" if e["snr"] < 10 else "10 to 20" if e["snr"] < 20 else "20 or more"] += 1
for k in sorted(n):
    print("COUNT", camp, *k, n[k], "events on", len(stars[k]), "stars of", len(periods))
for k in sorted(tops):
    print("COUNT", camp, "held", *k, tops[k])
