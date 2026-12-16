"""Build the T156 bench engine for Census Petrova 1.2 (Claude, 17 Dec 2026, Ahmed's yes 2:27 am: "bench, then switch").
Start: the FIX 114 study engine 059h (Petrova 1.0 + measured secondary phase, no clock mask), which Claude ran on 14 Dec (T156 888 -> 888).
Add the rest of Census Petrova 1.1 (ramp 1.0 -> 0.5 d; D6-5 second product abstains when it could not have seen the dip)
and the Petrova 1.2 fixes (petrova_mask FIX 134b, 135, 136; detect_v2 FIX 138), copied as text diffs from pinned_p11 -> pinned_p12.
Every edit asserts that its anchor text is present exactly once, so a silent no-op is impossible. Then PATCH_HASHES is rewritten."""
import hashlib, re, shutil, pathlib, difflib

AS = pathlib.Path(r"D:\second-sun-astra\research\astra\scripts")
SRC, DST = AS / "059h_engine", AS / "059p12_engine"
P11 = pathlib.Path(r"D:\second-sun\research\stage3\census_runner\pinned_p11")
P12 = pathlib.Path(r"D:\second-sun\research\stage3\census_runner\pinned_p12")
assert not DST.exists(), "engine already built"
shutil.copytree(SRC, DST, ignore=shutil.ignore_patterns("__pycache__"))


def rd(p): return p.read_bytes().decode("utf-8")
def wr(p, s): p.write_bytes(s.encode("utf-8"))


def sub1(name, old, new):
    p = DST / "source" / name; s = rd(p)
    assert s.count(old) == 1, (name, s.count(old), old[:60])
    wr(p, s.replace(old, new))


nl = lambda name: "\r\n" if "\r\n" in rd(DST / "source" / name) else "\n"

# 1. ramp 1.0 -> 0.5 d (Census Petrova 1.1)
sub1("stage3_core.py", "RAMP_D = 1.0 ", "RAMP_D = 0.5 ")
# 2. D6-5 tier rule (Census Petrova 1.1)
n = nl("stage3_core.py")
sub1("stage3_core.py", '    b = e["c8_best"]' + n + '    return "1A" if b >= C8_STRICT',
     '    b = e["c8_best"]' + n + '    x = e.get("c8_exp")                     # D6-5 (Census Petrova 1.1)' + n
     + '    if b < C8_LENIENT and x is not None and x == x and x < 3:' + n + '        return "1B"' + n + '    return "1A" if b >= C8_STRICT')
# 3. D6-5 expected SNR in stage2_search: copy the method and the two field lines from pinned_p11
p11s = rd(P11 / "stage2_search.py").replace("\r\n", "\n")
meth = re.search(r"\n(    def exp_snr\(self.*?\n)\n", p11s, re.S).group(1)
n = nl("stage2_search.py")
s = rd(DST / "source" / "stage2_search.py")
anchor_m = re.search(r"\n(_BUILDER_CLOCKS = None)", s)
# insert the method right before the first blank line that ends the class holding scores(): place after the line that the p11 file has before it
prev = p11s.split("    def exp_snr")[0].rstrip("\n").split("\n")[-1]
assert s.count(prev) == 1, ("method anchor", s.count(prev))
s = s.replace(prev, prev + n + n + meth.rstrip("\n").replace("\n", n))
c8x = '                c8x = [o[key].exp_snr(abs(e["depth_ppm"]), e["dur_h"]) for o in others]; c8x = [x for x in c8x if np.isfinite(x)]'
prevc = p11s.split(c8x)[0].rstrip("\n").split("\n")[-1]
assert s.count(prevc) == 1, ("c8x anchor", s.count(prevc))
s = s.replace(prevc, prevc + n + c8x)
old = "c8_best=max(c8) if c8 else None, c8_n=len(c8),"
assert s.count(old) == 1
s = s.replace(old, old + " c8_exp=(max(c8x) if c8x else None),")
wr(DST / "source" / "stage2_search.py", s)

# 4. Petrova 1.2: apply the pinned_p11 -> pinned_p12 diff of petrova_mask.py and detect_v2.py as replacement blocks
for name in ("petrova_mask.py", "detect_v2.py"):
    a = rd(P11 / name).replace("\r\n", "\n").split("\n"); b = rd(P12 / name).replace("\r\n", "\n").split("\n")
    n = nl(name); s = rd(DST / "source" / name).replace("\r\n", "\n")
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag == "equal":
            continue
        ctx = max(0, i1 - 2)
        old = "\n".join(a[ctx:i2 + 2]); new = "\n".join(a[ctx:i1] + b[j1:j2] + a[i2:i2 + 2])
        assert s.count(old) == 1, (name, tag, i1, s.count(old))
        s = s.replace(old, new)
    wr(DST / "source" / name, s.replace("\n", n))

# 5. PATCH_HASHES: every file that differs from the 059 engine copy is hash-pinned
h = DST / "033_harness.py"; t = rd(h)
blk = re.search(r"PATCH_HASHES = \{.*?\n\}", t, re.S).group(0)
names = ["stage3_core.py", "dataset.py", "stage2_search.py", "audit_all.py", "stage3_report.py", "petrova_mask.py", "detect_v2.py"]
hn = nl("../033_harness.py") if False else ("\r\n" if "\r\n" in t else "\n")
new = "PATCH_HASHES = {" + hn + "".join(f'    "{x}": "{hashlib.sha256((DST / "source" / x).read_bytes()).hexdigest().upper()}",{hn}' for x in names) + "}"
wr(h, t.replace(blk.replace("\n", hn) if hn == "\r\n" and "\r\n" not in blk else blk, new))
print("built", DST)
for x in names:
    print(x, hashlib.sha256((DST / "source" / x).read_bytes()).hexdigest()[:12])

# 6. Point the harness at its own output folder and copy the fixed plant choice and records from 059h (same T156_new B plants)
t = rd(h); assert t.count('"059h"') == 2 and t.count("059h_engine") == 1
wr(h, t.replace('"059h"', '"059p12"').replace("059h_engine", "059p12_engine"))
D = pathlib.Path(r"D:\second-sun-astra\data\astra")
(D / "059p12").mkdir()
shutil.copy2(D / "059h" / "chosen.json", D / "059p12" / "chosen.json")
shutil.copytree(D / "059h" / "records", D / "059p12" / "records")
print("output folder ready", D / "059p12")
