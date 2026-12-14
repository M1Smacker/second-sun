"""Clock builder v1b = v1 + T204 secondary-phase seed (Claude, 14 Dec 2026). clockbuild1.py is NOT changed (fresh test 2 uses it).
If v1 refuses because the joint fit found too few secondaries, find the secondary phase from the light itself
(T197 secfind, primary windows masked) and retry v1 with that phase and width. Never weakens a v1 refusal for any other reason."""
import sys, pathlib
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parents[2] / "pipeline")); sys.path.insert(0, str(HERE.parent / "t197"))
import clockbuild1 as C1
import petrova_mask as PM
import secfind as SF


def build(t, f, prior):
    t = np.asarray(t, float); f = np.asarray(f, float)
    b = C1.build(t, f, prior)
    if b["status"] == "OK" or "secondaries timed" not in b.get("reason", ""):
        return b
    c = dict(P=float(prior["P"]), T0=float(prior["T0"]), wp=float(prior["wp"]), eT0=0.0, eP=0.0, phs=np.nan, ws=np.nan)
    inside, _ = PM.windows(t, c)
    s = SF.find(t, f, c, inside)
    if not s.get("found"):
        return {**b, "reason": b["reason"] + "; v1b: no secondary found (" + s.get("reason", "") + ")"}
    old = prior.get("phs", np.nan)
    if np.isfinite(old) and abs(SF.dphase(s["phs"], old)) < 0.005:
        return {**b, "reason": b["reason"] + "; v1b: found secondary at the prior phase, nothing to retry"}
    r = C1.build(t, f, {**prior, "phs": float(s["phs"]), "ws": float(s["ws"])})
    if r["status"] == "OK":
        r["flags"] = [f"v1b: secondary phase seeded from the light ({s['phs']:.3f})"] + r["flags"]
        return r
    return {**b, "reason": b["reason"] + "; v1b retry at phase %.3f: %s" % (s["phs"], r.get("reason", ""))}
