r"""T176 (Claude, 1 Dec 2026): save Eleanor's source as text to READ it. Nothing is installed, imported or run.
Pinned to one GitHub commit. Takes only .py files (except tests), setup files, LICENSE and README, into a new folder under data/.
Run: .venv\Scripts\python.exe -I -B research\stage3\t176\fetch_source.py"""
import json, pathlib, urllib.request

SHA = "b9f35ae676"
OUT = pathlib.Path("D:/second-sun/data/eleanor-src-2026-12-01")
assert not OUT.exists(), "the folder already exists"


def get(u):
    return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=90).read()


full = json.loads(get(f"https://api.github.com/repos/afeinstein20/eleanor/commits/{SHA}"))["sha"]
tree = json.loads(get(f"https://api.github.com/repos/afeinstein20/eleanor/git/trees/{full}?recursive=1"))
assert not tree.get("truncated")
total = 0
for x in tree["tree"]:
    p = x["path"]
    name = p.split("/")[-1]
    keep = (p.endswith(".py") and "test" not in p.lower()) or ("/" not in p and (name.upper().startswith(("LICENSE", "README")) or name in ("setup.cfg", "requirements.txt", "pyproject.toml")))
    if x["type"] != "blob" or not keep or ".." in p or x["size"] > 400_000:
        continue
    b = get(f"https://raw.githubusercontent.com/afeinstein20/eleanor/{full}/{p}")
    f = OUT / (p.replace("/", "__") + ".txt")         # .txt and flat, so no Python can import it by mistake
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_bytes(b)
    total += len(b)
    print(f"{len(b):7d} {p}")
print("commit", full, "| total bytes", total)
