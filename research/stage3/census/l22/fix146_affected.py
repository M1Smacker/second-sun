"""FIX 146 (Claude, 20 Dec 2026, 5:45 am): find the 1.6 bench star-sectors whose stored L22 fields change under the fixed deep_rep_fields
(a passing period wins). deep_light reads the star's ORIGINAL files in the bench (no plant), so recomputing from data/<campaign>/<tic> gives
exactly what the fixed code would store. Prints the affected star-sectors; with --apply moves their completion markers aside so the generator redoes them."""
import os, sys, json, glob, pathlib
sys.path.insert(0, r"D:\second-sun\research\stage3\census_runner\pinned_p16"); os.environ.setdefault("SS_SET", "c_census101"); os.environ.setdefault("VESPER_OPTS", "c6,p1")
import stage2_search as S2
B = pathlib.Path(r"D:\second-sun-astra\data\astra\059p16"); aff = set(); n = ch = 0; DL = {}
for c in ("g2", "g3"):
    for f in glob.glob(str(B / f"generated-B-{c}" / "T156_new" / "trial-*" / "*" / "groups*" / "*.json")):
        g = json.load(open(f))
        for e in g["events"]:
            if e.get("dp_P") is None: continue
            n += 1; tic = int(e["tic"])
            if (c, tic) not in DL: DL[(c, tic)] = S2.deep_light(sorted(glob.glob(rf"D:\second-sun\data\{c}\{tic}\*.fits")))
            r = S2.deep_rep_fields(DL[(c, tic)], tic, e, e["kind"])
            if (r["dp_f"], r["dp_z"]) != (e["dp_f"], e["dp_z"]) and not (r["dp_f"] is not None and e["dp_f"] is not None and abs(r["dp_f"] - e["dp_f"]) < 1e-9 and abs(r["dp_z"] - e["dp_z"]) < 1e-9):
                ch += 1; aff.add((c, tic, int(g["sector"])))
print(f"events with an L22 period: {n}; changed by FIX 146: {ch}; star-sectors to redo: {len(aff)}")
for a in sorted(aff): print("  ", a)
if "--apply" in sys.argv:
    for c, tic, sec in aff:
        m = B / f"generated-B-{c}" / f"T156_new-group-{tic}-{sec}.complete.json"
        if m.exists(): m.rename(m.with_suffix(".prefix146")); print("marker moved", m.name)
