"""FIX 160 effect on Census 2 (Claude, 21 Dec 2026): recompute rep_f/rep_s for every saved event with pinned_p19.star_light (one product per sector)
and, as a reproduction check, with pinned_p18.star_light; write the p19 values into a copy of the groups; then load both with pinned_p18 stage3 and count
primary tier-1 by kind. Usage: fix160_regroup.py <batch>. Prints one CSV line: k, events, reproduced, real18, real19, flip18, flip19, lost real, lost flip, gained real, gained flip."""
import os, sys, glob, json, pathlib, shutil, importlib.util
k = int(sys.argv[1]); S = f"c_census{k}"; os.environ["SS_SET"] = S
runs = sorted(glob.glob(rf"D:\second-sun\data\census\b{k}\runs\{S}_pinned_*")); run = pathlib.Path(([r for r in runs if "p16" in r] or runs)[-1])
os.environ["VESPER_OPTS"] = json.load(open(run / "settings.json"))["opts"]
P18 = r"D:\second-sun\research\stage3\census_runner\pinned_p18"; sys.path.insert(0, P18)
import stage2_search as S18, stage3_report as R
spec = importlib.util.spec_from_file_location("s2p19", r"D:\second-sun\research\stage3\census_runner\pinned_p19\stage2_search.py"); S19 = importlib.util.module_from_spec(spec); spec.loader.exec_module(S19)
out = pathlib.Path(rf"D:\second-sun\data\census\p19cmp\groups_b{k}"); o18 = pathlib.Path(rf"D:\second-sun\data\census\p19cmp\groups18_b{k}")
for d in (out, o18): shutil.rmtree(d, ignore_errors=True); d.mkdir(parents=True)
L18, L19 = {}, {}; n = rep = 0
for f in sorted((run / "groups").glob("*.json")):
    g = json.load(open(f)); g18 = json.load(open(f))
    for e in g["events"]:
        if "rep_f" not in e: continue
        tic = int(e["tic"]); pth = [rf"D:\second-sun\data\census\b{k}\lc\{tic}\x.fits"]
        if not pathlib.Path(pth[0]).parent.exists(): pth = [rf"D:\second-sun\data\census\lc\{tic}\x.fits"]
        if tic not in L18: L18[tic] = S18.star_light(pth); L19[tic] = S19.star_light(pth)
        a = S18.rep_fields(L18[tic], tic, e, e["kind"]); b = S19.rep_fields(L19[tic], tic, e, e["kind"]); n += 1
        same = lambda x, y: (x is None and y is None) or (x is not None and y is not None and abs(x - y) < 1e-6 * max(1, abs(y)))
        rep += int(same(a.get("rep_f"), e["rep_f"]) and same(a.get("rep_s"), e["rep_s"]))
        e["rep_f"], e["rep_s"] = b.get("rep_f"), b.get("rep_s")
    for e in g18["events"]:
        if "rep_f" in e: e["rep_f"], e["rep_s"] = S18.rep_fields(L18[int(e["tic"])], int(e["tic"]), e, e["kind"]).get("rep_f"), S18.rep_fields(L18[int(e["tic"])], int(e["tic"]), e, e["kind"]).get("rep_s")
    json.dump(g18, open(o18 / f.name, "w"))
    json.dump(g, open(out / f.name, "w"))
T1 = ("1A", "1B", "1L")
A, _ = R.load(str(o18)); B, _ = R.load(str(out))
A = A[A.primary].reset_index(drop=True); B = B[B.primary].reset_index(drop=True)
c = lambda d, kd: int(((d.kind == kd) & d.tier.isin(T1)).sum()); ta, tb = A.tier.isin(T1), B.tier.isin(T1)
print(f"{k},{n},{rep},{c(A,'real')},{c(B,'real')},{c(A,'flip')},{c(B,'flip')},{int((ta&~tb&(A.kind=='real')).sum())},{int((ta&~tb&(A.kind=='flip')).sum())},{int((~ta&tb&(A.kind=='real')).sum())},{int((~ta&tb&(A.kind=='flip')).sum())}", flush=True)
