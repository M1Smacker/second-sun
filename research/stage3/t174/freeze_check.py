r"""T174: checks that the Blind review page code still matches FREEZE-2026-12-02.md. Prints PASS or FAIL and which file changed. Reads no item, key or answer.
.venv\Scripts\python.exe -I research\stage3\t174\freeze_check.py"""
import hashlib, pathlib, re, sys

R = pathlib.Path("D:/second-sun")
rows = re.findall(r"\| `([^`]+)` \| `([0-9a-f]{64})` \|", (R / "research/stage3/t174/FREEZE-2026-12-02.md").read_text(encoding="utf-8"))
bad = [f for f, h in rows if hashlib.sha256((R / f).read_bytes().replace(b"\r\n", b"\n")).hexdigest() != h]
print(len(rows), "frozen files;", "changed: " + ", ".join(bad) if bad else "none changed")
ok = len(rows) == 6 and not bad
print("FREEZE CHECK:", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
