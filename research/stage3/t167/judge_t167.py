"""T167 verdict (Claude, 30 Nov 2026). Rules: T167-PREREG (pass rule + amendments).

TIMING, as the file times show: Codex froze its method at 6:56:32 am and started scoring G3 at 6:56:40. This script was first saved at 6:56:41,
and the final scores were saved at 6:56:55. Claude had read no score when writing it. Claude then ran --judge as a "must refuse" test without
checking whether scores existed. It stopped on the score file's columns, several steps before the line that opens the key, so the key
stayed closed (first version: commit 705b3e12). Since then (no score read): --judge needs logs-checked.json, and the hash check
reads only the script hashes. verdict() and the limits are unchanged.

--selftest  made-up keys and scores only
--check     every check that needs NO key (frozen before scored, script hashes, ids, values). Never opens the key
--judge     needs data/t167/logs-checked.json (written by hand after the fence check and the log search). It runs the same checks, then opens data/t167/key-g3.json ONCE, applies the rule, and writes data/t167/verdict.json (it refuses a second run)
Run the fence check and read Codex's logs for barred paths BEFORE --judge: this script cannot see those."""
import collections, csv, glob, hashlib, json, os, sys, time
import numpy as np
from scipy.stats import beta

T = "D:/second-sun/data/t167"
A = "D:/second-sun/data/astra/037"
WT = "D:/second-sun-astra2"
NEED = {"P": 20, "O": 30, "B": 30, "K": 20}


def interval(k, n):
    if n == 0:
        return float("nan"), float("nan")
    return (0.0 if k == 0 else float(beta.ppf(0.025, k, n - k + 1))), (1.0 if k == n else float(beta.ppf(0.975, k + 1, n - k)))


def verdict(key, scores):
    """key: id -> group. scores: id -> (judged, passes). Returns (word, table, rules)."""
    tab = {}
    for g in "PKOB":
        ids = [i for i in key if key[i] == g]
        judged = [i for i in ids if scores[i][0]]
        out = sum(1 for i in judged if not scores[i][1])       # P: fail the cut; O, B, K: removed
        tab[g] = dict(items=len(ids), judged=len(judged), out=out)
    share = lambda g: tab[g]["out"] / tab[g]["judged"] if tab[g]["judged"] else float("nan")
    enough = {g: tab[g]["judged"] >= n for g, n in NEED.items()}
    cover = {g: tab[g]["items"] > 0 and tab[g]["judged"] >= 0.8 * tab[g]["items"] - 1e-9 for g in "PKOB"}
    rules = {"1 planets: at least 20 judged, at most 15% fail": enough["P"] and share("P") <= 0.15 + 1e-9,
             "2 other dips AND bumps: at least 30 judged each, at least 70% removed each": all(enough[g] and share(g) >= 0.70 - 1e-9 for g in "OB"),
             "3 known fakes: at least 20 judged, at least 70% removed": enough["K"] and share("K") >= 0.70 - 1e-9,
             "4 at least 80% of the items judged in every group": all(cover.values())}
    if not all(enough.values()):
        word = "UNCLEAR (too few judged items), treated as a FAIL"
    else:
        word = "PASS" if all(rules.values()) else "FAIL"
    return word, tab, rules


