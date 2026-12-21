"""FIX 160 + FIX 162 effect on Census 2 (Claude, 21 Dec 2026, 2:50 pm). Corrects fix160_regroup.py, whose 1.9 arm imported pinned_p18's
periodcheck_l18 (sys.path order), so it measured FIX 160 only. Here pinned_p19's periodcheck_l18 is loaded explicitly and asserted.
The 1.8 arm is reused from data/census/p19cmp/groups18_b<k>; both arms are tiered by pinned_p18 stage3_report (FIX 164 is not in this test).
Usage: fix162_regroup.py <batch>. Prints: k, events, rep values changed vs 1.8, real18, real19, flip18, flip19, lost real, lost flip, gained real, gained flip."""
import os, sys, glob, json, pathlib, shutil, importlib.util
k = int(sys.argv[1]); S = f"c_census{k}"; os.environ["SS_SET"] = S
ROOT = pathlib.Path(r"D:\second-sun"); PIN = ROOT / "research/stage3/census_runner"
runs = sorted(glob.glob(str(ROOT / f"data/census/b{k}/runs/{S}_pinned_*"))); run = pathlib.Path(([r for r in runs if "p16" in r] or runs)[-1])
os.environ["VESPER_OPTS"] = json.load(open(run / "settings.json"))["opts"]
sys.path.insert(0, str(PIN / "pinned_p18"))
def from19(name, modname):
    sp = importlib.util.spec_from_file_location(modname, str(PIN / "pinned_p19" / f"{name}.py")); m = importlib.util.module_from_spec(sp); sys.modules[modname] = m; sp.loader.exec_module(m); return m
PC = from19("periodcheck_l18", "periodcheck_l18"); assert hasattr(PC, "_alias_pick") and "pinned_p19" in PC.__file__
import stage3_report as R
S19 = from19("stage2_search", "s2p19"); assert sys.modules["periodcheck_l18"] is PC
P = ROOT / "data/census/p19cmp"; o18 = P / f"groups18_b{k}"; out = P / f"groups162_b{k}"
shutil.rmtree(out, ignore_errors=True); out.mkdir(parents=True)
L = {}; n = ch = 0
for f in sorted(o18.glob("*.json")):
    g = json.load(open(f))
    for e in g["events"]:
        if "rep_f" not in e: continue
        tic = int(e["tic"]); pth = [str(ROOT / f"data/census/b{k}/lc/{tic}/x.fits")]
        if not pathlib.Path(pth[0]).parent.exists(): pth = [str(ROOT / f"data/census/lc/{tic}/x.fits")]
        if tic not in L: L[tic] = S19.star_light(pth)
        b = S19.rep_fields(L[tic], tic, e, e["kind"]); n += 1
        ch += (b.get("rep_f"), b.get("rep_s")) != (e["rep_f"], e["rep_s"]); e["rep_f"], e["rep_s"] = b.get("rep_f"), b.get("rep_s")
    json.dump(g, open(out / f.name, "w"))
T1 = ("1A", "1B", "1L"); A, _ = R.load(str(o18)); B, _ = R.load(str(out))
A = A[A.primary].reset_index(drop=True); B = B[B.primary].reset_index(drop=True); assert len(A) == len(B)
c = lambda d, kd: int(((d.kind == kd) & d.tier.isin(T1)).sum()); ta, tb = A.tier.isin(T1), B.tier.isin(T1)
print(f"{k},{n},{ch},{c(A,'real')},{c(B,'real')},{c(A,'flip')},{c(B,'flip')},{int((ta&~tb&(A.kind=='real')).sum())},{int((ta&~tb&(A.kind=='flip')).sum())},{int((~ta&tb&(A.kind=='real')).sum())},{int((~ta&tb&(A.kind=='flip')).sum())}", flush=True)
