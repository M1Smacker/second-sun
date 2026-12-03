"""T183 readiness pilot scorer (T183a; Claude, 3 Dec 2026).

Implements the ADOPTED rules in RULES-2026-12-03.md (AMENDMENT 1 = Donnie pass 5 section 1 text,
research/DONNIE-AUDIT-5-2026-12-03.md lines 32 to 41). Pure functions on plain dicts; no light,
no network. Every "missing" is a failure or NOT CLEAR, never a pass.
Tests: test_t183_score.py (11 negative fixtures + mutation check).
"""
from math import sqrt, cos, radians

Z95 = 1.644853626951          # one-sided 95% (Donnie pass 7 oracle)
TMAG_MAX, PBIN_MIN = 12.0, 7.0
POS_TOL_ARCSEC = 3.0
MIN_OOE_DAYS, MIN_CAD_8H = 12.0, 6
MIN_TARGET_FRAC, MAX_NEIGHBOUR_PPM = 0.8, 1000.0
TIMING_HMAX = 0.5             # hours
GATE2_NEED, GATE2_N, GATE2_PER_LANE = 27, 30, 15
REACH_MIN = 1.5
REVIEW_HMAX = 4.0
WEEK_TARGET = 60


# ------------------------------------------------------------------ Day 1 screen and identity
def screen(s):
    """'pass', 'provisional' (missing value), 'quarantine' (invalid or sentinel value) or 'fail' plus reason.
    s: tmag, pbin, detached (True/False/None). Only 'pass' and 'provisional' may enter a draw."""
    t, p, d = s.get("tmag"), s.get("pbin"), s.get("detached")
    for name, v in (("tmag", t), ("pbin", p)):
        if v is not None and not (isinstance(v, (int, float)) and v == v and abs(v) != float("inf")):
            return "quarantine", f"invalid {name}"
    if t is not None and (t == 0 or not (-2.0 < t < 25.0)):
        return "quarantine", "invalid or sentinel tmag"
    if p is not None and p <= 0:
        return "quarantine", "invalid or sentinel pbin"
    if t is not None and t >= TMAG_MAX:
        return "fail", "too faint"
    if p is not None and p <= PBIN_MIN:
        return "fail", "period 7 d or less (counted apart)"
    if d is False:
        return "fail", "not detached"
    if t is None or p is None or d is None:
        return "provisional", "missing value"
    return "pass", ""


def sep_arcsec(a, b):
    dra = (a[0] - b[0] + 180.0) % 360.0 - 180.0
    return 3600.0 * sqrt((dra * cos(radians((a[1] + b[1]) / 2))) ** 2 + (a[1] - b[1]) ** 2)


def propagate(ra, dec, pmra_masyr, pmdec_masyr, years):
    """Linear proper-motion propagation (pmra includes cos dec, as Gaia)."""
    return (ra + pmra_masyr * years / 3.6e6 / max(cos(radians(dec)), 1e-9), dec + pmdec_masyr * years / 3.6e6)


def identity_ok(s):
    """Target position at the TESS epoch must match the observed aperture centre within 3 arcsec,
    AFTER proper-motion propagation. Missing motion or epoch on a moving star is not a pass."""
    ra, dec, obs = s.get("ra"), s.get("dec"), s.get("obs_pos")
    if ra is None or dec is None or obs is None:
        return False, "missing position"
    pmra, pmdec, years = s.get("pmra"), s.get("pmdec"), s.get("years")
    if pmra is None or pmdec is None or years is None:
        return False, "missing proper motion or epoch"
    p = propagate(ra, dec, pmra, pmdec, years)
    sep = sep_arcsec(p, obs)
    return (sep <= POS_TOL_ARCSEC), f"{sep:.2f} arcsec"


def dedupe(systems):
    """One physical system once. Same TIC or same Gaia id collapse into the first (source priority order
    is the input order). A different source within 3 arcsec is QUARANTINED (both), never assumed same or
    different. Returns (kept ids, quarantined ids, collapsed {dropped: kept})."""
    from bisect import bisect_left, bisect_right, insort
    kept, quar, collapsed = [], set(), {}
    seen_tic, seen_gaia = {}, {}
    by_dec = []                                   # (dec, ra, id) of kept rows, sorted by dec: same pairwise rule, fast
    reach = POS_TOL_ARCSEC / 3600 + 1e-9
    for s in systems:
        sid = s["id"]
        own = seen_tic.get(s.get("tic")) or (seen_gaia.get(s.get("gaia")) if s.get("gaia") else None)
        if own is not None:
            collapsed[sid] = own
            continue
        lo, hi = bisect_left(by_dec, (s["dec"] - reach,)), bisect_right(by_dec, (s["dec"] + reach, float("inf")))
        for dec, ra, k in by_dec[lo:hi]:
            if sep_arcsec((s["ra"], s["dec"]), (ra, dec)) <= POS_TOL_ARCSEC:
                quar.update({sid, k})
        insort(by_dec, (s["dec"], s["ra"], sid))
        kept.append(sid)
        seen_tic[s.get("tic")] = sid
        if s.get("gaia"):
            seen_gaia[s["gaia"]] = sid
    return [k for k in kept if k not in quar], sorted(quar), collapsed