def selftest():
    def made(p_fail, o, b, k, judged=1.0, n=(32, 38, 40, 40)):
        key, scores, i = {}, {}, 0
        for g, m, bad in (("P", n[0], p_fail), ("K", n[1], k), ("O", n[2], o), ("B", n[3], b)):
            nj = int(round(m * judged))
            for j in range(m):
                key[str(i)] = g
                scores[str(i)] = (1, 0 if j < round(nj * bad) else 1) if j < nj else (0, 0)
                i += 1
        return key, scores
    cases = [("good", made(0.10, 0.80, 0.80, 0.80), "PASS"), ("planets lost", made(0.20, 0.80, 0.80, 0.80), "FAIL"),
             ("dips not removed", made(0.10, 0.60, 0.80, 0.80), "FAIL"), ("bumps not removed", made(0.10, 0.80, 0.60, 0.80), "FAIL"),
             ("known fakes not removed", made(0.10, 0.80, 0.80, 0.60), "FAIL"), ("too few judged", made(0.10, 0.80, 0.80, 0.80, 0.5), "UNCLEAR"),
             ("75% judged, enough of each, but under 80%", made(0.10, 0.80, 0.80, 0.80, 0.78, (40, 40, 40, 40)), "FAIL"),
             ("exactly 70% removed, 15% lost", made(0.15, 0.70, 0.70, 0.70, 1.0, (20, 20, 40, 40)), "PASS")]
    ok = True
    for name, (key, sc), want in cases:
        word = verdict(key, sc)[0]
        good = word.startswith(want)
        ok &= good
        print(("ok  " if good else "BAD ") + name, "->", word)
    print("SELF-TEST PASSED" if ok else "SELF-TEST FAILED")
    return ok


def checks():
    """Everything that can be checked without the key. Returns the scores."""
    bad = []
    fz, sc = A + "/frozen.json", A + "/g3-scores.csv"
    for p in (fz, sc):
        if not os.path.exists(p):
            sys.exit("STOP: missing " + p)
    when = lambda p: time.strftime("%I:%M:%S %p", time.localtime(os.path.getmtime(p)))
    print("frozen.json", when(fz), "| g3-scores.csv", when(sc))
    if os.path.getmtime(fz) >= os.path.getmtime(sc):
        bad.append("frozen.json is not older than the G3 scores")
    frozen = json.load(open(fz, encoding="utf-8"))
    print("frozen keys:", sorted(frozen))
    part = frozen.get("script_sha256")
    hashes = {str(k): str(v).lower() for k, v in part.items()} if isinstance(part, dict) else {}
    for name, f in (("tests_sha256", "tests.json"), ("g2_summary_sha256", "g2-summary.json")):
        h, q = str(frozen.get(name, "")).lower(), f"{A}/{f}"
        same = os.path.exists(q) and h in (hashlib.sha256(open(q, "rb").read()).hexdigest(),
                                           hashlib.sha256(open(q, "rb").read().replace(b"\r\n", b"\n")).hexdigest())
        print(f"{name} against {f}:", "matches" if same else "does not match (look at it by hand; it does not stop the check)")
    print("g2_input_digest: not checked here")
    if not hashes:
        bad.append("no script hash found in frozen.json")
    for name, h in hashes.items():
        hit = [q for q in glob.glob(f"{WT}/research/astra/scripts/**/{os.path.basename(name)}", recursive=True) if os.path.isfile(q)]
        raw = [open(q, "rb").read() for q in hit]
        ok = any(h in (hashlib.sha256(b).hexdigest(), hashlib.sha256(b.replace(b"\r\n", b"\n")).hexdigest()) for b in raw)
        print("script", os.path.basename(name), "hash", "matches" if ok else "DOES NOT MATCH or file not found")
        if not ok:
            bad.append("hash of " + name)
    rows = list(csv.DictReader(open(sc, encoding="utf-8-sig")))
    if not rows or not {"id", "judged", "score", "passes"} <= set(rows[0]):
        sys.exit("STOP: g3-scores.csv does not have the columns id, judged, score, passes")
    items = {os.path.basename(p)[:-4] for p in glob.glob(T + "/items/g3/*.npz")}
    ids = [r["id"].strip() for r in rows]
    if len(ids) != len(set(ids)) or set(ids) != items:
        bad.append(f"ids differ from the G3 items ({len(ids)} rows, {len(set(ids))} different, {len(items)} items)")
    out, good, fail = {}, [], []
    for r in rows:
        j, p = r["judged"].strip(), r["passes"].strip()
        if j not in ("0", "1") or p not in ("0", "1") or (j == "0" and p == "1"):
            bad.append("bad judged or passes value for " + r["id"])
            continue
        out[r["id"].strip()] = (int(j), int(p))
        if j == "1":
            v = float(r["score"])
            if not np.isfinite(v):
                bad.append("judged item without a finite score: " + r["id"])
            (good if p == "1" else fail).append(v)
    if good and fail and not (min(good) >= max(fail) or max(good) <= min(fail)):
        bad.append("passes do not follow one cut on the score")
    print(f"G3 rows {len(rows)}, judged {sum(v[0] for v in out.values())} (groups not known here)")
    if bad:
        sys.exit("STOP, the key stays closed: " + "; ".join(bad))
    print("ALL CHECKS THAT NEED NO KEY PASSED")
    return out


