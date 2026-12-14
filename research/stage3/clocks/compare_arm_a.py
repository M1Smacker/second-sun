"""059 arm A: per-plant comparison of T156 'found' (real arm) old (033 saved, eligible plants only) vs new (builder windows on raw light).
Claude, 14 Dec 2026. Usage: compare_arm_a.py <scored_dir>  (prints counts only; plant lists go to data/astra/059/)"""
import json, sys, pathlib
new_dir = pathlib.Path(sys.argv[1]); OLD = pathlib.Path(r"D:\second-sun\data\astra\033\scored")
tot = dict(n=0, old=0, new=0, lost=0, gained=0); lost = []
for c in ("g2", "g3"):
    new = {(r["trial"], r["star"]): r for r in json.load(open(new_dir / f"T156_new-{c}-B.json"))["rows"]}
    old = {(r["trial"], r["star"]): r for r in json.load(open(OLD / f"T156_new-{c}-B.json"))["rows"]}
    k = [x for x in new if x in old]
    fo = sum(bool(old[x]["real_found"]) for x in k); fn = sum(bool(new[x]["real_found"]) for x in k)
    l = [x for x in k if old[x]["real_found"] and not new[x]["real_found"]]; g = [x for x in k if new[x]["real_found"] and not old[x]["real_found"]]
    print(f"{c}: plants {len(k)} (new rows {len(new)}), found old {fo} new {fn}, lost {len(l)}, gained {len(g)}")
    for key, v in (("n", len(k)), ("old", fo), ("new", fn), ("lost", len(l)), ("gained", len(g))): tot[key] += v
    lost += [dict(campaign=c, trial=x[0], star=x[1], depth_ppm=old[x]["depth_ppm"], dur_h=old[x]["duration_h"]) for x in l]
print("ALL:", tot, f"found rate old {tot['old']/tot['n']:.4f} new {tot['new']/tot['n']:.4f}")
json.dump(lost, open(new_dir.parent / f"lost-plants-{new_dir.name}.json", "w"))
