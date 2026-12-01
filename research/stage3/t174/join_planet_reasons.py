r"""T174 step 1c, second part: totals for the held planted planets, from count_planet_reasons.py's saved results and RS-056's planet list. No light, no pictures."""
import collections, json

ROOT = "D:/second-sun"
pc = json.load(open(f"{ROOT}/data/fable/f2/planet-census.json"))
cls = {(r["campaign"], int(r["trial"])): r["cat"] for r in json.load(open(f"{ROOT}/data/fable/f1/f1_trial_classes.json"))}
tot = collections.Counter()
few = {"real": collections.Counter(), "flip": collections.Counter()}
bins = {(p["camp"], int(p["trial"])): p["bin"] for p in pc}
gain, size = collections.defaultdict(collections.Counter), collections.Counter()
why = {"real": collections.Counter(), "flip": collections.Counter()}
for camp in ("g2", "g3"):
    line = next(l for l in open(f"{ROOT}/data/t174/reasons-{camp}.txt", encoding="utf-8") if l.startswith("RESULT "))
    j = json.loads(line[7:])
    keys = {int(p["trial"]): p["found"] for p in pc if p["camp"] == camp and p["inP"] and cls[camp, int(p["trial"])] != "above"}
    ok = {"real": {t: a for t, a, _ in j["rows"]}, "flip": {t: b for t, _, b in j["rows"]}}
    tot["planets"] += len(keys)
    size += collections.Counter(bins[camp, t] for t in keys)
    tot["found"] += sum(keys.values())
    tot["the scorer agrees with the planet list"] += sum(ok["real"].get(t, False) == f for t, f in keys.items())
    tot["planted bumps accepted"] += sum(ok["flip"].get(t, False) for t in keys)
    for t, arm, ev in j["events"]:
        if t not in keys or ok[arm].get(t):
            continue
        held = [r for tier, r in ev if tier not in ("1A", "1L", "1B")]
        if held:
            tot[arm, "with a held event"] += 1
            n = min(len(r) for r in held)
            few[arm][min(n, 5)] += 1
            if arm == "real":
                for k in range(min(n, 5), 6):
                    gain[k][bins[camp, t]] += 1
            one = {r[0] for r in held if len(r) == 1}
            tot[arm, "with an event held for ONE reason"] += bool(one)
            for r in one:
                why[arm][r] += 1
for k, v in sorted(tot.items(), key=str):
    print("COUNT", k, v)
for arm in why:
    print("COUNT one reason,", "planets" if arm == "real" else "planted bumps", dict(why[arm].most_common()))
for arm in few:
    print("COUNT fewest reasons (5 = 5 or more),", "planets" if arm == "real" else "planted bumps", dict(sorted(few[arm].items())))
for k in range(1, 6):
    print(f"COUNT upper limit for perfect eyes, {k} reason(s) or fewer{' (all)' if k == 5 else ''}: +{100 * sum(gain[k][b] / size[b] for b in range(5)) / 5:.1f} points, {sum(gain[k].values())} planets")
