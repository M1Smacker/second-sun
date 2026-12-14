"""Clock builder v1c = v1 + T206: when v1 returns a LOCAL last-year clock and the all-years fit was OK, attach the all-years period
(P_global, eP_global) so predictions far from the local year can use local phase + global period. clockbuild1.py unchanged. Claude, 14 Dec 2026."""
import sys, pathlib
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import clockbuild1 as C1


def build(t, f, prior):
    t = np.asarray(t, float); f = np.asarray(f, float); o = np.argsort(t); t, f = t[o], f[o]
    r = C1.build(t, f, prior)
    if r["status"] == "OK" and r["flags"] and r["flags"][0].startswith("v1 local clock"):
        g = C1.C.build(t, f, prior)
        if g["status"] == "OK":
            r = {**r, "P_global": g["P"], "eP_global": g["eP"]}
    return r


def predict(r, n):
    """Eclipse time for cycle n counted from r['T0']: local phase, global period when present."""
    P = r.get("P_global", r["P"])
    return r["T0"] + n * P
