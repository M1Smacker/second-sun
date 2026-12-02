r"""T174 training set (Claude, 3 Dec 2026, 1:25 am). Teaching notes: TEACHING-NOTES-2026-12-03.md. Prints totals only.
WHAT: 32 items for learning, 2 rounds of 16, each round 8 planted planets (kind A) and 8 known fakes (kind B), BOTH in upside-down light,
so which way up the light is says nothing (RULES-FINAL "A trap, and the fix"). Kinds C and D are never used: D has no truth, and C alone
would teach "normal light means planet". Each item shows its truth at once after the answer (that is the point of training).
STARS: never a star of the scored or practice deck. key.json is NOT opened: the draw's own chooser (draw.choose, fixed hash, no salt) is
run again on the same pool to get the stars it used, and they are left out. Then a second check that needs no key: no training picture may equal
any picture in the public scored or practice deck. Any overlap stops the script and nothing is saved.
POOL (1:30 am): only 10 usable A items sit on stars outside the decks, so each kind takes 10 new items plus the 6 PRACTICE items of that kind
(practice never counts and its truth was already shown to Ahmed; the same 6 + 6 from each kind, so "seen in practice" is no clue). Repetition of a
smaller set transferred as well as more images (Sha et al. 2020), so the rounds are meant to be repeated.
CHOICE: the remaining A and B items on new stars, by a fixed hash of their own ("T174-train|2026-12-03"), one item per star, keeping the
pile's natural mix of reasons (never picked by looks). Clue line: the one reason Petrova held the event (the 'why' column), in plain words.
Run: .venv\Scripts\python.exe -B -X utf8 research\stage3\t174\train_draw.py"""
import collections, hashlib, json, pathlib, sys

ROOT = "D:/second-sun"
sys.path.insert(0, f"{ROOT}/research/stage3/t174")
import draw
from light import candidates, make_light

OUT = pathlib.Path(f"{ROOT}/book/docs/assets/train/train-deck.json")
SEED, NEW, ROUND = "T174-train|2026-12-03", 10, 16
WHY = {"step": "a sudden step in the light near it",
       "gap, dump or known spacecraft event": "it sits next to a gap or a spacecraft event",
       "deeper dip nearby": "a deeper dip sits close by",
       "ramp": "the light is ramping up or down around it",
       "orbit lock": "it repeats in step with the pair's orbit",
       "1-day veto (p1)": "the light wobbles on a one-day scale around it",
       "second product disagrees": "a second light curve of the same star does not show it",
       "eclipse overlap": "it touches one of the pair's eclipses",
       "eclipse phase": "it falls where the pair's eclipse should be",
       "shared moment": "other stars dipped at the same moment",
       "upside-down twin": "a matching bump sits in the light"}


def h(*x):
    return hashlib.sha256("|".join(map(str, (SEED,) + x)).encode()).hexdigest()


def main():
    cands = candidates()
    usable = lambda c: make_light(c, "") is not None
    groups, _ = draw.choose(cands, usable)                       # the same pure function the draw ran; gives the stars it used
    used = {c["star"] for part in groups.values() for v in part.values() for c in v}
    pics = set()
    for f in ("scored-deck.json", "practice-deck.json"):
        for x in json.loads((pathlib.Path(ROOT) / "book/docs/assets/t174" / f).read_text(encoding="utf-8"))["items"]:
            pics.add(json.dumps(x["p1"]))
    by = {k: collections.defaultdict(list) for k in "AB"}
    for c in cands:
        if c["kind"] in by and c["star"] not in used:
            by[c["kind"]][c["star"]].append(c)
    got, taken = {}, set()
    for k in "AB":
        got[k] = []
        for star in sorted(by[k], key=lambda s: h(k, s)):
            if len(got[k]) == NEW:
                break
            if star in taken:
                continue
            for c in sorted(by[k][star], key=lambda c: h(k, star, json.dumps(c, sort_keys=True))):
                x = make_light(c, h("id", json.dumps(c, sort_keys=True))[:16])
                if x is not None:
                    got[k].append((c, x)); taken.add(star)
                    break
        if len(got[k]) < NEW:
            sys.exit(f"STOP: only {len(got[k])} usable {k} items on new stars")
        prac = [(c, make_light(c, h("id", json.dumps(c, sort_keys=True))[:16])) for c in groups["practice"][k]]
        got[k] = got[k][:5] + prac[:3] + got[k][5:] + prac[3:]          # each round: 5 new and 3 practice items of this kind
    overlap = sum(json.dumps(x["p1"]) in pics for k in "AB" for c, x in got[k] if c["star"] not in {p["star"] for p in groups["practice"][k]})
    seen = sum(json.dumps(x["p1"]) in pics for k in "AB" for _, x in got[k])
    print("stars left out (used by the T174 decks):", len(used), "| training stars:", len(taken), "| new pictures equal to a T174 deck picture:", overlap, "| practice pictures found in the practice deck:", seen, "of 12")
    if overlap or taken & used or seen != 12:
        sys.exit("STOP: a training item overlaps the T174 decks. Nothing saved.")
    rounds = []
    for r in range(2):
        part = [(c, x, "planet") for c, x in got["A"][r * 8:(r + 1) * 8]] + [(c, x, "fake") for c, x in got["B"][r * 8:(r + 1) * 8]]
        part.sort(key=lambda t: h("order", r, t[1]["id"]))      # interleaved: kinds mixed, one straight after another
        rounds.append([dict(x, truth=t, why=WHY.get(c["why"], c["why"])) for c, x, t in part])
    deck = dict(v=1, id="t174-train-1", kind="train", size=ROUND, items=[x for r in rounds for x in r])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(deck, separators=(",", ":")), encoding="utf-8")
    mix = collections.Counter((t["truth"], t["why"]) for t in deck["items"])
    print("saved", len(deck["items"]), "items in", len(rounds), "rounds; reasons:", sorted(collections.Counter(c["why"] for k in "AB" for c, _ in got[k]).items(), key=lambda z: -z[1]))


if __name__ == "__main__":
    main()
