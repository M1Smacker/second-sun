"""Re-tier a finished census run with the Census Petrova 1.1 code (pinned_p11: FIX 114) without searching again (Claude, 14 Dec 2026).
Copies <run> to <run>_p11 and re-applies stage3_core.enrich_group to every group's events (idempotent); the original run is not touched.
Usage (cwd = pinned_p11, SS_SET=<set>, VESPER_OPTS=c6,p1): python ../retier_p11.py"""
import os, sys, glob, json, shutil; sys.path.insert(0, os.getcwd())
import pandas as pd
import dataset as DS, stage3_core as C
src = [r for r in sorted(glob.glob(str(DS.RUNS / f"{DS.NAME}_pinned_*"))) if not r.endswith("_p11")][-1]; dst = src + "_p11"
if os.path.exists(dst):
    shutil.rmtree(dst)
shutil.copytree(src, dst)
eph = C.Ephem(pd.read_csv(C.TARGETS, comment="#"), C.eb_widths()); qlp = C.qlp_only_tics(); n = ch = 0
for sub in ("groups", "groups_sap"):
    for f in glob.glob(os.path.join(dst, sub, "*.json")):
        g = json.load(open(f)); old = [e.get("tier") for e in g["events"]]
        g["events"] = C.enrich_group(g, eph, qlp); ch += sum(a != e.get("tier") for a, e in zip(old, g["events"])); n += 1
        json.dump(g, open(f, "w"))
print("re-tiered", n, "group files ->", dst, "| tier changes", ch)
