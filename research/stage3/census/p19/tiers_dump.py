"""Petrova 1.9 draft check (Claude, 21 Dec 2026): load one saved Census 2 run with a given pin folder (its own load = enrich + apply_v7, which reads the
star light for the repeat rules) and dump the primary events' tiers. Usage: tiers_dump.py <batch> <pin folder name>. Writes data/census/p19cmp/<pin>_b<k>.csv."""
import os, sys, glob, pathlib, json
k = int(sys.argv[1]); pin = sys.argv[2]; S = f"c_census{k}"; os.environ["SS_SET"] = S
runs = sorted(glob.glob(rf"D:\second-sun\data\census\b{k}\runs\{S}_pinned_*")); run = [r for r in runs if "p16" in r] or runs
os.environ["VESPER_OPTS"] = json.load(open(pathlib.Path(run[-1]) / "settings.json"))["opts"]
sys.path.insert(0, rf"D:\second-sun\research\stage3\census_runner\{pin}")
import stage3_report as R
ev, _ = R.load(str(pathlib.Path(run[-1]) / "groups")); P = ev[ev.primary]
cols = [c for c in ("tic", "sector", "product", "kind", "center", "dur_h", "depth_ppm", "snr", "tier") if c in P.columns]
P[cols].to_csv(rf"D:\second-sun\data\census\p19cmp\{pin}_b{k}.csv", index=False); print(k, pin, len(P), flush=True)
