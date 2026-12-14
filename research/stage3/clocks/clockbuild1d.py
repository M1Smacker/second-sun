"""Clock builder v1d = v1b (T204 secondary-phase seed) + v1c (T206 all-years period for local clocks). Claude, 14 Dec 2026, 8:36 pm.
clockbuild1, 1b and 1c are NOT changed (fresh tests 2 and 3 used them)."""
import sys, pathlib
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import clockbuild1 as C1
import clockbuild1b as C1B


def build(t, f, prior):
    t = np.asarray(t, float); f = np.asarray(f, float); o = np.argsort(t); t, f = t[o], f[o]
    r = C1B.build(t, f, prior)
    if r["status"] == "OK" and any(x.startswith("v1 local clock") for x in r["flags"]):
        p = dict(prior)
        if any(x.startswith("v1b:") for x in r["flags"]):          # seeded star: the all-years fit uses the seeded secondary too
            p.update(phs=float(r["phs"]), ws=float(r.get("ws", prior.get("ws", np.nan))))
        g = C1.C.build(t, f, p)
        if g["status"] == "OK":
            r = {**r, "P_global": g["P"], "eP_global": g["eP"]}
    return r


def predict(r, n):
    P = r.get("P_global", r["P"])
    return r["T0"] + n * P
