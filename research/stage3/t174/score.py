r"""T174's one score (rules: RULES-FINAL-2026-12-01.md). Planet-like = kept. 'Not planet-like' and 'unclear' = not kept. Main number: K (A kept) minus F (B passed).
  selftest                        made-up answers only
  real <rounds.jsonl> <sha256>    ONCE, after all 120 scored answers are locked and in the private cloud copy. The sha256 is the key fingerprint committed before the first answer.
It stops, with no score, unless the key's fingerprint matches, there are exactly 6 finished sittings from one device, and every scored item is answered once, in its planned place.
The interval: two Wilson score intervals joined the way Newcombe does for two separate groups (each item is its own star). Changed on 1 Dec 2026, before any item was drawn:
the bootstrap used first gives a group with all yes or all no answers no uncertainty, so its interval could look too certain. interval_check.py has the numbers."""
import collections, hashlib, json, pathlib, sys
import numpy as np

D = pathlib.Path("D:/second-sun/data/t174")
SOURCE, SIZE, SITTINGS = "blind-review-v1:t174-scored-1", 20, 6
ANSWERS = ("planet", "not", "unclear")


def answers(rounds, key):
    """{item id: answer}; raises ValueError with a reason if anything is not exactly as planned"""
    rs = [r for r in rounds if r.get("source") == SOURCE]
    if any(r.get("status") != "done" or r.get("mode") != "test" or r.get("n") != SIZE for r in rs):
        raise ValueError("a scored sitting is not a finished test sitting of 20")
    if len({r["id"] for r in rs}) != len(rs) or len(rs) != SITTINGS:
        raise ValueError(f"{len(rs)} scored sittings, not {SITTINGS}")
    if len({r["device"]["id"] for r in rs}) != 1:
        raise ValueError("more than one device")
    plan = [c["id"] for c in key["scored"]]
    blocks = {tuple(plan[i:i + SIZE]): i // SIZE for i in range(0, len(plan), SIZE)}
    out, done = {}, []
    for r in sorted(rs, key=lambda r: r["t0"]):
        ids = tuple(a["id"] for a in r["a"])
        if [a["i"] for a in r["a"]] != list(range(SIZE)) or ids not in blocks:
            raise ValueError("a sitting's items are not the planned ones in the planned order")
        done.append(blocks[ids])
        for a in r["a"]:
            if a["ans"] not in ANSWERS or a["id"] in out:
                raise ValueError("an unknown or repeated answer")
            out[a["id"]] = a["ans"]
    if done != list(range(SITTINGS)) or len(out) != SIZE * SITTINGS:
        raise ValueError("the sittings are not all there, in order")
    return out


def shares(key, ans):
    kept = collections.defaultdict(list)
    for c in key["scored"]:
        kept[c["kind"]].append(ans[c["id"]] == "planet")
    return {k: np.array(v, bool) for k, v in kept.items()}


def wilson(k, n, z=1.959963984540054):
    m, h = (k + z * z / 2) / (n + z * z), z * np.sqrt(k * (n - k) / n + z * z / 4) / (n + z * z)
    return m - h, m + h


def interval(a, b):
    """95% for a's share minus b's share, in points"""
    pa, pb, (la, ua), (lb, ub) = a.mean(), b.mean(), wilson(a.sum(), len(a)), wilson(b.sum(), len(b))
    d = pa - pb
    return [100 * float(d - np.hypot(pa - la, ub - pb)), 100 * float(d + np.hypot(ua - pa, pb - lb))]


def verdict(diff, lo, hi, exact=None):
    """exact: the 40-point test on whole counts (FIX 102, 3 Dec 2026, before any scored answer: 38 of 40 against 22 of 40 is exactly +40, but the float is 39.99999999999999)"""
    if (diff >= 40 if exact is None else exact) and lo > 20:
        return "EYES CAN TELL THEM APART"
    return "EYES DO NOT HELP" if hi < 20 else "NOT CLEAR"


def report(key, ans):
    s = shares(key, ans)
    pc = lambda v: f"{int(v.sum())} of {len(v)} ({100 * v.mean():.1f}%)"
    diff, (lo, hi) = 100 * (s["A"].mean() - s["B"].mean()), interval(s["A"], s["B"])
    out = [f"A planted planets kept, upside-down light: {pc(s['A'])}", f"B known fakes passed, upside-down light: {pc(s['B'])}",
           f"K minus F: {diff:+.1f} points ({lo:+.1f} to {hi:+.1f})", f"C planted planets kept, normal light: {pc(s['C'])}",
           f"D real held dips called planet-like, normal light (truth unknown; never right or wrong): {pc(s['D'])}"]
    for k in "ABCD":
        n = collections.Counter(ans[c["id"]] for c in key["scored"] if c["kind"] == k)
        out.append(f"  {k} answers: planet-like {n['planet']}, not planet-like {n['not']}, unclear {n['unclear']}")
    by = collections.defaultdict(list)
    for c in key["scored"]:
        if c["kind"] in "AB":
            by[c["why"], c["kind"]].append(ans[c["id"]] == "planet")
            by["strength under 10" if c["snr"] < 10 else "strength 10 or more", c["kind"]].append(ans[c["id"]] == "planet")
            by["dip under 10 h" if c["dur_h"] < 10 else "dip 10 h or longer", c["kind"]].append(ans[c["id"]] == "planet")
    out.append("Splits (they decide nothing): A kept | B passed")
    for x in sorted({x for x, _ in by}):
        out.append(f"  {x}: {sum(by[x, 'A'])} of {len(by[x, 'A'])} | {sum(by[x, 'B'])} of {len(by[x, 'B'])}")
    out.append(f"If a full review of the one-reason pile went the same way (rough): at most {9.0 * s['A'].mean():.1f} points of planets, about {303 * s['B'].mean():.0f} more upside-down alarms "
               f"(79 today) and about {850 * s['D'].mean():.0f} more real events. This is not P.")
    ka, na, kb, nb = int(s["A"].sum()), len(s["A"]), int(s["B"].sum()), len(s["B"])
    out.append("VERDICT: " + verdict(diff, lo, hi, exact=100 * (ka * nb - kb * na) >= 40 * na * nb))
    return out


def made_up(ka, kb, seed=1):
    r = np.random.default_rng(seed)
    kinds = r.permutation(list("A" * 40 + "B" * 40 + "C" * 20 + "D" * 20))
    key = dict(scored=[dict(id=f"{i:016x}", kind=str(k), star=i, snr=float(7 + i % 8), dur_h=float(6 + i % 9), why=["step", "ramp"][i % 2]) for i, k in enumerate(kinds)], practice=[])
    n = collections.Counter()
    ans = {}
    for c in key["scored"]:
        n[c["kind"]] += 1
        ans[c["id"]] = "planet" if n[c["kind"]] <= dict(A=ka, B=kb, C=10, D=4)[c["kind"]] else ("not" if n[c["kind"]] % 2 else "unclear")
    rounds = [dict(id=f"r{j}", source=SOURCE, status="done", mode="test", n=SIZE, t0=100 + j, device=dict(id="d1"),
                   a=[dict(i=i, id=c["id"], ans=ans[c["id"]]) for i, c in enumerate(key["scored"][j * SIZE:(j + 1) * SIZE])]) for j in range(SITTINGS)]
    return key, rounds, ans


def selftest():
    import copy
    chk = []
    key, rounds, ans = made_up(32, 6)
    chk.append(("a full set is read exactly", answers(rounds, key) == ans))
    chk.append(("sittings in any file order, with other pages' rounds mixed in, are read the same", answers([dict(source="rehearsal-v1", id="x")] + rounds[::-1], key) == ans))

    def refuses(change):
        rs = copy.deepcopy(rounds)
        change(rs)
        try:
            answers(rs, key)
            return False
        except ValueError:
            return True
    chk += [("refuses: " + name, refuses(ch)) for name, ch in (
        ("a missing sitting", lambda r: r.pop()), ("a sitting sent twice", lambda r: r.append(copy.deepcopy(r[0]))), ("a second version of a sitting", lambda r: r.append(dict(copy.deepcopy(r[0]), id="r9"))),
        ("an unfinished sitting", lambda r: r[2].update(status="open")), ("a practice sitting marked as scored", lambda r: r[1].update(mode="practice")),
        ("a sitting from another device", lambda r: r[3].update(device=dict(id="d2"))), ("two items swapped", lambda r: r[0]["a"].__setitem__(slice(0, 2), [dict(r[0]["a"][1], i=0), dict(r[0]["a"][0], i=1)])),
        ("an unknown answer", lambda r: r[4]["a"][3].update(ans="eclipse")), ("a missing answer", lambda r: r[5]["a"].pop()), ("an unknown item", lambda r: r[5]["a"][0].update(id="f" * 16)),
        ("sittings out of order", lambda r: (r[0].update(t0=500))))]
    s = shares(key, ans)
    chk.append(("the counts are right", (int(s["A"].sum()), int(s["B"].sum()), int(s["C"].sum()), int(s["D"].sum())) == (32, 6, 10, 4)))
    chk.append(("unclear is not kept", not any(shares(key, {i: "unclear" for i in ans})[k].any() for k in "ABCD")))
    v = lambda a, b: report(*(lambda k, r, x: (k, x))(*made_up(a, b)))[-1]
    chk.append(("clear difference, no difference and too little difference", (v(34, 4), v(15, 10), v(22, 10)) == ("VERDICT: EYES CAN TELL THEM APART", "VERDICT: NOT CLEAR", "VERDICT: NOT CLEAR")))
    chk.append(("keeping the same share of both, with a small spread, does not help", v(1, 1) == "VERDICT: EYES DO NOT HELP" and v(40, 40) == "VERDICT: EYES DO NOT HELP"))
    chk.append(("calling everything planet-like scores 0", "K minus F: +0.0" in "\n".join(report(key, {i: "planet" for i in ans}))))
    ex = interval(np.arange(70) < 56, np.arange(80) < 48)
    chk.append(("a worked example (56 of 70 against 48 of 80: 5.24 to 33.39 points; not checked against the original paper)", abs(ex[0] - 5.24) < .01 and abs(ex[1] - 33.39) < .01))
    w = [interval(np.arange(40) < i, np.arange(40) < j) for i, j in ((40, 0), (0, 0), (40, 40))]
    chk.append(("all-yes and all-no groups still have uncertainty, and limits stay within -100 to 100", all(hi - lo > 10 and -100 <= lo and hi <= 100 + 1e-9 for lo, hi in w)))
    chk.append(("exactly +40 (38 of 40 against 22 of 40, interval above 20) passes", v(38, 22) == "VERDICT: EYES CAN TELL THEM APART"))
    chk.append(("the verdict's edges", [verdict(40, 20.1, 60), verdict(39.9, 21, 60), verdict(45, 20, 70), verdict(5, -10, 19.9), verdict(5, -10, 20)] ==
                ["EYES CAN TELL THEM APART", "NOT CLEAR", "NOT CLEAR", "EYES DO NOT HELP", "NOT CLEAR"]))
    for name, good in chk:
        print("pass" if good else "FAIL", "|", name)
    print(f"{sum(bool(g) for _, g in chk)} of {len(chk)} checks passed")
    sys.exit(0 if all(g for _, g in chk) else 1)


def drill():
    """FIX 103 failure drill: made-up key and answers in a temporary folder, never data/t174"""
    import tempfile
    global report
    key, rounds, ans = made_up(38, 22)
    raw = json.dumps(key).encode()
    fp = hashlib.sha256(raw).hexdigest()
    chk = []

    def run(path, d):
        try:
            real(str(path), fp, d)
            return 0
        except SystemExit as e:
            return e.code or 0

    def folder(t, name):
        f = t / name
        f.mkdir()
        (f / "key.json").write_bytes(raw)
        return f

    def jsonl(path, rs):
        path.write_text("".join(json.dumps(r) + "\n" for r in rs), encoding="utf-8")
        return path
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t)
        good = jsonl(t / "rounds.jsonl", rounds)
        bad = t / "bad.jsonl"
        bad.write_text("{not json\n", encoding="utf-8")
        f = folder(t, "a")
        chk.append(("a broken answers file stops before the key is opened (no attempt file)", run(bad, f) != 0 and not (f / "score-attempt.txt").exists()))
        f = folder(t, "b")
        chk.append(("a good run saves the report with the right verdict", run(good, f) == 0 and "VERDICT: EYES CAN TELL THEM APART" in (f / "score-report.txt").read_text(encoding="utf-8")))
        chk.append(("a second run refuses", run(good, f) != 0))
        f = folder(t, "c")
        opened = jsonl(t / "open.jsonl", [dict(rounds[0], status="open")] + rounds[1:])
        chk.append(("a wrong sitting gives no score, the attempt is recorded, a rerun refuses",
                    run(opened, f) != 0 and (f / "score-attempt.txt").exists() and not (f / "score-report.txt").exists() and run(good, f) != 0))
        f = folder(t, "d")
        keep = report

        def crash(k, a):
            raise KeyError("snr")
        report = crash
        try:
            code = run(good, f)
        finally:
            report = keep
        chk.append(("a crash while building the report: no report, failure recorded, a rerun refuses",
                    code != 0 and not (f / "score-report.txt").exists() and "FAILED" in (f / "score-attempt.txt").read_text(encoding="utf-8") and run(good, f) != 0))
    for name, ok in chk:
        print("pass" if ok else "FAIL", "|", name)
    print(f"DRILL: {sum(ok for _, ok in chk)} of {len(chk)} passed")
    sys.exit(0 if all(ok for _, ok in chk) else 1)


