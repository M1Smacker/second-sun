"""D2: are the reference files chosen by fix 033b safe, and the same as the frozen code's? (Claude, 30 Nov 2026, answering Codex 038 findings 1 and 2)

Codex 038 showed, with made-up files only, that a full path in a manifest's file column could get past the guard. It also said that nobody had
checked that the fix's path (data/<campaign>/<tic>/<file>) and the frozen code's path (the manifest's own path column) name the same file.
This reads manifest.csv (the code's own machine input, AGENTS rule 2), the catalogue's list column and file details (size, links).
It never opens a light file and prints counts only, never a star id. Every bad made-up row must be caught first (selftest)."""
import datetime, os, pathlib, re, stat, sys
import pandas as pd

ROOT = pathlib.Path("D:/second-sun")
DATA = ROOT / "data"
NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]*\.fits(\.gz)?")
D2_START = datetime.datetime(2026, 11, 30, 3, 55).timestamp()


def key(p):
    return os.path.normcase(os.path.normpath(str(p)))


def rows(man, campaign):
    """For each SPOC row, in the order the code reads it: (sector, fix path, frozen path, problems)."""
    out = []
    sp = man.drop_duplicates("file")
    for r in sp[sp.author == "SPOC"].itertuples():
        bad = []
        if not (isinstance(r.file, str) and NAME.fullmatch(r.file)):
            bad.append("file is not a plain name")
        if not re.fullmatch(r"\d+", str(r.tic)):
            bad.append("tic is not a plain number")
        try:
            sector = int(str(r.file).split("-s")[1][:4])
        except (IndexError, ValueError):
            sector = None
            bad.append("no sector in the name")
        fix = DATA / campaign / str(r.tic) / str(r.file)          # exactly how 033_inputs.py builds it
        folder = DATA / campaign / str(r.tic)
        if key(fix.parent) != key(folder) or not key(fix).startswith(key(DATA / campaign) + os.sep):
            bad.append("the fix path leaves data/<campaign>/<tic>")
        if key(fix) != key(r.path):
            bad.append("the fix path and the frozen path differ")
        out.append((sector, fix, r.path, bad))
    return out


def choose(table):
    fix, frozen = {}, {}
    for sector, a, b, _ in table:
        if sector is not None:
            fix.setdefault(sector, a)
            frozen.setdefault(sector, b)
    return fix, frozen


def selftest():
    good = "tess2020001000000-s0020-0000000000000012-0165-s_lc.fits"

    def man(file=good, tic=12, path=None, author="SPOC"):
        return pd.DataFrame([dict(tic=tic, author=author, file=file, bytes=1, path=path or str(DATA / "g2" / str(tic) / str(file)))])

    g1 = "D:/SECOND-SUN/DATA/g1/99/" + good
    cases = [("a normal row", man(), []),
             ("a full path to a G1 file (Codex 038's case)", man(file=g1, path=g1), ["file is not a plain name", "the fix path leaves data/<campaign>/<tic>"]),
             ("a parent step", man(file="../../g1/99/" + good), ["file is not a plain name", "the fix path leaves data/<campaign>/<tic>"]),
             ("a folder inside the name", man(file="x/" + good), ["file is not a plain name", "the fix path leaves data/<campaign>/<tic>"]),
             ("a backslash folder", man(file="x\\" + good), ["file is not a plain name"]),
             ("a tic that is a path", man(tic="../g1/99"), ["tic is not a plain number"]),
             ("the frozen path is another star's file", man(path=str(DATA / "g2" / "13" / good)), ["the fix path and the frozen path differ"]),
             ("the frozen path is in another campaign", man(path=str(DATA / "g1" / "12" / good)), ["the fix path and the frozen path differ"]),
             ("no sector in the name", man(file="nosector.fits"), ["no sector in the name"])]
    ok = True
    for name, m, want in cases:
        got = [b for x in rows(m, "g2") for b in x[3]]
        good_ = all(w in got for w in want) and (bool(want) or not got)
        ok &= good_
        print(("ok  " if good_ else "BAD ") + name, "->", got or "no problem")
    two = pd.concat([man(), man(file=good.replace("165", "166"), tic=13)], ignore_index=True)
    a, b = choose(rows(two, "g2"))
    good_ = len(a) == 1 and key(a[20]) == key(b[20]) == key(DATA / "g2" / "12" / good)
    ok &= good_
    print(("ok  " if good_ else "BAD ") + "the first SPOC row of a sector is chosen")
    print("SELF-TEST PASSED" if ok else "SELF-TEST FAILED")
    return ok


def linked(p):
    """True if this path or any folder above it, up to data/, is a link or another reparse point."""
    p = pathlib.Path(p)
    while True:
        s = os.lstat(p)
        if stat.S_ISLNK(s.st_mode) or (getattr(s, "st_file_attributes", 0) & 0x400):
            return True
        if key(p) == key(DATA):
            return False
        if p == p.parent:
            return True
        p = p.parent


def main():
    cat = pd.read_csv(ROOT / "targets" / "r1_targets.csv", comment="#")
    g1 = set(cat.loc[cat["list"] == "g1", "tic"].astype("int64"))
    bad_total = 0
    for campaign in ("g2", "g3"):
        path = DATA / campaign / "manifest.csv"
        man = pd.read_csv(path)
        table = rows(man, campaign)
        fix, frozen = choose(table)
        problems = {}
        for _, _, _, b in table:
            for x in b:
                problems[x] = problems.get(x, 0) + 1
        same = sum(key(fix[s]) == key(frozen[s]) for s in fix) if set(fix) == set(frozen) else 0
        size = dict(zip(man.drop_duplicates("file").file, man.drop_duplicates("file").bytes))
        miss = wrong = link = hard = 0
        for p in fix.values():
            if not p.is_file():
                miss += 1
                continue
            s = os.stat(p)
            wrong += s.st_size != int(size[p.name])
            hard += s.st_nlink != 1
            link += linked(p)
        in_g1 = sum(int(p.parent.name) in g1 for p in fix.values() if re.fullmatch(r"\d+", p.parent.name))
        changed = os.path.getmtime(path)
        before = changed < D2_START
        print(f"\n{campaign}: {len(man)} rows, {len(table)} different SPOC files, {len(fix)} sectors with a reference")
        print("  problems in all SPOC rows:", problems or "none")
        print(f"  same chosen file in the fix and the frozen code: {same} of {len(fix)} sectors")
        print(f"  chosen files: missing {miss}, size differs from the manifest {wrong}, a link in the path {link}, more than one hard link {hard}, G1 stars {in_g1}")
        print(f"  manifest last changed {datetime.datetime.fromtimestamp(changed):%d %b %I:%M %p}, before D2 started at 3:55 am: {before}")
        bad_total += len(problems) + (same != len(fix)) + miss + wrong + link + hard + in_g1 + (not before) + (not fix)
    print("\nALL REFERENCE CHECKS PASSED" if not bad_total else f"\nREFERENCE CHECK FAILED: {bad_total} kinds or counts of problem")
    return bad_total == 0


if __name__ == "__main__":
    sys.exit(0 if selftest() and main() else 1)
