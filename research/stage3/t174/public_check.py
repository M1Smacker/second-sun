r"""T174: before every publish during practice, check what would be public. It prints only yes or no and counts, never an item, star or answer.
It reads every tracked file under book/ as text, plus the two practice files.
.venv\Scripts\python.exe -I -X utf8 research\stage3\t174\public_check.py"""
import hashlib, json, pathlib, re, subprocess, sys

R = pathlib.Path("D:/second-sun")
A = R / "book/docs/assets/t174"
raw = (R / "data/t174/key.json").read_bytes()
key = json.loads(raw)
deck = json.loads((A / "practice-deck.json").read_text(encoding="utf-8"))
ans = json.loads((A / "practice-answers.json").read_text(encoding="utf-8"))
scored, practice = [c["id"] for c in key["scored"]], [c["id"] for c in key["practice"]]
fields = {"id", "p1", "p2", "ecl", "tc", "box_h", "t_lo", "t_hi", "sigma", "phase", "wp", "ws"}
chk = [("the key has the committed fingerprint", hashlib.sha256(raw).hexdigest() in (R / "research/stage3/t174/DRAW-2026-12-01.md").read_text(encoding="utf-8")),
       ("the folder holds only the two practice files", sorted(p.name for p in A.iterdir()) == ["practice-answers.json", "practice-deck.json"]),
       ("the deck is the 20 practice items, in the key's order", [x["id"] for x in deck["items"]] == practice and len(practice) == 20),
       ("the deck says practice, 20 items in one sitting, and has no other fields", set(deck) == {"v", "id", "kind", "size", "items"} and (deck["id"], deck["kind"], deck["size"]) == ("t174-practice-1", "practice", 20)),
       ("every item has only the picture fields", all(set(x) == fields for x in deck["items"])),
       ("the answers cover exactly those 20 items", set(ans) == {"v", "deck", "answers"} and ans["deck"] == deck["id"] and sorted(ans["answers"]) == sorted(practice) and set(ans["answers"].values()) <= {"planet", "fake", "unknown"}),
       ("no practice item is also a scored item", not set(scored) & set(practice))]
names = subprocess.run(["git", "-C", str(R), "ls-files", "-co", "--exclude-standard", "--", "book"], capture_output=True, text=True, check=True).stdout.split("\n")
bad, n = 0, 0
want = re.compile("|".join(scored + [re.escape(key["salt"])]))
for f in names:
    p = R / f
    if f and p.is_file() and p.suffix.lower() in (".md", ".json", ".js", ".mjs", ".html", ".css", ".yml", ".py", ".txt", ".csv", ".svg", ".xml", ".webmanifest"):
        n += 1
        bad += bool(want.search(p.read_text(encoding="utf-8", errors="ignore")))
chk.append((f"no scored item code or private salt in the book's {n} text files", n > 100 and bad == 0))
two = (A / "practice-deck.json").read_text(encoding="utf-8") + (A / "practice-answers.json").read_text(encoding="utf-8")
chk.append(("no star number field, light product or reason in the two files", not re.search(r'"(star|tic|prod|why|arm|camp|sec|trial|snr|salt|file)"', two)))
for name, good in chk:
    print("yes" if good else "NO ", "|", name)
print("PUBLIC CHECK:", "PASS" if all(g for _, g in chk) else "FAIL")
sys.exit(0 if all(g for _, g in chk) else 1)