def real(path, fingerprint, d=D):
    """FIX 103 (3 Dec 2026, before any scored answer). The answers file is read before the key. An attempt file, created exclusively, is the lock and is
    written before the key is opened. The SAVED report (temp file, then rename) is the result. Any failure after the key is opened ends it for good:
    no automatic retry, tell Ahmed. `drill` runs this on made-up files only."""
    import os
    attempt, report_file = d / "score-attempt.txt", d / "score-report.txt"
    if (d / "score-done.txt").exists() or report_file.exists() or attempt.exists():
        sys.exit("already scored or attempted: never run again; read score-attempt.txt and score-report.txt")
    try:
        rounds = [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]
    except (OSError, ValueError) as e:
        sys.exit(f"NO SCORE (key not opened): the answers file cannot be read: {e}")
    with open(attempt, "x", encoding="utf-8") as f:                          # a second run at the same time fails here
        f.write(f"key opened for the one score; answers file {path}\n")
    try:
        raw = (d / "key.json").read_bytes()
        if hashlib.sha256(raw).hexdigest() != fingerprint:
            sys.exit("STOP: the key is not the one committed before the first answer. No score.")
        key = json.loads(raw)
        try:
            ans = answers(rounds, key)
        except ValueError as e:
            sys.exit(f"NO SCORE: {e}")
        text = "\n".join(report(key, ans)) + "\n"
        tmp = report_file.with_suffix(".tmp")
        with open(tmp, "w", encoding="utf-8") as f:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, report_file)
    except SystemExit as e:
        with open(attempt, "a", encoding="utf-8") as f:
            f.write(f"ended without a score: {e.code}\n")
        raise
    except Exception as e:
        with open(attempt, "a", encoding="utf-8") as f:
            f.write(f"FAILED after the key was opened: {e!r}. No retry; tell Ahmed.\n")
        sys.exit(f"FAILED after the key was opened: {e!r}. No retry; tell Ahmed.")
    print(text + f"saved: {report_file}")


if __name__ == "__main__":
    if sys.argv[1:2] == ["selftest"]:
        selftest()
    elif sys.argv[1:2] == ["drill"]:
        drill()
    elif sys.argv[1:2] == ["real"] and len(sys.argv) == 4:
        real(sys.argv[2], sys.argv[3])
    else:
        sys.exit("use: selftest | drill | real <rounds.jsonl> <sha256>")