# ------------------------------------------------------------------ sectors and exposure
def sector_usable(sec):
    """A sector is 'listed' until its file passes every check. sec: product, version_ok, identity_ok,
    ooe_days, min_cad_8h. Missing field = not usable."""
    need = ("product", "version_ok", "identity_ok", "ooe_days", "min_cad_8h", "target_frac", "neighbour_ppm")
    if any(sec.get(k) is None for k in need):
        return False, "missing " + ",".join(k for k in need if sec.get(k) is None)
    if not (sec["version_ok"] and sec["identity_ok"]):
        return False, "product or identity"
    if sec["ooe_days"] < MIN_OOE_DAYS:
        return False, "under 12 clean out-of-eclipse days"
    if sec["min_cad_8h"] < MIN_CAD_8H:
        return False, "under 6 cadences in an 8 h template"
    if sec["target_frac"] < MIN_TARGET_FRAC:
        return False, "target flux fraction under 0.8"
    if sec["neighbour_ppm"] >= MAX_NEIGHBOUR_PPM:
        return False, "a neighbour could mimic 1,000 ppm"
    return True, ""


def exposure_days(sectors):
    """Usable out-of-eclipse days, each (star, sector) counted ONCE across products (keep the larger)."""
    best = {}
    for s in sectors:
        ok, _ = sector_usable(s)
        if ok:
            k = s["sector"]
            best[k] = max(best.get(k, 0.0), s["ooe_days"])
    return sum(best.values())


# ------------------------------------------------------------------ timing trial
def timing_trial(pred, meas):
    """pred: P, t_pri, t_sec, w14_h (training only), labels sealed. meas: list of dicts
    {label, t, sigma_h} measured in the held-out sector (no refit). Returns ('pass'|'fail', reason)."""
    tol_h = min(pred["w14_h"] / 4.0, TIMING_HMAX)
    got = {"primary": [], "secondary": []}
    for m in meas:
        if m.get("t") is None:
            continue
        if m["label"] not in ("primary", "secondary"):
            return "fail", "extra eclipse not in the hypothesis"
        got[m["label"]].append(m)
    if not got["primary"] or not got["secondary"]:
        return "fail", "missing primary or secondary"
    P = pred["P"]
    for lab, t0 in (("primary", pred["t_pri"]), ("secondary", pred["t_sec"])):
        for m in got[lab]:
            n = round((m["t"] - t0) / P)
            res_h = round(abs(m["t"] - (t0 + n * P)) * 86400, 3) / 3600   # seconds, rounded to 1 ms (stated policy)
            if m.get("sigma_h") is None or m["sigma_h"] > tol_h / 2:
                return "fail", f"{lab} centre too uncertain"
            if res_h > tol_h:
                other = pred["t_sec"] if lab == "primary" else pred["t_pri"]
                k = round((m["t"] - other) / P)
                if round(abs(m["t"] - (other + k * P)) * 86400, 3) / 3600 <= tol_h:
                    return "fail", "label swap"
                for f in (0.5, 2.0):
                    j = round((m["t"] - t0) / (P * f))
                    if abs(m["t"] - (t0 + j * P * f)) * 24 <= tol_h:
                        return "fail", f"alias {f}x"
                return "fail", f"{lab} residual {res_h:.2f} h > {tol_h:.2f} h"
    return "pass", ""


# ------------------------------------------------------------------ gates
def wilson_lower(x, n, z=Z95):
    if n == 0:
        return 0.0
    p = x / n
    return (p + z * z / (2 * n) - z * sqrt(p * (1 - p) / n + z * z / (4 * n * n))) / (1 + z * z / n)


def gate1(lanes):
    """lanes: {name: dict(passed, attempts, queued, cap, budget)}. Projection per lane = Wilson lower bound
    x min(queued, cap, budget); summed, no fill across lanes."""
    proj = 0.0
    for L in lanes.values():
        proj += wilson_lower(L["passed"], L["attempts"]) * min(L["queued"], L["cap"], L["budget"])
    return ("scale trial justified" if proj >= WEEK_TARGET else "60/week not established"), round(proj, 2)


def gate2(trials):
    """trials: list of (lane, outcome) in LOCKED order; only the first 15 per lane count.
    outcome 'pass' | 'fail' | 'unassessable' (unassessable is a failure). Needs 30 attempts."""
    first = {}
    for lane, out in trials:
        first.setdefault(lane, [])
        if len(first[lane]) < GATE2_PER_LANE:
            first[lane].append(out)
    n = sum(len(v) for v in first.values())
    passed = sum(o == "pass" for v in first.values() for o in v)
    if n < GATE2_N:
        return "NOT CLEAR", passed, n
    return ("pass" if passed >= GATE2_NEED else "fail"), passed, n


def gate3(reach_new, reach_ref):
    if not reach_ref or reach_new is None:
        return "NOT CLEAR", None
    r = reach_new / reach_ref
    return ("pass" if r >= REACH_MIN else "fail"), round(r, 3)


def gate4(alarms_by_star, minutes_real, minutes_flip, stars_per_week):
    """alarms_by_star: {star: (n_real, n_flip)} from a timed replay. Workload upper bound uses
    star-clustered uncertainty (a star, not a dip, is the unit)."""
    k = len(alarms_by_star)
    if k < 2:
        return "NOT CLEAR", None
    per = [r * minutes_real + f * minutes_flip for r, f in alarms_by_star.values()]
    mean = sum(per) / k
    sd = sqrt(sum((x - mean) ** 2 for x in per) / (k - 1))
    upper_min_per_star = mean + Z95 * sd          # per-star planning bound: one heavy star widens it
    hours = upper_min_per_star * stars_per_week / 60.0
    return ("pass" if hours <= REVIEW_HMAX else "fail"), round(hours, 2)


def verdict(gates):
    """gates: list of 'pass' | 'fail' | 'NOT CLEAR'. Gate 1 passes only as 'scale trial justified'."""
    g = ["pass" if x == "scale trial justified" else ("fail" if x == "60/week not established" else x) for x in gates]
    if "NOT CLEAR" in g:
        return "NOT CLEAR"
    return "PASS (capped validation tranche only)" if all(x == "pass" for x in g) else "FAIL"
