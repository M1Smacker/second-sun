r"""FIX 107: the fixed guard must choose exactly the same real reference files as the version D2 ran. Claude, 30 Nov 2026.
Reads the G2 and G3 manifests only (AGENTS rule 2 machine inputs). It compares paths, opens no light, calls no dump reader and prints counts only.
Run: .venv\Scripts\python.exe -I -B research\stage3\d2\fix107_real_check.py"""
import importlib.util, pathlib, subprocess, sys, tempfile, types
import pandas as pd

REPO = pathlib.Path("D:/second-sun")
REAL = (REPO / "data").resolve()
now = REPO / "research/astra/scripts/033_inputs.py"
old = pathlib.Path(tempfile.mkdtemp(prefix="fix107_old_")) / "033_inputs_old.py"
old.write_bytes(subprocess.run(["git", "-C", str(REPO), "show", "033f71a7:research/astra/scripts/033_inputs.py"],
                               capture_output=True, check=True).stdout)


def choose(source, data, campaign, manifest):
    sys.modules["033_harness"] = types.SimpleNamespace(DATA=data, OUT=data / "astra" / "033")
    spec = importlib.util.spec_from_file_location("under_test", source)
    M = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(M)
    guard = types.SimpleNamespace(data=REAL, seen={"g2": set(), "g3": set()}, reads=set())
    S2 = types.SimpleNamespace(S={}, dumps_for=lambda sector: sys.exit("the dump reader must never run here"))
    M.frozen_dump_references(guard, campaign, S2, manifest)
    assert not guard.reads, "a file was made readable"
    return S2.S["spoc_by_sector"]


bad = 0
for data in (REPO / "data", pathlib.Path("D:/second-sun-astra/data")):
    for campaign, n in (("g2", 108), ("g3", 56)):
        manifest = pd.read_csv(REAL / campaign / "manifest.csv")
        a, b = choose(old, data, campaign, manifest), choose(now, data, campaign, manifest)
        same = a == b and list(a) == list(b) and len(b) == n
        bad += not same
        print("same" if same else "DIFFERENT", campaign, "through", data.parent.name, "| sectors: old", len(a), "new", len(b), "expected", n)
sys.exit(1 if bad else 0)
