r"""FIX 106 (Claude, 3 Dec 2026): T174 pre-key check. NEVER opens key.json and never runs score.py real.
  python preflight.py [rounds.jsonl]   read-only check of the real answers file (default research/eyes-scores/rounds.jsonl)
  python preflight.py selftest         made-up answers built from the deck order: one good file must PASS, each broken file must FAIL
Checks: frozen fingerprints (freeze_check.py), exactly 6 finished test sittings of 20 from one device, each the planned block of the
scored deck in order, 120 distinct ids, valid answers; every row naming the scored deck uses EXACTLY score.py's source string
(score_recount.py only tests the ending, so a look-alike source would be counted by one script and not the other); and the
(id, answer) list each script would read is the same list (input digest printed)."""
import hashlib, json, pathlib, subprocess, sys

R = pathlib.Path("D:/second-sun")
D = R / "data/t174"
SOURCE, SIZE, SITTINGS, ANSWERS = "blind-review-v1:t174-scored-1", 20, 6, ("planet", "not", "unclear")


def plan():
    return [c["id"] for c in json.load(open(D / "deck-scored.json", encoding="utf-8"))["items"]]


def check(rounds, order):
    """Returns (ok, list of problems, digest). Pure: no file is opened here."""
    bad = []
    look = [r for r in rounds if str(r.get("source", "")).endswith("t174-scored-1")]
    if any(r.get("source") != SOURCE for r in look):
        bad.append("a row ends like the scored deck but is not exactly its source string (the two scorers would disagree)")
    rs = [r for r in rounds if r.get("source") == SOURCE]
    if any(r.get("status") != "done" or r.get("mode") != "test" or r.get("n") != SIZE for r in rs):
        bad.append("a scored sitting is not a finished test sitting of 20")
    if len(rs) != SITTINGS or len({r.get("id") for r in rs}) != len(rs):
        bad.append(f"{len(rs)} scored sittings, not {SITTINGS} distinct")
    if len({(r.get("device") or {}).get("id") for r in rs}) > 1:
        bad.append("more than one device")
    blocks = [tuple(order[i:i + SIZE]) for i in range(0, len(order), SIZE)]
    seen, flat_a = [], []
    for r in sorted(rs, key=lambda r: r.get("t0", 0)):
        a = r.get("a", [])
        ids = tuple(x.get("id") for x in a)
        if [x.get("i") for x in a] != list(range(SIZE)) or ids not in blocks:
            bad.append("a sitting's items are not a planned block in planned order")
            continue
        seen.append(blocks.index(ids))
        flat_a += [(x["id"], x.get("ans")) for x in a]
    if seen and seen != list(range(len(seen))):
        bad.append("sittings out of planned order")
    if any(ans not in ANSWERS for _, ans in flat_a):
        bad.append("an unknown answer")
    ids = [i for i, _ in flat_a]
    if len(ids) != SIZE * SITTINGS or len(set(ids)) != len(ids):
        bad.append(f"{len(set(ids))} distinct answered ids, not 120")
    flat_b = [(x[2], x[3]) for x in sorted((r["t0"], a["i"], a["id"], a["ans"]) for r in look for a in r.get("a", []))]
    if flat_a != flat_b:
        bad.append("score.py and score_recount.py would read different (id, answer) lists")
    if [i for i, _ in flat_b] != order:
        bad.append("answered ids are not exactly the deck order")
    dig = hashlib.sha256(json.dumps(flat_a).encode()).hexdigest()
    return not bad, bad, dig


def made_up(order, seed=0):
    import random
    rnd = random.Random(seed)
    return [dict(id=f"s{k}", source=SOURCE, status="done", mode="test", n=SIZE, t0=1000 + k, device=dict(id="phone"),
                 a=[dict(i=i, id=order[k * SIZE + i], ans=rnd.choice(ANSWERS)) for i in range(SIZE)]) for k in range(SITTINGS)]


def selftest():
    import copy
    order = plan()
    good = made_up(order)
    ok, bad, _ = check(good, order)
    assert ok, bad
    breaks = {
        "look-alike source": lambda r: r[2].update(source="blind-review-v2:t174-scored-1"),
        "five sittings": lambda r: r.pop(),
        "two devices": lambda r: r[3].update(device=dict(id="laptop")),
        "repeated id": lambda r: r[1]["a"][0].update(id=r[0]["a"][0]["id"]),
        "unknown answer": lambda r: r[0]["a"][5].update(ans="maybe"),
        "swapped order in a sitting": lambda r: (r[0]["a"][0].update(id=r[0]["a"][1]["id"]), r[0]["a"][1].update(id=order[0])),
        "sittings out of order": lambda r: (r[0].update(t0=5000)),
        "practice sitting": lambda r: r[4].update(mode="practice"),
        "unfinished": lambda r: r[5].update(status="open"),
    }
    caught = 0
    for name, f in breaks.items():
        r = copy.deepcopy(good); f(r)
        ok, bad, _ = check(r, order)
        print(("caught " if not ok else "MISSED ") + name + (f": {bad[0]}" if bad else ""))
        caught += not ok
    print(f"selftest: good file PASS; {caught} of {len(breaks)} broken files caught")
    return caught == len(breaks)


if __name__ == "__main__":
    if sys.argv[1:2] == ["selftest"]:
        sys.exit(0 if selftest() else 1)
    fz = subprocess.run([sys.executable, str(R / "research/stage3/t174/freeze_check.py")], capture_output=True, text=True)
    print("freeze_check:", (fz.stdout.strip().splitlines() or ["(no output)"])[-1])
    path = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else R / "research/eyes-scores/rounds.jsonl"
    rounds = [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]
    ok, bad, dig = check(rounds, plan())
    print("rows", len(rounds), "| input digest", dig)
    print("PREFLIGHT PASS: score.py real may run once" if ok and fz.returncode == 0 else "NOT READY: " + "; ".join(bad or ["freeze_check failed"]))
