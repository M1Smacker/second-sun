r"""T174: before every publish DURING THE SCORED TEST (from 2 Dec 2026), check what would be public. Prints only yes or no and counts, never an item, star or answer.
It replaces public_check.py, which was for the practice phase only (it requires the scored deck to be private).
.venv\Scripts\python.exe -I -X utf8 research\stage3\t174\public_check_scored.py"""
import hashlib, json, pathlib, re, subprocess, sys

R = pathlib.Path("D:/second-sun")
A = R / "book/docs/assets/t174"
raw = (R / "data/t174/key.json").read_bytes()
key = json.loads(raw)
scored, practice = [c["id"] for c in key["scored"]], [c["id"] for c in key["practice"]]
fields = {"id", "p1", "p2", "ecl", "tc", "box_h", "t_lo", "t_hi", "sigma", "phase", "wp", "ws"}
pdeck = json.loads((A / "practice-deck.json").read_text(encoding="utf-8"))
ans = json.loads((A / "practice-answers.json").read_text(encoding="utf-8"))
sraw = (A / "scored-deck.json").read_bytes()
sdeck = json.loads(sraw)
freeze = subprocess.run([sys.executable, "-I", str(R / "research/stage3/t174/freeze_check.py")], capture_output=True, text=True).returncode == 0
chk = [("the key has the committed fingerprint", hashlib.sha256(raw).hexdigest() in (R / "research/stage3/t174/DRAW-2026-12-01.md").read_text(encoding="utf-8")),
       ("the page code matches the freeze (freeze_check.py)", freeze),
       ("the folder holds only the two practice files and the scored deck", sorted(p.name for p in A.iterdir()) == ["practice-answers.json", "practice-deck.json", "scored-deck.json"]),
       ("the public scored deck is byte for byte the private one drawn on 1 Dec", sraw == (R / "data/t174/deck-scored.json").read_bytes()),
       ("the scored deck is the 120 scored items, in the key's order", [x["id"] for x in sdeck["items"]] == scored and len(scored) == 120),
       ("the scored deck says scored, sittings of 20, and has no other fields", set(sdeck) == {"v", "id", "kind", "size", "items"} and (sdeck["id"], sdeck["kind"], sdeck["size"]) == ("t174-scored-1", "scored", 20)),
       ("every scored item has only the picture fields", all(set(x) == fields for x in sdeck["items"])),
       ("the practice deck is the 20 practice items, in the key's order", [x["id"] for x in pdeck["items"]] == practice and len(practice) == 20 and pdeck["kind"] == "practice"),
       ("the practice answers cover exactly the practice items", set(ans) == {"v", "deck", "answers"} and ans["deck"] == pdeck["id"] and sorted(ans["answers"]) == sorted(practice)),
       ("no practice item is also a scored item", not set(scored) & set(practice))]
names = subprocess.run(["git", "-C", str(R), "ls-files", "-co", "--exclude-standard", "--", "book"], capture_output=True, text=True, check=True).stdout.split("\n")
salt, ids, n = 0, 0, 0
want_ids, want_salt = re.compile("|".join(scored)), re.compile(re.escape(key["salt"]))
for f in names:
    p = R / f
    if f and p.is_file() and p.suffix.lower() in (".md", ".json", ".js", ".mjs", ".html", ".css", ".yml", ".py", ".txt", ".csv", ".svg", ".xml", ".webmanifest"):
        n += 1
        txt = p.read_text(encoding="utf-8", errors="ignore")
        salt += bool(want_salt.search(txt))
        ids += bool(want_ids.search(txt)) and p.name != "scored-deck.json"
chk.append((f"the private salt is in none of the book's {n} text files", n > 100 and salt == 0))
chk.append(("scored item codes appear only in the scored deck (no answers file for them anywhere)", ids == 0))
three = "".join((A / f).read_text(encoding="utf-8") for f in ("practice-deck.json", "practice-answers.json", "scored-deck.json"))
chk.append(("no star number field, light product or reason in the three files", not re.search(r'"(star|tic|prod|why|arm|camp|sec|trial|snr|salt|file|kind_true|truth)"', three)))
for name, good in chk:
    print("yes" if good else "NO ", "|", name)
print("PUBLIC CHECK (scored phase):", "PASS" if all(g for _, g in chk) else "FAIL")
sys.exit(0 if all(g for _, g in chk) else 1)
