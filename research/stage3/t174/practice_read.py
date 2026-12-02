r"""T174: reads Ahmed's PRACTICE sitting(s) of the Blind review page (source blind-review-v1:<practice deck>) from research/eyes-scores/rounds.jsonl and compares them with the practice answers file.
Practice never counts. It never touches the scored deck, the key or score.py. Prints one line per item and simple totals."""
import collections, json, pathlib

R = pathlib.Path("D:/second-sun")
deck = json.loads((R / "book/docs/assets/t174/practice-deck.json").read_text(encoding="utf-8"))
truth = json.loads((R / "book/docs/assets/t174/practice-answers.json").read_text(encoding="utf-8"))
rounds = [json.loads(l) for l in (R / "research/eyes-scores/rounds.jsonl").read_text(encoding="utf-8").splitlines() if "blind-review" in l]
print("deck:", deck.get("id") or deck.get("deck"), "kind:", deck.get("kind"), "items:", len(deck["items"]))
print("truth keys:", list(truth)[:6])
for r in rounds:
    print("sitting:", r.get("source"), r.get("mode"), r.get("status"), "n", r.get("n"), "answers", len(r.get("a", [])), "device", (r.get("device") or {}).get("id"), "t0", r.get("t0"), "t1", r.get("t1") or r.get("tEnd"))
    print("round keys:", sorted(r)); print("answer keys:", sorted(r["a"][0]) if r.get("a") else None)

print("truth values:", collections.Counter(truth["answers"].values()))
print("deck item keys:", sorted(deck["items"][0]))
import datetime
for r in rounds:
    t0 = datetime.datetime.fromtimestamp(r["t0"] / 1000); print("started", t0.strftime("%d %b %I:%M %p"), "took", round((r["t1"] - r["t0"]) / 60000, 1), "min")
    tab = collections.Counter()
    for a in sorted(r["a"], key=lambda a: a["i"]):
        t = truth["answers"].get(a["id"], "?"); tab[(t, a["ans"])] += 1
        print(f'{a["i"] + 1:2d}  truth {t:8s} answer {a["ans"]:8s} conf {a.get("conf")}  {round(a.get("ms", 0) / 1000)} s')
    print("truth x answer:", dict(tab))
