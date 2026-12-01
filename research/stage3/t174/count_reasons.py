r"""T174 step 1b: which checks hold the events back? Totals only, same method and checks as count_held.py (174 real and 79 upside-down must be accepted). No light, no pictures, nothing written.
The frozen decision runs unchanged; this only reads the flags it passes to tier_of on its first call (set B), so 'dominated' and the known-event flag are included.
An event can have several reasons. 'only' = that reason is the only one. 'cannot be explained' must be 0.
Run in two processes: .venv\Scripts\python.exe -I -B research\stage3\t174\count_reasons.py g2 (then g3)"""
import collections, pathlib, sys

camp = sys.argv[1]
P = pathlib.Path("D:/second-sun/research/astra/scripts/023_score.py")
src = P.read_text(encoding="utf-8")
mark = "        fields = ('tic', 'sector', 'camera', 'kind', 'product', 'center', 'dur_h', 'depth_ppm', 'snr',\n"
assert src.count(mark) == 1
g = {"__name__": "count", "__file__": str(P)}
exec(compile(src.replace(mark, "        return ranked, flags, periods\n" + mark), str(P), "exec"), g)
FLAGS = ["gap_dump", "flipmatch", "c5", "ecl_overlap", "repeater", "orbit_lock", "step", "ramp", "dominated", "too_deep", "flare", "p1_veto"]
NAMES = dict(gap_dump="gap, dump or known spacecraft event", flipmatch="upside-down twin", c5="eclipse phase", ecl_overlap="eclipse overlap", repeater="repeats", orbit_lock="orbit lock",
             step="step", ramp="ramp", dominated="deeper dip nearby", too_deep="too deep", flare="flare shape", p1_veto="1-day veto (p1)")
why, orig = {}, g["decision"]
yes = lambda v: v is not None and v == v and bool(v)


def watch(row, index, rivals, intervals, cap, tier_of):
    seen = []

    def tier(e):
        t = tier_of(e)
        if not seen:
            c = e.get("common")
            r = [NAMES[k] for k in FLAGS if yes(e.get(k))]
            if yes(e["burst"]) if c is None or c != c else yes(c):
                r.append("shared moment")
            if t == "3":
                r.append("second product disagrees")
            seen.append((t, r))
        return t

    out = orig(row, index, rivals, intervals, cap, tier)
    why[index] = seen[0]
    return out


g["decision"] = watch
ranked, flags, periods = g["main"](camp, "planets", "V0")
acc, held, single, one, odd = collections.Counter(), collections.Counter(), collections.Counter(), collections.Counter(), 0
total, size = collections.Counter(), collections.Counter()
onestars = collections.defaultdict(set)
for i, a in flags.items():
    k = ranked.loc[i]["kind"]
    if a[0]:
        acc[k] += 1
        continue
    total[k] += 1
    r = why[i][1]
    odd += not r
    for x in r:
        held[k, x] += 1
    size[k, min(len(r), 5)] += 1
    if len(r) == 1:
        onestars[k].add(int(ranked.loc[i]['tic']))
        one[k] += 1
        single[k, r[0]] += 1
print("COUNT", camp, "accepted", dict(acc), "| held", dict(total), "| held for one reason only", dict(one), "| cannot be explained", odd)
for x in sorted({x for _, x in held}, key=lambda x: -held["real", x]):
    print(f"COUNT {camp} | {x} | real {held['real', x]} (only {single['real', x]}) | upside-down {held['flip', x]} (only {single['flip', x]})")
print("SIZE", camp, {f"{k} {n}": v for (k, n), v in sorted(size.items())}, "(5 = 5 or more reasons)")
import json
print("STARS " + json.dumps({k: sorted(v) for k, v in onestars.items()}))       # piped to data/t174, never shown
