r"""T174: draws the 120 scored and 20 practice items (RULES-DRAFT-2026-12-01.md, then the final rules). Prints totals only; no picture, star, type or answer is shown.
  selftest   made-up candidates and light only (no file is read)
  real       ONCE, only after RULES-FINAL-2026-12-01.md is committed; refuses to run if data/t174/key.json exists
KINDS: A planted planet in upside-down light, B upside-down fake, C planted planet in normal light, D real held dip.
CHOICE: every kind is sorted by a fixed hash (star first, then the event; looks, reasons and strength are not used). Each star is used once, over practice and scored together.
  The kinds with the fewest stars to spare choose first. If an item cannot be drawn, take the next one; the count is printed. Scored and practice items are separated by the hash.
ORDER: each scored sitting of 20 has the same mix. Within a sitting the order comes from a private random salt, which is kept in the key file.
IDS: 16 hex characters from the private salt, so the public file says nothing about a star or a type.
CLUE CHECK: a script tries to guess each item's type from the public numbers EXCEPT the light values (gaps, lengths, height, phase, eclipse widths, place in the sector and id).
  A clue is clear when its guess score (AUC) has a 95% bootstrap interval wholly above 0.60 or below 0.40 for the main pair (A against B).
  Two kinds of clue (decided before any real item was drawn):
  - ACCIDENTAL (made by this code, not by the sky): the id, and the item's place in the list. A clear one STOPS the draw, and nothing is saved.
  - NATURAL (the events or stars really differ, for example fakes nearer to gaps or on wavier stars): reported, and never a reason to choose other items. Ahmed would see
    these in a real review too. The result must say that a difference like this can be part of the score."""
import collections, hashlib, json, math, pathlib, secrets, sys
import numpy as np

ROOT = "D:/second-sun"
D = pathlib.Path(f"{ROOT}/data/t174")
SCORED = dict(A=40, B=40, C=20, D=20)
PRACTICE = dict(A=6, B=6, C=4, D=4)
SITTING, SEED = 20, "T174|2026-12-01"
ACCIDENTAL = ("id_number", "place_in_list")


def h(*x):
    return hashlib.sha256("|".join(map(str, (SEED,) + x)).encode()).hexdigest()


def choose(cands, usable):
    """{kind: [candidate]}; usable(candidate) says whether a picture can be made. Returns ({'scored': {kind: [...]}, 'practice': {...}}, skipped)"""
    by = {k: collections.defaultdict(list) for k in SCORED}
    for c in cands:
        by[c["kind"]][c["star"]].append(c)
    need = {k: SCORED[k] + PRACTICE[k] for k in SCORED}
    used, out, skipped = set(), {}, collections.Counter()
    for k in sorted(need, key=lambda k: len(by[k]) / need[k]):                # the fewest stars to spare first
        got = []
        for star in sorted(by[k], key=lambda s: h(k, s)):
            if len(got) == need[k]:
                break
            if star in used:
                continue
            for c in sorted(by[k][star], key=lambda c: h(k, star, json.dumps(c, sort_keys=True))):
                if usable(c):
                    got.append(c)
                    used.add(star)
                    break
                skipped[k] += 1
        if len(got) < need[k]:
            raise RuntimeError(f"not enough stars for kind {k}")
        got.sort(key=lambda c: h("practice", k, c["star"]))
        out[k] = got
    return {"practice": {k: v[:PRACTICE[k]] for k, v in out.items()}, "scored": {k: v[PRACTICE[k]:] for k, v in out.items()}}, skipped


def order(groups, size, salt):
    """sittings with the same mix, each in a private random order"""
    n = sum(len(v) for v in groups.values()) // size
    r = np.random.default_rng(int(hashlib.sha256(f"{salt}|order".encode()).hexdigest()[:16], 16))
    sits = [[] for _ in range(n)]
    at = 0
    for k in sorted(groups):
        v = [groups[k][i] for i in r.permutation(len(groups[k]))]
        for c in v:
            sits[at % n].append(c)
            at += 1
    return [s[i] for s in sits for i in r.permutation(len(s))]


def features(x):
    """the public numbers that are not the light itself"""
    p1, p2 = x["p1"], x["p2"]
    dist = [abs(i - x["tc"] * 24) / 24 for i, v in enumerate(p1) if v is None]
    sec = [i for i, v in enumerate(p1) if v is not None]
    return dict(hours_missing=sum(v is None for v in p1), steps_missing=sum(v is None for v in p2), height=x["sigma"], box=x["box_h"], phase=min(x["phase"], 1 - x["phase"]),
                wp=x["wp"], ws=x["ws"], eclipses=len(x["ecl"]), nearest_gap_days=min(dist), from_edge_days=min(x["tc"] - sec[0] / 24, sec[-1] / 24 - x["tc"]), id_number=int(x["id"][:8], 16))


