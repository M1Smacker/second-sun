r"""Run D1's LOCKED summary with the one count the preregistered rule 031c changed (Claude, 30 Nov 2026).

Why: 031_summary.py (locked, hash in data/astra/031/run-source-hashes.json) still asserts 2,000 new T156 draws. Amendment 031c (commit
d6005776, 22 Nov 2026, 10:57 pm, before any new-bench score existed) excludes the 2 draws whose product loads no times from every recipe
and says the new draw is then 1,998. The run stopped at that assert before writing any summary, so no score was seen.
What this does: the locked file is NOT edited (031_verify.py checks its hash). Its bytes are checked against the lock, the one assert is
replaced IN MEMORY, and everything else runs as it is. Old set must still be 2,000, new set exactly 1,998, with both missing draws in
g2, period bin 0 (5 to 10 d), as the records step counted. Any other count stops the run.
Usage: .venv\Scripts\python.exe -I -B research\stage3\rs040\d1_summary_1998.py [--test]   (--test opens no score file)
"""
import collections, datetime, hashlib, json, pathlib, sys

A = pathlib.Path(r"D:\second-sun-astra")
OUT = A / "data/astra/031"
SRC = A / "research/astra/scripts/031_summary.py"
OLD = "assert len(combined['T156_old'])==len(combined['T156_new'])==2000"
NEW = "assert len(combined['T156_old'])==2000 and len(combined['T156_new'])==1998, 'T156 counts differ from rule 031c'"

raw = SRC.read_bytes()
lock = json.loads((OUT / "run-source-hashes.json").read_text(encoding="utf-8"))
if hashlib.sha256(raw).hexdigest() != lock["031_summary.py"]:
    sys.exit("STOP: 031_summary.py is not the locked file")
text = raw.decode("utf-8")
if text.count(OLD) != 1:
    sys.exit("STOP: the assert to replace is not there exactly once")

# The check must be able to fail.
for (o, n), want in {(2000, 1998): True, (2000, 2000): False, (2000, 1997): False, (2000, 1999): False, (1998, 1998): False, (1999, 1998): False}.items():
    try:
        exec(NEW, {"combined": {"T156_old": [0] * o, "T156_new": [0] * n}})
        ok = True
    except AssertionError:
        ok = False
    print(f"count test old {o}, new {n}: {'accepted' if ok else 'rejected'}")
    if ok != want:
        sys.exit("STOP: the new count check is wrong")

# The two missing draws are the ones the rule names (records only, no scores).
draws = {c: json.loads((OUT / "records" / f"T156_new-{c}.json").read_text(encoding="utf-8")) for c in ("g2", "g3")}
print("new T156 records:", {c: len(v) for c, v in draws.items()}, "by bin g2:", sorted(collections.Counter(r["bin"] for r in draws["g2"]).items()))
if sum(len(v) for v in draws.values()) != 1998:
    sys.exit("STOP: records are not 1,998")
counts = json.loads((OUT / "records" / "g2-complete.json").read_text(encoding="utf-8"))
found = [x["empty_span_excluded_by_bin"] for x in (counts.values() if isinstance(counts, dict) else counts) if isinstance(x, dict) and "empty_span_excluded_by_bin" in x]
found += [x["empty_span_excluded_by_bin"] for y in (counts.values() if isinstance(counts, dict) else []) if isinstance(y, dict) for x in y.values() if isinstance(x, dict) and "empty_span_excluded_by_bin" in x]
print("g2 empty-span draws by bin:", found)
if found != [[2, 0, 0, 0, 0]]:
    sys.exit("STOP: the two excluded draws are not both in g2, bin 0")
new_scores = sorted((OUT / "scored").glob("*_new-*.json"))
first = min(p.stat().st_mtime for p in new_scores)
print(f"{len(new_scores)} new-bench score files; the first was written {datetime.datetime.fromtimestamp(first):%d %b %Y %H:%M} (rule commit: 22 Nov 2026 22:57)")
if datetime.datetime.fromtimestamp(first) < datetime.datetime(2026, 11, 22, 22, 57, 34):
    sys.exit("STOP: a new-bench score is older than the rule")
if (OUT / "summary.json").exists():
    sys.exit("STOP: summary.json already exists; not overwriting it")
if "--test" in sys.argv:
    print("TEST PASSED: nothing run")
    sys.exit()
sys.path.insert(0, str(SRC.parent))
exec(compile(text.replace(OLD, NEW), str(SRC) + " (count per rule 031c)", "exec"), {"__name__": "__main__", "__file__": str(SRC)})
(OUT / "summary-run-note.json").write_text(json.dumps(dict(
    when=datetime.datetime.now().isoformat(timespec="seconds"), locked_sha256=lock["031_summary.py"], replaced=OLD, by=NEW,
    run_sha256=hashlib.sha256(text.replace(OLD, NEW).encode("utf-8")).hexdigest(), rule="031c, commit d6005776"), indent=1), encoding="utf-8")