def judge():
    if os.path.exists(T + "/verdict.json"):
        sys.exit("STOP: the key was already opened and the verdict is filed in verdict.json")
    done = T + "/logs-checked.json"
    if not os.path.exists(done):
        sys.exit("STOP, the key stays closed: do the fence check and the log search first, then write " + done)
    note = json.load(open(done, encoding="utf-8"))
    if note.get("fence_check_explained") is not True or note.get("barred_paths_explained") is not True or note.get("codex_finished") is not True:
        sys.exit("STOP, the key stays closed: logs-checked.json does not say all three checks are done")
    if os.path.getmtime(done) < os.path.getmtime(A + "/g3-scores.csv"):
        sys.exit("STOP, the key stays closed: the logs were checked before the final scores were written")
    scores = checks()
    key = {str(k): v for k, v in json.load(open(T + "/key-g3.json")).items()}          # opened once, here
    if set(key) != set(scores):
        sys.exit("STOP: the key and the scores hold different ids")
    word, tab, rules = verdict(key, scores)
    star = {str(x["id"]): (x["c"], x["star"]) for x in json.load(open(T + "/plan.json"))["items"]}
    rng = np.random.default_rng(2026113011)
    report = dict(verdict=word, rules={k: bool(v) for k, v in rules.items()}, groups={}, judged_at=time.strftime("%Y-%m-%d %I:%M %p"))
    for g, d in tab.items():
        lo, hi = interval(d["out"], d["judged"])
        ids = [i for i in key if key[i] == g and scores[i][0]]
        by = collections.defaultdict(list)
        for i in ids:
            by[star[i]].append(0 if scores[i][1] else 1)
        groups = list(by.values())
        draws = [np.mean([x for k in rng.integers(0, len(groups), len(groups)) for x in groups[k]]) for _ in range(4000)] if groups else [float("nan")]
        a, b = np.quantile(draws, [0.025, 0.975])
        share = d["out"] / d["judged"] if d["judged"] else float("nan")
        report["groups"][g] = dict(d, share=share, binomial95=(lo, hi), stars=len(groups), star_resampled95=(float(a), float(b)))
        what = "fail the cut" if g == "P" else "removed"
        print(f"{g}: {d['judged']} of {d['items']} judged; {what} {100 * share:.0f}% (binomial 95% {100 * lo:.0f} to {100 * hi:.0f}; stars resampled {100 * a:.0f} to {100 * b:.0f}; {len(groups)} stars)")
    # amendment 2: the same split by frame spacing, reported beside the verdict
    split = collections.defaultdict(lambda: [0, 0])
    for i in key:
        if scores[i][0]:
            with np.load(f"{T}/items/g3/{i}.npz") as z:
                m = float(np.median(np.diff(z["time"]))) * 1440
            cad = "30" if m > 20 else "10" if m > 6 else "3.3"
            split[key[i], cad][0] += 1
            split[key[i], cad][1] += 1 - scores[i][1]
    report["by_spacing"] = {f"{g} {c} min": v for (g, c), v in sorted(split.items())}
    print("by group and frame spacing (judged, failed or removed):", report["by_spacing"])
    for k, v in rules.items():
        print("rule", k, "->", "met" if v else "NOT met")
    json.dump(report, open(T + "/verdict.json", "w"), indent=1)
    print("VERDICT:", word, "(a PASS only allows a full preregistered bench)" if word == "PASS" else "(no pixel check and no larger download)")


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        sys.exit(0 if selftest() else 1)
    if "--check" in sys.argv:
        checks()
    elif "--judge" in sys.argv:
        judge()
    else:
        sys.exit(__doc__)
