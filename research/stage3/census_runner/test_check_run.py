"""Tests for check_run (FIX 118 guard). Made-up copies of a real finished run in a temp folder; the real run is never touched."""
import sys, json, glob, shutil, tempfile, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import check_run as K
RUN = pathlib.Path(r"D:\second-sun\data\t201\chain\runs\c_t201_pinned_835ee253db32bf1d"); MAN = r"D:\second-sun\data\t201\chain\audit\best_per_star_sector.csv"


def copy():
    d = pathlib.Path(tempfile.mkdtemp()) / "run"; shutil.copytree(RUN, d); return d


def first(d, need_events=False):
    for p in sorted(glob.glob(str(d / "groups" / "*.json"))):
        g = json.load(open(p))
        if g["events"] or not need_events:
            return p, g


def test_clean():
    assert K.check(copy(), MAN)


def test_no_receipt():
    d = copy(); p, g = first(d); g.pop("stage3"); json.dump(g, open(p, "w")); assert not K.check(d, MAN)


def test_untiered_event():
    d = copy(); p, g = first(d, True); g["events"][0].pop("tier"); json.dump(g, open(p, "w")); assert not K.check(d, MAN)


def test_duplicate_hides_missing():
    d = copy(); fs = sorted(glob.glob(str(d / "groups" / "*.json")))
    g0 = json.load(open(fs[0])); pathlib.Path(fs[1]).unlink(); json.dump(g0, open(d / "groups" / "zz_dup.json", "w"))
    assert not K.check(d, MAN)


if __name__ == "__main__":
    for n, f in list(globals().items()):
        if n.startswith("test_"):
            f(); print("PASS", n)
