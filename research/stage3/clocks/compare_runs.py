"""Compare two scored T156 arm folders plant by plant (Claude, 14 Dec 2026). Usage: python compare_runs.py <scored_a> <scored_b>"""
import sys, json, pathlib
A, B = map(pathlib.Path, sys.argv[1:3]); tot = dict(n=0, a=0, b=0, lost=0, gained=0)
for c in ("g2", "g3"):
    a = {(r["trial"], r["star"]): bool(r["real_found"]) for r in json.load(open(A / f"T156_new-{c}-B.json"))["rows"]}
    b = {(r["trial"], r["star"]): bool(r["real_found"]) for r in json.load(open(B / f"T156_new-{c}-B.json"))["rows"]}
    k = a.keys() & b.keys(); la = sum(a[x] for x in k); lb = sum(b[x] for x in k)
    lost = sum(a[x] and not b[x] for x in k); gained = sum(b[x] and not a[x] for x in k)
    print(f"{c}: plants {len(k)}, found A {la} B {lb}, lost {lost}, gained {gained}")
    for key, v in (("n", len(k)), ("a", la), ("b", lb), ("lost", lost), ("gained", gained)):
        tot[key] += v
print("ALL", tot)
