"""Build the 1.7 bench engine (Claude, 20 Dec 2026, 12:05 pm): start 059p16_engine (with FIX 145/145b/146), apply pinned_p16 -> pinned_p17 diffs (L24, L25). Build the T156 bench engine for Census Petrova 1.6 (Claude, 20 Dec 2026, 2:57 am; 1.5 plus L22 deep-dip second-eclipse test, switch dp). Copied from make_bench_engine_p15.py:
start 059p16_engine, apply the pinned_p16 -> pinned_p17 diffs. (Old docstring follows.)
Start: 059p12_engine (the Petrova 1.2 bench, 886 of 1,986). Apply the pinned_p12 -> pinned_p13 text diffs (FIX 113 own dump times,
L16 star-size check inside unphysical(), L9 quarter-orbit flag 'quad') as replacement blocks; every block must match exactly once.
Switch the harness from VESPER_OPTS c6,p1 to c6,p1,dg,qd so the two new checks act. Then PATCH_HASHES is rewritten."""
import hashlib, re, shutil, pathlib, difflib

AS = pathlib.Path(r"D:\second-sun-astra\research\astra\scripts")
SRC, DST = AS / "059p16_engine", AS / "059p17_engine"
P12 = pathlib.Path(r"D:\second-sun\research\stage3\census_runner\pinned_p16")
P13 = pathlib.Path(r"D:\second-sun\research\stage3\census_runner\pinned_p17")
assert not DST.exists(), "engine already built"
shutil.copytree(SRC, DST, ignore=shutil.ignore_patterns("__pycache__"))
rd = lambda p: p.read_bytes().decode("utf-8")
wr = lambda p, s: p.write_bytes(s.encode("utf-8"))

for name in ("stage2_search.py", "stage3_core.py", "vopts.py"):
    a = rd(P12 / name).replace("\r\n", "\n").split("\n"); b = rd(P13 / name).replace("\r\n", "\n").split("\n")
    raw = rd(DST / "source" / name); n = "\r\n" if "\r\n" in raw else "\n"; s = raw.replace("\r\n", "\n")
    ops = [o for o in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes() if o[0] != "equal"]
    merged = []   # FIX 148 rebuild (20 Dec 2026, 12:23 pm): blocks closer than 5 lines overlap in context, so merge them into one replace
    for o in ops:
        if merged and o[1] - merged[-1][2] < 5: m = merged[-1]; merged[-1] = ("replace", m[1], o[2], m[3], o[4])
        else: merged.append(o)
    ops = merged
    for tag, i1, i2, j1, j2 in reversed(ops):
        ctx = max(0, i1 - 2)
        old = "\n".join(a[ctx:i2 + 2]); new = "\n".join(a[ctx:i1] + b[j1:j2] + a[i2:i2 + 2])
        assert s.count(old) == 1, (name, tag, i1, s.count(old))
        s = s.replace(old, new)
    wr(DST / "source" / name, s.replace("\n", n)); print(name, len(ops), "blocks")
shutil.copy2(P13 / "periodcheck_l18.py", DST / "source" / "periodcheck_l18.py")

for f in DST.glob("033_*.py"):
    t = rd(f)
    if "VESPER_OPTS='c6,p1,dg,qd,rp,lp,sb'" in t:
        wr(f, t.replace("VESPER_OPTS='c6,p1,dg,qd,rp,lp,sb'", "VESPER_OPTS='c6,p1,dg,qd,rp,lp,sb,dp'"))

h = DST / "033_harness.py"; t = rd(h)
blk = re.search(r"PATCH_HASHES = \{.*?\n\}", t, re.S).group(0)
names = re.findall(r'"([\w.]+\.py)":', blk)
for x in ("vopts.py", "periodcheck_l18.py"):
    if x not in names: names.append(x)
hn = "\r\n" if "\r\n" in t else "\n"
new = "PATCH_HASHES = {" + hn + "".join(f'    "{x}": "{hashlib.sha256((DST / "source" / x).read_bytes()).hexdigest().upper()}",{hn}' for x in names) + "}"
t = t.replace(blk, new)
assert t.count('"059p16"') >= 1 and t.count("059p16_engine") == 1, (t.count('"059p16"'), t.count("059p16_engine"))
wr(h, t.replace('"059p16"', '"059p17"').replace("059p16_engine", "059p17_engine"))
D = pathlib.Path(r"D:\second-sun-astra\data\astra")
(D / "059p17").mkdir()
shutil.copy2(D / "059p16" / "chosen.json", D / "059p17" / "chosen.json")
shutil.copytree(D / "059p16" / "records", D / "059p17" / "records")
print("built", DST, "hashed", names)
# 18 Dec 2026, 9:50 am: the generator asserts its output folders exist ("Output folders must be pre-created"). The first 1.5 start failed on this.
# Copy the empty folder tree from the 1.4 bench (folders only, no files) before running run.sh.
for d in (D / "059p16").rglob("*"):
    if d.is_dir() and "records" not in d.parts and "numba-cache" not in d.parts:
        (D / "059p17" / d.relative_to(D / "059p16")).mkdir(parents=True, exist_ok=True)
