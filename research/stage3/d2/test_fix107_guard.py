r"""FIX 107: the D2 dump-reference guard must accept only <data>/<campaign>/<tic>/<plain file name>, and only when that is also the
manifest's own path. Claude, 30 Nov 2026. Made-up text files in the PC's temp folder only: no real light, manifest, search or numba.
Run: .venv\Scripts\python.exe -I -B research\stage3\d2\test_fix107_guard.py [other 033_inputs.py]   (exit 1 = a check failed)"""
import importlib.util, pathlib, sys, tempfile, types
import pandas as pd

SRC = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).parents[2] / "astra" / "scripts" / "033_inputs.py"
ROOT = pathlib.Path(tempfile.mkdtemp(prefix="fix107_")).resolve()
DATA = ROOT / "data"
NAME = "tess0000-s0005-made-up.fits"
for rel in (f"g2/111/{NAME}", f"g2/222/{NAME}", f"g1/999/{NAME}", f"g3/111/{NAME}"):
    (DATA / rel).parent.mkdir(parents=True, exist_ok=True)
    (DATA / rel).write_text("made up")
sys.modules["033_harness"] = types.SimpleNamespace(DATA=DATA, OUT=DATA / "astra" / "033")
spec = importlib.util.spec_from_file_location("inputs_under_test", SRC)
M = importlib.util.module_from_spec(spec)
spec.loader.exec_module(M)


def run(row, campaign="g2"):
    """Returns (accepted, what the fake reader opened, whether access was taken back)."""
    guard = types.SimpleNamespace(data=DATA, seen={"g2": {"111"}, "g3": {"111"}}, reads=set())
    opened = []

    def reader(sector):
        p = pathlib.Path(S2.S["spoc_by_sector"][sector]).resolve()
        assert p in guard.reads, "not allowed inside dumps_for"
        opened.append(p)
        return [1.0]
    S2 = types.SimpleNamespace(S={}, dumps_for=reader)
    try:
        M.frozen_dump_references(guard, campaign, S2, pd.DataFrame([row]))
        S2.dumps_for(5)
    except (PermissionError, ValueError, OSError):
        return False, opened, not guard.reads
    return True, opened, not guard.reads


def row(**k):
    r = dict(tic=111, author="SPOC", file=NAME, path=str(DATA / "g2" / "111" / NAME))
    r.update(k)
    return r


g1 = str(DATA / "g1" / "999" / NAME)
bad = {
    "full path to another campaign (Codex 038)": row(file=g1, path=g1),
    "full path to another campaign, good path column": row(file=g1),
    "full path to its own file": row(file=str(DATA / "g2" / "111" / NAME)),
    "climbs to another star": row(file=f"../222/{NAME}", path=str(DATA / "g2" / "222" / NAME)),
    "climbs to another campaign": row(file=f"../../g1/999/{NAME}", path=g1),
    "backslash climb": row(file="/".join(["..", "..", "g1", "999", NAME]).replace("/", chr(92)), path=g1),
    "drive letter without a slash": row(file="C:" + NAME),
    "alternate data stream": row(file=NAME + ":x"),
    "star field is a path": row(tic="../g1/999", path=g1),
    "star field has a sign": row(tic="-111"),
    "path column names another star": row(path=str(DATA / "g2" / "222" / NAME)),
    "path column names another campaign": row(path=str(DATA / "g3" / "111" / NAME)),
    "path column is empty": row(path=float("nan")),
    "path column is relative": row(path=f"data/g2/111/{NAME}"),
    "file does not exist": row(file="tess0000-s0005-missing.fits", path=str(DATA / "g2" / "111" / "tess0000-s0005-missing.fits")),
}
failed = 0
ok, opened, closed = run(row())
good = ok and opened == [DATA / "g2" / "111" / NAME] and closed
print("ok  " if good else "FAIL", "a normal row is accepted, only its own file is opened, and access is taken back")
failed += not good
for name, r in bad.items():
    ok, opened, closed = run(r)
    good = not ok and not opened and closed
    print("ok  " if good else "FAIL", "refused and nothing opened:", name)
    failed += not good
print(f"{len(bad) + 1 - failed} of {len(bad) + 1} passed")
sys.exit(1 if failed else 0)
