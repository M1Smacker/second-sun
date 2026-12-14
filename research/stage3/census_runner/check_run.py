"""FIX 118 guard for census runs (Claude, 14 Dec 2026; outside the pinned copy, so the pinned hash is unchanged).
Usage: python check_run.py <run_dir> <prepared_set_manifest_csv>
Refuses (exit 1) when: a group file lacks the stage3 receipt; any event lacks a tier; a (tic, sector) appears in more than one file of the same folder;
or a manifest (tic, sector) with light has no group file in groups/ (a missing visit cannot be hidden by a duplicate). Prints the counts either way."""
import sys, json, glob, pathlib
import pandas as pd


def check(run, manifest):
    run = pathlib.Path(run); bad = []
    seen = {}
    for sub in ("groups", "groups_sap"):
        keys = []
        for p in sorted(glob.glob(str(run / sub / "*.json"))):
            g = json.load(open(p))
            if "stage3" not in g or g["stage3"] in (None, "", {}):
                bad.append(f"{sub}/{pathlib.Path(p).name}: no stage3 receipt")
            if any("tier" not in e for e in g.get("events", [])):
                bad.append(f"{sub}/{pathlib.Path(p).name}: event without tier")
            keys.append((int(g["tic"]), int(g["sector"])))
        dup = {k for k in keys if keys.count(k) > 1}
        if dup:
            bad.append(f"{sub}: duplicated visits {sorted(dup)[:5]}")
        seen[sub] = set(keys)
    m = pd.read_csv(manifest)
    want = {(int(a), int(b)) for a, b in zip(m.tic, m.sector)}
    miss = want - seen.get("groups", set())
    if miss:
        bad.append(f"groups: {len(miss)} manifest visits with no group file, e.g. {sorted(miss)[:5]}")
    print(f"groups {len(seen.get('groups', ()))}, sap {len(seen.get('groups_sap', ()))}, manifest visits {len(want)}, problems {len(bad)}")
    for b in bad[:20]:
        print("  ", b)
    return not bad


if __name__ == "__main__":
    sys.exit(0 if check(sys.argv[1], sys.argv[2]) else 1)
