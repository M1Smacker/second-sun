r"""T173 (Claude, 1 Dec 2026): save mono-cbp's source as text (.txt, never run) at one fixed commit, for a safety and licence check before any install.
Run: .venv\Scripts\python.exe -I -B research\stage3\t173\fetch_source.py"""
import json, pathlib, urllib.request

OUT = pathlib.Path("D:/second-sun/data/mono-cbp-src-2026-12-01")
H = {"User-Agent": "Mozilla/5.0"}


def get(u):
    return urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=60).read()


c = json.loads(get("https://api.github.com/repos/bdrdavies/mono-cbp/commits?per_page=1"))[0]
sha, date = c["sha"], c["commit"]["committer"]["date"]
tree = json.loads(get(f"https://api.github.com/repos/bdrdavies/mono-cbp/git/trees/{sha}?recursive=1"))
assert not tree.get("truncated")
OUT.mkdir(parents=True, exist_ok=False)
total = 0
for f in tree["tree"]:
    p = f["path"]
    if f["type"] != "blob":
        continue
    want = p.endswith((".py", ".toml", ".cfg", ".md", ".txt", ".yml", ".yaml")) or p in ("LICENSE", "MANIFEST.in")
    if want and f["size"] < 300_000:
        b = get(f"https://raw.githubusercontent.com/bdrdavies/mono-cbp/{sha}/{urllib.request.quote(p)}")
        assert len(b) == f["size"], p
        (OUT / (p.replace("/", "__") + ".txt")).write_bytes(b)
        total += len(b)
        print(f"{len(b):>8}  {p}")
    else:
        print(f"  (not fetched, {f['size']} bytes)  {p}")
(OUT / "COMMIT.txt").write_text(f"{sha} {date}\n")
print("commit", sha, date, "| total bytes", total)