def auc(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    return float(np.mean((a[:, None] > b[None, :]) + 0.5 * (a[:, None] == b[None, :])))


def clues(items_a, items_b, seed=1741, place=None):
    r = np.random.default_rng(seed)
    out = {}
    fa, fb = [features(x) for x in items_a], [features(x) for x in items_b]
    for fs, items in ((fa, items_a), (fb, items_b)):
        for f, x in zip(fs, items):
            f["place_in_list"] = place[x["id"]] if place else 0
    for f in fa[0]:
        a, b = np.array([x[f] for x in fa], float), np.array([x[f] for x in fb], float)
        boot = [auc(r.choice(a, len(a)), r.choice(b, len(b))) for _ in range(2000)]
        lo, hi = np.quantile(boot, [.025, .975])
        out[f] = (auc(a, b), float(lo), float(hi), bool(lo > 0.60 or hi < 0.40))
    return out


def build(cands, light, salt):
    """light(candidate, item_id) returns a page item or None. Returns (decks, key, skipped)"""
    cache = {}

    def name(c):
        return hashlib.sha256((salt + json.dumps(c, sort_keys=True)).encode()).hexdigest()[:16]

    def usable(c):
        i = name(c)
        if i not in cache:
            cache[i] = light(c, i)
        return cache[i] is not None

    groups, skipped = choose(cands, usable)
    decks, key = {}, {}
    for part, kind in (("practice", "practice"), ("scored", "scored")):
        seq = order(groups[part], SITTING, salt + part)
        decks[part] = dict(v=1, id=f"t174-{part}-1", kind=kind, size=SITTING, items=[cache[name(c)] for c in seq])
        key[part] = [dict(c, id=name(c)) for c in seq]
    return decks, dict(salt=salt, **key), skipped


def practice_answers(key):
    """for the page, after all 20 practice answers are locked: practice items only. It does not say which way up the light was"""
    return dict(v=1, deck="t174-practice-1", answers={c["id"]: dict(A="planet", B="fake", C="planet", D="unknown")[c["kind"]] for c in key["practice"]})


def selftest():
    sys.path.insert(0, f"{ROOT}/research/stage3/t174")
    import panels as P
    chk = []

    def cands(sizes, overlap=20):
        out = []
        for n, (k, m) in enumerate(sorted(sizes.items())):
            for s in range(m):
                star = 1000 + (s if s < overlap else n * 1000 + s)                       # some stars are in every kind
                out += [dict(kind=k, star=star, c=2005.0 + e, n=e) for e in range(1 + s % 2)]
        return out

    def light(c, i):
        r = np.random.default_rng([c["star"], c["n"], ord(c["kind"])])
        t = 2000.2 + np.arange(0, 26, 30 / 1440)
        g = r.uniform(2010, 2014)
        t = t[(t < g) | (t > g + 1)]
        f = 1 + r.normal(0, 1e-3, len(t))
        return P.make(i, t, f, float(r.uniform(2004, 2009)), float(r.choice([6, 8, 10])), 2001 + r.uniform(0, 5), float(r.uniform(5, 20)), .03, .03)

    pool = cands(dict(A=90, B=180, C=80, D=280))
    decks, key, skipped = build(pool, light, "made-up-salt")
    S, Pr = key["scored"], key["practice"]
    n = lambda seq, k: sum(c["kind"] == k for c in seq)
    chk.append(("120 scored and 20 practice items, with the right number of each kind", all(n(S, k) == SCORED[k] and n(Pr, k) == PRACTICE[k] for k in SCORED) and len(S) == 120 and len(Pr) == 20))
    stars = [c["star"] for c in S + Pr]
    chk.append(("every star is used once, over both parts", len(set(stars)) == 140))
    sits = [S[i:i + 20] for i in range(0, 120, 20)]
    chk.append(("each sitting has nearly the same mix of kinds", all(max(n(x, k) for x in sits) - min(n(x, k) for x in sits) <= 1 for k in SCORED) and all(len(x) == 20 for x in sits)))
    chk.append(("kinds are not grouped within a sitting", all(sum(a["kind"] != b["kind"] for a, b in zip(x, x[1:])) >= 6 for x in sits)))
    public = json.dumps(decks)
    chk.append(("the public files hold only the page's fields, in the same order as the key",
                all(list(x) == P.KEYS for d in decks.values() for x in d["items"]) and [x["id"] for x in decks["scored"]["items"]] == [c["id"] for c in S]))
    chk.append(("no star, kind name or salt is in the public files", "made-up-salt" not in public and '"star"' not in public and '"kind": "A"' not in public and not any(f'"id": "{s}"' in public for s in stars)))
    chk.append(("the same inputs give the same files; another salt changes every id and the order, but not the stars",
                build(pool, light, "made-up-salt")[0] == decks and (lambda k2: not {c["id"] for c in k2["scored"]} & {c["id"] for c in S} and [c["star"] for c in k2["scored"]] != [c["star"] for c in S]
                                                                   and {c["star"] for c in k2["scored"]} == {c["star"] for c in S})(build(pool, light, "other")[1])))
    pa = practice_answers(key)
    chk.append(("the practice answers cover the 20 practice items only, with no scored id, star or salt",
                sorted(pa["answers"]) == sorted(c["id"] for c in Pr) and pa["deck"] == decks["practice"]["id"] and list(pa) == ["v", "deck", "answers"] and not {c["id"] for c in S} & set(pa["answers"])
                and collections.Counter(pa["answers"].values()) == dict(planet=10, fake=6, unknown=4) and "made-up-salt" not in json.dumps(pa)))
    bad_star = S[0]["star"]
    decks2, key2, sk2 = build(pool, lambda c, i: None if c["star"] == bad_star else light(c, i), "made-up-salt")
    chk.append(("an item that cannot be drawn is replaced and counted", bad_star not in {c["star"] for c in key2["scored"] + key2["practice"]} and sum(sk2.values()) >= 1 and len(key2["scored"]) == 120))
    try:
        build(cands(dict(A=30, B=180, C=80, D=280)), light, "x")
        short = False
    except RuntimeError:
        short = True
    chk.append(("too few stars stops the draw", short))
    it = {k: [x for x, c in zip(decks["scored"]["items"], S) if c["kind"] == k] for k in "AB"}
    place = {x["id"]: n for n, x in enumerate(decks["scored"]["items"])}
    cl = clues(it["A"], it["B"], place=place)
    chk.append(("no clear clue when both kinds are made the same way", not any(v[3] for v in cl.values())))
    leak = [dict(x, sigma=x["sigma"] * 1.8) for x in it["A"]]
    chk.append(("a planted clue in the height is found", clues(leak, it["B"])["height"][3]))
    leak = [dict(x, box_h=20) for x in it["A"]]
    chk.append(("a planted clue in the length is found", clues(leak, it["B"])["box"][3]))
    early = {x["id"]: n for n, x in enumerate(it["A"] + it["B"])}
    chk.append(("a planted clue in the order is found, and it is of the kind that stops the draw", clues(it["A"], it["B"], place=early)["place_in_list"][3] and "place_in_list" in ACCIDENTAL))
    low = [dict(x, id="00000000" + x["id"][8:]) for x in it["A"]]
    chk.append(("a planted clue in the ids is found, and it is of the kind that stops the draw", clues(low, it["B"])["id_number"][3] and "id_number" in ACCIDENTAL and "height" not in ACCIDENTAL))
    chk.append(("the guess score is right on simple numbers", auc([3, 4], [1, 2]) == 1.0 and auc([1, 2], [1, 2]) == 0.5 and auc([1], [2]) == 0.0))
    for name, good in chk:
        print("pass" if good else "FAIL", "|", name)
    print(f"{sum(bool(g) for _, g in chk)} of {len(chk)} checks passed")
    sys.exit(0 if all(g for _, g in chk) else 1)


def real():
    import subprocess
    rules = "research/stage3/t174/RULES-FINAL-2026-12-01.md"
    for f in (rules, "research/stage3/t174/draw.py", "research/stage3/t174/panels.py", "research/stage3/t174/light.py"):
        if subprocess.run(["git", "cat-file", "-e", f"HEAD:{f}"], cwd=ROOT).returncode or subprocess.run(["git", "diff", "--quiet", "HEAD", "--", f], cwd=ROOT).returncode:
            sys.exit(f"not committed as it is now: {f}")
    if (D / "key.json").exists():
        sys.exit("already drawn")
    sys.path.insert(0, f"{ROOT}/research/stage3/t174")
    from light import candidates, make_light                                             # written after the check that items can be made again
    decks, key, skipped = build(candidates(), make_light, secrets.token_hex(16))
    it = {k: [x for x, c in zip(decks["scored"]["items"], key["scored"]) if c["kind"] == k] for k in "AB"}
    cl = clues(it["A"], it["B"], place={x["id"]: n for n, x in enumerate(decks["scored"]["items"])})
    print("items that could not be drawn and were replaced:", dict(skipped) or "none")
    for f, (a, lo, hi, bad) in cl.items():
        print(("ok      " if not bad else "STOP    " if f in ACCIDENTAL else "natural ") + f"{f}: guess score {a:.2f} ({lo:.2f} to {hi:.2f})")
    if any(cl[f][3] for f in ACCIDENTAL):
        sys.exit("STOP: a clear accidental clue. Nothing was saved; write down the cause before doing anything else.")
    txt = json.dumps(key, sort_keys=True)
    (D / "key.json").write_text(txt, encoding="utf-8")
    for part, d in decks.items():
        (D / f"deck-{part}.json").write_text(json.dumps(d, separators=(",", ":")), encoding="utf-8")
    (D / "practice-answers.json").write_text(json.dumps(practice_answers(key), sort_keys=True), encoding="utf-8")
    print("saved. Fingerprint of the key file (sha256):", hashlib.sha256(txt.encode()).hexdigest())


if __name__ == "__main__":
    {"selftest": selftest, "real": real}[sys.argv[1]]()
