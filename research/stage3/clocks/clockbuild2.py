"""Census clock builder v2 = v1 logic on clockcore2 (1-min timing floor, jackknife error floor). v1 doc follows.
Census clock builder v1. Claude, 13 Dec 2026, 2:35 am. v0 (clockbuild.py) stays frozen as the record of its
preregistered design test (gate FAILED 14/20, RESULT-2026-12-13.md). v1 adds the two fixes that test pointed to:
  A. long-period stars with only 2 or 3 timed primaries: secondary eclipses are timed too and fitted jointly
     (T = T0 + n P + s S, s = 1 for a secondary, S = secondary offset), so 2 primaries plus 2 secondaries can make a clock;
  B. timing not linear (reduced chi-square over CHI_NL, or a per-year period check failing): refit on the LAST TESS year
     of light only ("local clock"), which is what predicting the next sectors needs, with errors from that fit.
Settings fixed before any v1 number was seen. v1 must be scored on FRESH stars (not the v0 design stars)."""
import numpy as np
import clockcore2 as C

CHI_NL = 4.0           # reduced chi-square above this: timing treated as not linear
MIN_TOTAL = 4          # joint fit needs this many timed eclipses in all
MIN_PRIM_JOINT = 2     # of which at least this many primaries
MIN_SEC_JOINT = 1      # and at least this many secondaries


def _last_year(t):
    gaps = np.where(np.diff(t) > C.YEAR_GAP)[0]
    return t >= (t[gaps[-1] + 1] if len(gaps) else t.min())


def joint(t, f, prior):
    """Joint primary + secondary timing fit. prior needs P, T0, wp and optionally phs, ws."""
    P0, T00, w0 = float(prior["P"]), float(prior["T0"]), float(prior["wp"])
    phs = float(prior["phs"]) if np.isfinite(prior.get("phs", np.nan)) else 0.5
    ws = float(prior["ws"]) if np.isfinite(prior.get("ws", np.nan)) else w0
    o = np.argsort(t); t, f = t[o], f[o]
    r = C._flatten(t, f) - 1; ok = np.isfinite(r); t, r = t[ok], r[ok]
    out = dict(status="REFUSE", reason="", P=P0, T0=T00, eT0=np.nan, eP=np.nan, wp=w0, ws=np.nan, phs=np.nan, n_timed=0, span_cyc=0,
               chi2r=np.nan, flags=["v1 joint primary+secondary fit"], prior_offset_h=np.nan)
    if len(t) < 100:
        out["reason"] = "too little light"; return out
    span_n = (t.max() - t.min()) / P0
    search = min(max(2 * w0, 0.004 * P0 * max(span_n, 1) ** 0.5, 2 / 24), P0 / 4)
    pr, _ = C.time_eclipses(t, r, P0, T00, w0, search)
    se, _ = C.time_eclipses(t, r, P0, T00 + phs * P0, ws, min(search, phs * P0 / 3, (1 - phs) * P0 / 3))
    if len(pr) < MIN_PRIM_JOINT or len(se) < MIN_SEC_JOINT or len(pr) + len(se) < MIN_TOTAL:
        out["reason"] = f"joint: {len(pr)} primaries and {len(se)} secondaries timed (need {MIN_PRIM_JOINT}+{MIN_SEC_JOINT}, {MIN_TOTAL} in all)"
        out["n_timed"] = len(pr) + len(se); return out
    n = np.array([x[0] for x in pr] + [x[0] for x in se], float)
    s = np.array([0] * len(pr) + [1] * len(se), float)
    T = np.array([x[1] for x in pr] + [x[1] for x in se]); e = np.array([x[2] for x in pr] + [x[2] for x in se])
    span = int(n.max() - n.min())
    if span < C.MIN_SPAN:
        out.update(reason=f"joint: timed eclipses span {span} cycles (need {C.MIN_SPAN})", n_timed=len(n)); return out
    w = 1 / e ** 2
    nref = np.round(np.sum(w * n) / np.sum(w))
    A = np.vstack([np.ones(len(n)), n - nref, s]).T
    cov = np.linalg.inv(A.T @ (A * w[:, None]))
    T0, P, S = cov @ (A.T @ (w * T))
    res = T - A @ np.array([T0, P, S])
    dof = max(len(n) - 3, 1); chi2r = float(np.sum((res / e) ** 2) / dof); scale = np.sqrt(max(chi2r, 1.0))
    rms = float(np.sqrt(np.mean(res ** 2)))
    wp, wok = C.width_from_fold(t, r, P, T0, w0, C._noise(r))
    if rms > C.MAX_RMS_FRAC * wp:
        out.update(reason=f"joint: timing RMS {rms*1440:.1f} min over {C.MAX_RMS_FRAC} of the width", n_timed=len(n), chi2r=round(chi2r, 3)); return out
    out.update(status="OK", P=float(P), T0=float(T0), eT0=float(np.sqrt(cov[0, 0]) * scale), eP=float(np.sqrt(cov[1, 1]) * scale), wp=wp,
               ws=ws, phs=float((S / P) % 1.0), n_timed=int(len(n)), span_cyc=span, chi2r=round(chi2r, 3), rms_min=round(rms * 1440, 2),
               prior_offset_h=round(float(((T0 - T00) / P0 - np.round((T0 - T00) / P0)) * P0 * 24), 3))
    if not wok:
        out["flags"].append("width not measurable; prior width kept")
    return out


def build(t, f, prior):
    t = np.asarray(t, float); f = np.asarray(f, float)
    o = np.argsort(t); t, f = t[o], f[o]
    b = C.build(t, f, prior)
    nonlinear = (b["status"] == "OK" and (np.isfinite(b["chi2r"]) and b["chi2r"] > CHI_NL or any("not linear" in x for x in b["flags"]))) \
        or (b["status"] == "REFUSE" and "timing residual RMS" in b["reason"])
    if nonlinear:
        k = _last_year(t)
        seed = dict(P=b["P"], T0=b["T0"], wp=b["wp"]) if b["status"] == "OK" else dict(prior)
        loc = C.build(t[k], f[k], seed)
        if loc["status"] != "OK":
            loc = joint(t[k], f[k], {**prior, **seed})
        if loc["status"] == "OK":
            loc["flags"] = ["v1 local clock from the last TESS year (timing not linear over all years)"] + loc["flags"]
            return loc
        b["flags"].append("v1: local refit failed: " + loc["reason"])
        if b["status"] == "OK":
            b["flags"].append("v1: kept the all-years clock although timing is not linear")
        return b
    if b["status"] == "REFUSE" and b["reason"].startswith("only") and "primaries timed" in b["reason"]:
        j = joint(t, f, prior)
        return j if j["status"] == "OK" else {**b, "reason": b["reason"] + "; " + j["reason"]}
    return b
