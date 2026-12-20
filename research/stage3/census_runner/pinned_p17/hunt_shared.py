"""L11 (Petrova 1.6, 20 Dec 2026): hunt-wide shared-time flag, run automatically after a hunt's batches (no longer a manual step that can be skipped).
A tier-1 event is flagged `l11_shared` when at least 3 OTHER stars have an event of EITHER kind (real or upside-down) within 0.1 d, in the same sector and
camera, pooled over ALL batches of the hunt. The pool is the same for real and upside-down, so the flag treats data and control alike (as common_moment_n does
inside one batch). Adopted as a DEMOTE label on 16 Dec 2026 (PETROVA-LESSONS-REGISTER L11).
Usage (cwd = this folder): python hunt_shared.py <first_batch> <last_batch> <label>
Writes D:\\second-sun\\data\\census\\hunt_shared_<label>_PRIVATE.csv (every tier-1 event of both kinds, with n_other and l11_shared) and prints counts."""
import sys, glob, pathlib
import numpy as np, pandas as pd

WINDOW_D, MIN_OTHER = 0.1, 3
OUT = pathlib.Path(r"D:\second-sun\data\census")


def load_batch(k):
    """Primary events of both kinds for batch k, from its latest run. stage3_report reads the batch's target table from SS_SET at import, so each batch is
    loaded in its own subprocess and cached next to the run (primary_events_<run>_PRIVATE.csv)."""
    import os, subprocess
    runs = sorted(glob.glob(str(OUT / f"b{k}" / "runs" / f"c_census{k}_pinned_*")))
    if not runs:
        return None
    pin = os.environ.get("CENSUS_PIN", "")                  # FIX 150 (20 Dec 2026): pick the run of the pinned version, else the newest; never alphabetical order
    mine = [r for r in runs if pin and f"_{pin}_" in r.replace(f"c_census{k}_", "_")] if pin else []
    run = pathlib.Path(max(mine or runs, key=lambda r: pathlib.Path(r).stat().st_mtime)); cache = OUT / f"b{k}" / f"primary_events_{run.name}_PRIVATE.csv"
    if not cache.exists():
        code = ("import stage3_report as R; ev, _ = R.load(r'%s'); "
                "ev[ev.primary][['kind','tic','sector','camera','center','tier','depth_ppm','snr']].to_csv(r'%s', index=False)") % (run / "groups", cache)
        env = dict(os.environ, SS_SET=f"c_census{k}")
        r = subprocess.run([sys.executable, "-B", "-c", code], cwd=pathlib.Path(__file__).parent, env=env, capture_output=True, text=True)
        if r.returncode != 0 or not cache.exists():
            raise RuntimeError(f"batch {k}: {r.stderr[-400:]}")
    E = pd.read_csv(cache); E["batch"] = k; E["run"] = run.name
    return E


def flag(E, window_d=WINDOW_D, min_other=MIN_OTHER):
    """E: events of both kinds (columns tic, sector, camera, center). Returns n_other per row: distinct OTHER stars with any event within window_d, same sector and camera."""
    n = np.zeros(len(E), int); pos = {ix: i for i, ix in enumerate(E.index)}
    for _, g in E.groupby(["sector", "camera"]):
        c, t = g.center.values, g.tic.values
        for ix, ci, ti in zip(g.index, c, t):
            m = (np.abs(c - ci) < window_d) & (t != ti)
            n[pos[ix]] = len(set(t[m]))
    return n


def main():
    a, b, label = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    parts, missing = [], []
    for k in range(a, b + 1):
        x = load_batch(k)
        (missing.append(k) if x is None else parts.append(x))
    E = pd.concat(parts, ignore_index=True)
    E["n_other"] = flag(E); E["l11_shared"] = E.n_other >= MIN_OTHER
    t1 = E[E.tier.astype(str).isin(["1A", "1L", "1B"])]
    t1.to_csv(OUT / f"hunt_shared_{label}_PRIVATE.csv", index=False)
    print(f"L11 hunt-wide shared-time flag, batches {a} to {b} ({len(parts)} read, missing {missing}); pooled events {len(E)} of both kinds")
    for kind in ("real", "flip"):
        x = t1[t1.kind == kind]
        print(f"  {kind}: tier-1 {len(x)}, flagged {int(x.l11_shared.sum())}, left {int((~x.l11_shared).sum())}")


if __name__ == "__main__":
    main()
