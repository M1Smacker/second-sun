r"""T174: a second score, built another way (Claude; the same author, so a check on the code, not an independent person). It does not use score.py's reading, counting or interval code.
  dry                              made-up answers: both scripts must agree, and each deliberate change must be noticed
  real <rounds.jsonl> <report>     after score.py's one report was saved: do the numbers agree? Otherwise no result counts until the cause is found."""
import json, pathlib, re, sys
import numpy as np

D = pathlib.Path("D:/second-sun/data/t174")


def numbers(rounds, key):
    """counts straight from a flat list of answers, matched to the key by id; each Wilson limit is found by solving its equation, not from the formula"""
    flat = sorted((r["t0"], a["i"], a["id"], a["ans"]) for r in rounds if str(r.get("source")).endswith("t174-scored-1") for a in r["a"])
    kind = {c["id"]: c["kind"] for c in key["scored"]}
    if [x[2] for x in flat] != [c["id"] for c in key["scored"]] or len(set(x[2] for x in flat)) != 120:
        return None
    yes = {k: sum(1 for *_, i, a in flat if kind[i] == k and a == "planet") for k in "ABCD"}
    n = {k: sum(v == k for v in kind.values()) for k in "ABCD"}
    from scipy.optimize import brentq
    from scipy.stats import norm
    z = norm.ppf(.975)

    def limits(k, m):
        p = k / m
        g = lambda q: (p - q) ** 2 - z * z * q * (1 - q) / m
        e = 1e-9                                                                # start just beside k/m: at 0 or 1 it solves the equation itself
        return (0. if k == 0 else brentq(g, 0, p - e)), (1. if k == m else brentq(g, p + e, 1))
    (la, ua), (lb, ub) = limits(yes["A"], n["A"]), limits(yes["B"], n["B"])
    pa, pb = yes["A"] / n["A"], yes["B"] / n["B"]
    lo, hi = 100 * (pa - pb - ((pa - la) ** 2 + (ub - pb) ** 2) ** .5), 100 * (pa - pb + ((ua - pa) ** 2 + (pb - lb) ** 2) ** .5)
    diff = 100 * (yes["A"] / n["A"] - yes["B"] / n["B"])
    return yes, n, diff, float(lo), float(hi)


def agree(text, res):
    if res is None:
        return False
    yes, n, diff, lo, hi = res
    ok = all(re.search(rf"^{k} .*: {yes[k]} of {n[k]} \(", text, re.M) for k in "ABCD")
    m = re.search(r"K minus F: ([+-][\d.]+) points \(([+-][\d.]+) to ([+-][\d.]+)\)", text)
    ok &= bool(m) and abs(float(m[1]) - diff) < 0.06 and abs(float(m[2]) - lo) < 0.06 and abs(float(m[3]) - hi) < 0.06
    v = re.search(r"^VERDICT: (.*)$", text, re.M)
    # FIX 102 (3 Dec 2026): its own solved limits and whole counts decide, never the printed, rounded numbers
    want = "EYES CAN TELL THEM APART" if 100 * (yes["A"] * n["B"] - yes["B"] * n["A"]) >= 40 * n["A"] * n["B"] and lo > 20 else "EYES DO NOT HELP" if hi < 20 else "NOT CLEAR"
    return ok and bool(v) and v[1] == want


def dry():
    sys.path.insert(0, "D:/second-sun/research/stage3/t174")
    import copy
    import score as S
    good = True
    for a, b in ((34, 4), (22, 10), (2, 1), (30, 12), (39, 38), (40, 0), (0, 0), (40, 40)):
        key, rounds, ans = S.made_up(a, b, seed=a)
        text = "\n".join(S.report(key, S.answers(rounds, key)))
        ok = agree(text, numbers(rounds, key))
        good &= ok
        print("pass" if ok else "FAIL", f"| {a} of 40 planets kept and {b} of 40 fakes passed: both scripts agree | {text.splitlines()[-1]}")
    bad = 0                                                                  # FIX 102: every possible pair of counts; both scripts must give the same verdict
    for a in range(41):
        for b in range(41):
            k2, r2, _ = S.made_up(a, b, seed=1)
            bad += not agree("\n".join(S.report(k2, S.answers(r2, k2))), numbers(r2, k2))
    good &= bad == 0
    print("pass" if bad == 0 else "FAIL", f"| all 1,681 pairs of counts: both scripts agree ({bad} differ)")
    key, rounds, ans = S.made_up(34, 4)
    text = "\n".join(S.report(key, S.answers(rounds, key)))
    swap = copy.deepcopy(key)
    ia, ib = (next(i for i, c in enumerate(key["scored"]) if c["kind"] == k and ans[c["id"]] == "planet") for k in "AD")
    swap["scored"][ia]["kind"], swap["scored"][ib]["kind"] = "D", "A"
    nb = copy.deepcopy(key)
    i1 = next(i for i, c in enumerate(key["scored"]) if c["kind"] == "A" and ans[c["id"]] == "planet")
    i2 = next(i for i, c in enumerate(key["scored"]) if c["kind"] == "B" and ans[c["id"]] != "planet")
    nb["scored"][i1]["kind"], nb["scored"][i2]["kind"] = "B", "A"
    one = copy.deepcopy(rounds)
    x = next(x for r in one for x in r["a"] if x["ans"] == "planet")
    x["ans"] = "unclear"
    lost = copy.deepcopy(rounds)
    lost[0]["a"].pop()
    for name, seen in (("one answer changed", not agree(text, numbers(one, key))), ("two types in the key swapped", not agree(text, numbers(rounds, nb))),
                       ("a lost answer", not agree(text, numbers(lost, key))), ("another verdict", not agree(text.replace("EYES CAN TELL THEM APART", "NOT CLEAR"), numbers(rounds, key))),
                       ("a wrong interval", not agree(re.sub(r"\(([+-][\d.]+) to", "(+1.0 to", text), numbers(rounds, key))),
                       ("a wrong main number", not agree(re.sub(r"K minus F: \+\d+", "K minus F: +60", text), numbers(rounds, key)))):
        good &= seen
        print("pass" if seen else "FAIL", "| the check notices:", name)
    same = agree(text, numbers(rounds, swap))
    good &= same
    print("pass" if same else "FAIL", "| swapping the types of two items with the same answer changes no count, so both still agree")
    print("DRY RUN:", "PASS" if good else "FAIL")
    sys.exit(0 if good else 1)


def real(path, report):
    rounds = [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]
    ok = agree(pathlib.Path(report).read_text(encoding="utf-8"), numbers(rounds, json.loads((D / "key.json").read_text(encoding="utf-8"))))
    print("RECOUNT:", "AGREES" if ok else "DIFFERS, so no result counts until the cause is found")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    dry() if sys.argv[1] == "dry" else real(sys.argv[2], sys.argv[3])
