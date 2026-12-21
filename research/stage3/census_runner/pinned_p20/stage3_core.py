"""Stage 3 preparation, pure parts (Phase E1; Compass review 2026-10-27: research/compass-reviews/2026-10-27-phase-e1-plan.md).
No search runs here, no heavy imports. Rule C5 (distance from the catalogue eclipse phases), the second-product state, the QLP-only label and the
tier of an event; plus the settings hash used to freeze a run. Real events never leave D:\\second-sun\\data (git-ignored)."""
import json, hashlib, pathlib
import numpy as np, pandas as pd
import dataset as DS
import vopts as V

ROOT = pathlib.Path(r"D:\second-sun")
TARGETS = DS.TARGETS                # dataset.py: G1 by default, G2 when SS_SET=g2 (the same code reads either)
MANIFEST = DS.MANIFEST
BEST = DS.BEST
PH_D = 0.35                         # rule C5: same value as stage2_report.py (flag, never delete)
BURST_MIN = 3                       # same-moment events on other stars that make a burst (stage2_report.py)
C8_STRICT, C8_LENIENT = 4.0, 3.0    # second-product SNR: confirmed / weakly confirmed
# v2 (28 Oct, after the first real search): two flags set from physics, never tuned on the events they remove (flag, never delete)
ECL_MTOT, ECL_RFAC = 2.0, 2.0       # eclipse length: total mass 2 Msun (Kepler 3rd law), R1+R2 taken as 2 x the TIC radius; true length known to about 2x
ECL_MAX_FRAC = 0.4                  # an eclipse is never taken as longer than 0.4 of the orbit
STEP_LIFT, STEP_COVER = 0.5, 0.5    # v3 flat-baseline test: a transit is a box, so the flux just before and after must sit at baseline: a side lifted
                                    # or dropped by more than 0.5 of the dip depth, or a side with under half its data, flags the event
REPEAT_N = 3                        # a binary-orbiting planet has P >= about 15 d (binary > 5 d, stability), so at most 2 transits fit in a 27 d sector
TBINS, TLABELS = [0, 11, 12, 14], ["bright<11", "mid11-12", "faint12+"]


class Ephem:
    """Catalogue eclipse ephemeris per star (Villanova: bjd0 in BJD-2400000, period p_bin_d)."""
    def __init__(self, tg, widths=None):
        self.widths = widths or {}
        self.by = {}
        for q in tg.itertuples():
            self.by.setdefault(int(q.tic), []).append((float(q.bjd0) - 57000.0, float(q.p_bin_d), float(q.tic_radius_rsun)))
        # Census Petrova 1.1, FIX 114 (Claude, 14 Dec 2026, Ahmed's hunt-mode yes 9:56 pm): measured secondary phase from the clock column `phs` where finite, else 0.5
        self.phs = {int(q.tic): float(q.phs) for q in tg.itertuples() if hasattr(q, "phs") and pd.notna(q.phs)}

    def dist(self, tic, center):
        """Days from `center` to the nearest catalogue primary eclipse or phase 0.5 (circular secondary); inf if the star has no ephemeris."""
        best = np.inf
        for t0, P, _ in self.by.get(int(tic), []):
            ph = ((center - t0) / P) % 1.0
            s2 = self.phs.get(int(tic), 0.5)
            best = min(best, min(ph, 1 - ph) * P, abs(((ph - s2 + 0.5) % 1.0) - 0.5) * P)
        return best

    def quad(self, tic, center):
        """L9 (Petrova 1.3, 17 Dec 2026): a close pair (P < 7 d) and the dip a quarter orbit from the primary (phase 0.15-0.35 or 0.65-0.85),
        where reflection and ellipsoidal light swell and sink."""
        for t0, P, _ in self.by.get(int(tic), []):
            if P < 7:
                ph = ((center - t0) / P) % 1.0
                if 0.15 <= ph <= 0.35 or 0.65 <= ph <= 0.85:
                    return True
        return False

    def overlap(self, tic, center, dur_h):
        """True if the event (its middle +- half its length) touches an eclipse. The eclipse length is the catalogue's measured width where the star has one
        (v4), else physics: T = P/pi x (R1+R2)/a with a from Kepler's third law. Stars with neither are never flagged by this rule (the 0.35 d rule still
        applies to them)."""
        w = self.widths.get(int(tic))
        for t0, P, R in self.by.get(int(tic), []):
            if w is not None:
                Tp, Ts = w[0] * P, w[1] * P
            elif np.isfinite(R):
                Tp = Ts = min(P / np.pi * ECL_RFAC * R / (215.03 * (ECL_MTOT * (P / 365.25) ** 2) ** (1 / 3)), ECL_MAX_FRAC * P)
            else:
                continue
            ph = ((center - t0) / P) % 1.0
            s2 = self.phs.get(int(tic), 0.5)
            if min(ph, 1 - ph) * P <= Tp / 2 + dur_h / 48 or abs(((ph - s2 + 0.5) % 1.0) - 0.5) * P <= Ts / 2 + dur_h / 48:
                return True
        return False


def qlp_only_tics(manifest=MANIFEST):
    m = pd.read_csv(manifest).drop_duplicates("file")
    a = m.groupby("tic").author.agg(lambda s: set(s))
    return {int(t) for t, s in a.items() if s == {"QLP"}}


def flags_of(e):
    fl = e.get("flags") or ""
    return dict(gap_dump=("gap edge" in fl) or ("momentum dump" in fl), flipmatch="flipped" in fl, burst=(e.get("burst_n") or 0) >= BURST_MIN)


RAMP_D = 0.5                        # v4: an event within 1 day after data resumes (orbit start, gap, sector start) sits in the thermal and scattered light ramp  [Census Petrova 1.1, 14 Dec 2026: 1.0 -> 0.5 d; the 0.5 to 1 d band held real and upside-down at the overall mix (16 vs 10 on seen G2+G3) and hid TIC 172900988 b]
EBS = ROOT / "data" / "xmatch" / "ebs.csv"
GRID_V4 = (3, 4, 5, 6.5, 8, 10, 12, 15)    # box lengths in hours, Stage 2 to v4 (equal to detect_v2.DURS_H)
GRID_V5 = GRID_V4 + (20,)           # v5: long circumbinary transits were never searched; a 2 d window is 2.4 x 20 h (it still absorbs part of such a dip, learnings section 13)


def use_grid(S2, grid):
    """Make the Stage 2 search code score the given box lengths. stage2_search.py is not edited: its module-level name DURS_H is rebound (Prod.events and
    Prod.snr_near_any read it at call time). Dry runs use GRID_V4 to reproduce Stage 2 exactly; the v5 run uses GRID_V5."""
    S2.DURS_H = tuple(d for d in grid if not ("bf4" in V.ON and d < 4))   # study switch bf4: the 3 h box is dropped (plan section 8, C5a)


def eb_widths():
    """{tic: (primary width, secondary width)} in phase units of the Kepler period, from the TESS eclipsing binary catalogue (Prsa et al. 2022; columns
    Wp-pf, Ws-pf) for stars whose TESS period equals the Kepler period within 2%. Empty if the table is not on this machine.
    G3 (Vesper 0.8.1): the G3 stars are not in the Prsa table, so the same rule reads the catalogue they were drawn from: the TESS Ten Thousand Catalog median eclipse durations (hours, columns
    dur_pri_h and dur_sec_h of the G3 chain table) over the period; a missing secondary duration takes the primary one, as above."""
    if DS.NAME == "g3" or DS.NAME.startswith("c_"):          # T205: census sets carry dur_pri_h/dur_sec_h like G3
        tg = pd.read_csv(TARGETS, comment="#").drop_duplicates("tic")
        return {int(r.tic): (r.dur_pri_h / 24 / r.p_bin_d, (r.dur_sec_h if np.isfinite(r.dur_sec_h) and r.dur_sec_h > 0 else r.dur_pri_h) / 24 / r.p_bin_d)
                for r in tg.itertuples() if np.isfinite(r.dur_pri_h) and r.dur_pri_h > 0}
    if not EBS.exists():
        return {}
    tg = pd.read_csv(TARGETS, comment="#").drop_duplicates("tic").set_index("tic")
    eb = pd.read_csv(EBS).drop_duplicates("TIC").set_index("TIC")
    out = {}
    for tic, r in eb.iterrows():
        if tic in tg.index and abs(r.Per / tg.p_bin_d[tic] - 1) < 0.02 and np.isfinite(r["Wp-pf"]) and r["Wp-pf"] > 0:
            out[int(tic)] = (float(r["Wp-pf"]), float(r["Ws-pf"]) if np.isfinite(r["Ws-pf"]) and r["Ws-pf"] > 0 else float(r["Wp-pf"]))
    return out


def window_lift(bt, bf, bd, med, lo, hi, depth_ppm):
    """(mean flux in [lo, hi) minus the median, in units of the dip depth; share of the window that has data). The dip itself is -1 in these units."""
    k = (bt >= lo) & (bt < hi) & np.isfinite(bf)
    return (float((np.mean(bf[k]) - med) / (depth_ppm * 1e-6)) if k.any() and depth_ppm else None), float(k.sum() * bd / (hi - lo))


def step_stats(bt, bf, bd, med, center, dur_h, depth_ppm):
    """Flux just before and after an event, in the same flattened, binned flux the detector scored. Window length = event length, at least 6 h."""
    half, w = dur_h / 48, max(dur_h, 6.0) / 24
    pre = window_lift(bt, bf, bd, med, center - half - w, center - half, depth_ppm)
    post = window_lift(bt, bf, bd, med, center + half, center + half + w, depth_ppm)
    return dict(lift_pre=pre[0], lift_post=post[0], cover_pre=pre[1], cover_post=post[1])


def step_flag(e):
    """True if the event is not a box on a flat baseline (step, ramp, overshoot) or has too little data on a side to tell. False if never measured.
    Study switch c2 (vopts.py): the data-cover rule is dropped and a side with no data is not judged (the gap rule owns gaps)."""
    if "lift_pre" not in e:
        return False
    if "lift2_pre" in e:                                          # switch c1b: the lifts measured on the re-smoothed curve (plus the trend jump across the event) replace the 2 d lifts
        l2 = (e["lift2_pre"], e["lift2_post"])
        if "c2" in V.ON:
            return any(l is not None and abs(l) > STEP_LIFT for l in l2)
        return min(e["cover_pre"], e["cover_post"]) < STEP_COVER or any(l is None or abs(l) > STEP_LIFT for l in l2)
    if "c2" in V.ON:
        return any(l is not None and abs(l) > STEP_LIFT for l in (e["lift_pre"], e["lift_post"]))
    if min(e["cover_pre"], e["cover_post"]) < STEP_COVER:
        return True
    return any(l is None or abs(l) > STEP_LIFT for l in (e["lift_pre"], e["lift_post"]))


# v9 study switches dg, nd, fl (vopts.py; 2 Nov 2026). Physics, not tuned on results: a transit cannot remove more than about 30% of a star's light (the deepest real
# event in the first sealed run is 26.5%); a flare read upside down starts abruptly and recovers slowly (Davenport et al. 2014, arXiv:1411.3723), a box transit has asymmetry near 0.
DEPTH_MAX_PPM = 300_000
FLARE_ASYM = 1.0                                    # starting value for the study (candidates 0.5, 1.0, 1.5 are judged on the development slice only)


def unphysical(e):
    """dg, nd: the depth is over 30% of the flux, or it is not a finite number (the flux baseline reached zero or below: a broken light curve)."""
    d = e.get("depth_ppm")
    if d is None or d != d or not np.isfinite(d) or d > DEPTH_MAX_PPM:
        return True
    r = e.get("rstar")                         # L16 (Petrova 1.3, 17 Dec 2026): deeper than 3x a 2-Jupiter-radius body (0.2 solar radii) on this star
    return bool(r is not None and r == r and r > 0 and abs(d) > 3 * 1e6 * (0.2 / r) ** 2)


def shape_stats(bt, bf, bd, med, center, dur_h, depth_ppm):
    """fl: asymmetry of a dip in the search's own orientation (dip down) = (mean flux of the late third of the box - mean flux of the early third) / depth.
    About 0 for a box; positive for an abrupt start with a slow recovery (a flare read upside down). asym is None when a third holds fewer than 2 binned
    points or the depth is not positive."""
    d = dur_h / 24
    early = (bt >= center - d / 2) & (bt < center - d / 6) & np.isfinite(bf)
    late = (bt > center + d / 6) & (bt <= center + d / 2) & np.isfinite(bf)
    if early.sum() < 2 or late.sum() < 2 or not (depth_ppm and depth_ppm > 0):
        return dict(asym=None)
    return dict(asym=float((np.mean(bf[late]) - np.mean(bf[early])) / (depth_ppm * 1e-6)))


def flare_flag(e):
    a = e.get("asym")
    return a is not None and a == a and a > FLARE_ASYM


def _set(v):
    """A flag that may be missing, None or NaN (offline tables): set only when truly true."""
    return bool(v) and v == v


C1B_MASK, C1B_WIN, C1B_MIN_D = 0.75, 3.0, 0.5       # study switch c1b: mask half-width and window as multiples of the box length; shortest window in days


def resmooth_stats(t, f, center, dur_h, bin_d):
    """Study switch c1b: the step measurements of one event on a curve smoothed WITHOUT the event. t, f = the prepared curve in the search's orientation (dips are down, so the upside-down copy is already
    flipped). The event (centre +- C1B_MASK x box) is left out of a biweight trend of window C1B_WIN x box (at least C1B_MIN_D days); the trend is interpolated across the gap; the curve is binned as the
    search bins it. Returns (step_stats dict measured on that curve with the depth measured there, depth_ppm) or None when too little data is left."""
    from wotan import flatten
    import detect_v2 as D
    half = C1B_MASK * dur_h / 24
    keep = np.abs(t - center) >= half
    if keep.sum() < 100 or (~keep).sum() < 3:
        return None
    w = max(C1B_WIN * dur_h / 24, C1B_MIN_D)
    _, tr = flatten(t[keep], f[keep], method="biweight", window_length=w, return_trend=True)
    ok = np.isfinite(tr)
    if ok.sum() < 100:
        return None
    trend = np.interp(t, t[keep][ok], tr[ok])
    flat = f / trend
    bt, bf = D.bin10(t, flat, bin_d)
    med = np.nanmedian(bf)
    inside = (np.abs(bt - center) <= dur_h / 48) & np.isfinite(bf)
    if inside.sum() < 2:
        return None
    depth = float((med - np.mean(bf[inside])) * 1e6)
    if not depth > 0:
        return None
    st = step_stats(bt, bf, bin_d, med, center, dur_h, depth)
    # the smoothing follows a real level step, so on the flattened curve both sides look flat; the step lives in the TREND: carry the difference of the trend at the two edges of the mask as an extra lift
    # on each side (half the jump, opposite signs, in units of the depth). A smoothing shoulder leaves the trend alone, so it adds nothing.
    t_pre, t_post = np.interp([center - half, center + half], t[keep][ok], tr[ok])
    if st["lift_post"] is not None:
        st["lift_post"] = float(st["lift_post"] + (t_post - t_pre) / (depth * 1e-6))     # pre side is the reference, as one side sits at the baseline in the original rule
    return st, depth


# v7 (FIX-QUEUE 17, 18, 19): the Stage 2 burst flag counts other stars' UPSIDE-DOWN events at the same moment, whatever the kind of the event it judges, so it removes more of the control than of the
# data when the common-mode events are dips (learnings section 16). The common-moment flag below asks every event, real or upside-down, the same question of the same pool.
COMMON_D, COMMON_N = 0.1, BURST_MIN  # days and number of other stars: the Stage 2 burst values, unchanged
PDC_MIN = C8_LENIENT                # v7: a SAP-only dip must still show at this SNR in the PDCSAP flux of the same file (the systematics-corrected version of the same pixels)


def common_moment_n(E):
    """E = DataFrame of the primary events of a run, BOTH kinds (columns sector, camera, center, tic). Returns an int array: for each row, the number of OTHER stars that have an event of EITHER kind
    within COMMON_D days at the same sector and camera. The pool is the same for an event and its upside-down mirror, so the flag treats data and control identically (a same-kind count would not:
    an episode of dips on many stars flags the control's mirrors but not the real dips, and an episode of bumps does the reverse)."""
    out = np.zeros(len(E), int)
    pos = {ix: n for n, ix in enumerate(E.index)}
    for _, g in E.groupby(["sector", "camera"]):
        c, t = g.center.values, g.tic.values
        for ix, ci, ti in zip(g.index, c, t):
            out[pos[ix]] = len(set(t[np.abs(c - ci) < COMMON_D]) - {ti})
    return out


# v8 candidate (switch c6; VESPER-STUDY-PLAN section 7, C6 variant C; FIX-QUEUE 30): a planet's transits are not locked to the binary's clock, a leftover eclipse is.
LOCK_BOX, LOCK_DEPTH = 1.6, 2.0     # the stack-link matching numbers, not tuned


def lock_pair(c1, d1, c2, d2, P):
    """True if two event centres (d) sit a whole number (1 or more) of periods P apart, within the chain's match window 0.5 x the longer box (h) + 0.1 d."""
    r = abs(c1 - c2) / P
    return round(r) >= 1 and abs(r - round(r)) * P <= 0.5 * max(d1, d2) / 24 + 0.1


def orbit_locked(E, periods):
    """E = primary events of a run (columns tic, kind, sector, center, dur_h, depth_ppm, tier); periods = {tic: [binary periods d]}. Returns a bool array: the event is tier 1 and has a tier-1
    partner of the same kind on the same star, in another sector, with box length within LOCK_BOX and depth within LOCK_DEPTH, at a whole number of one of the star's periods."""
    out = np.zeros(len(E), bool); pos = {ix: n for n, ix in enumerate(E.index)}
    T = E[E.tier.isin(["1A", "1L", "1B"])]
    for (tic, _), g in T.groupby(["tic", "kind"]):
        Ps = periods.get(int(tic)) or []
        ix, c, d, s, dp = g.index.values, g.center.values, g.dur_h.values, g.sector.values, g.depth_ppm.values
        for a in range(len(g)):
            for b in range(a + 1, len(g)):
                if s[a] != s[b] and 1 / LOCK_BOX <= d[a] / d[b] <= LOCK_BOX and 1 / LOCK_DEPTH <= dp[a] / dp[b] <= LOCK_DEPTH and any(lock_pair(c[a], d[a], c[b], d[b], P) for P in Ps):
                    out[pos[ix[a]]] = out[pos[ix[b]]] = True
    return out


def tier_of(e):
    """2 = flagged (kept, lower priority); 1A second product agrees at SNR >= 4; 1L agrees at 3 to 4; 1B no second product (cannot be confirmed
    by this check, includes every QLP-only star); 3 = a second product exists and disagrees (SNR < 3), kept and labelled. Stage 2's 'survivors'
    are exactly 1A + 1L + 1B. v7: if the event carries `common` (the common-moment flag) it replaces `burst`; if it carries `pdc_snr` (SAP-only dips) a value under PDC_MIN makes it tier 3."""
    c = e.get("common")
    bad_moment = e["burst"] if c is None or c != c else c
    if e["gap_dump"] or bad_moment or e["flipmatch"] or e["c5"] or e.get("ecl_overlap") or e.get("repeater") or e.get("orbit_lock") or e.get("step") or e.get("ramp") or e.get("dominated") or _set(e.get("too_deep")) or _set(e.get("quad")) or _set(e.get("repeat_p")) or _set(e.get("deep_p")) or _set(e.get("offset_p")) or _set(e.get("flare")) or _set(e.get("p1_veto")):
        return "2"
    p = e.get("pdc_snr")
    if p is not None and p == p and p < PDC_MIN:
        return "3"
    if not (e.get("c8_n") or 0) > 0 or e.get("c8_best") is None:
        return "1B"
    b = e["c8_best"]
    x = e.get("c8_exp")                     # D6-5 (Census Petrova 1.1): a second product that could not have seen the dip (expected SNR < 3) abstains
    if b < C8_LENIENT and x is not None and x == x and x < 3:
        return "1B"
    return "1A" if b >= C8_STRICT else ("1L" if b >= C8_LENIENT else "3")


def enrich_event(e, ephem, qlp_only, n_same=0, extra=True, dominated=False):
    """The fields Stage 3 adds to every event the Stage 2 search writes. Idempotent. `n_same` = events of the same kind in the same product and
    sector; `extra=False` switches the two v2 flags off (used to reproduce Stage 2's published numbers)."""
    d = ephem.dist(e["tic"], e["center"])
    out = flags_of(e)
    out.update(ph_d=(float(d) if np.isfinite(d) else None), c5=bool(d < PH_D), second_product=(e.get("c8_n") or 0) > 0,
               qlp_only_star=int(e["tic"]) in qlp_only, repeat_n=int(n_same),
               ecl_overlap=bool(extra and ephem.overlap(e["tic"], e["center"], e.get("dur_h") or 0)), repeater=bool(extra and n_same >= REPEAT_N), step=bool(extra and step_flag(e)),
               ramp=bool(extra and e.get("ramp_d") is not None and e["ramp_d"] == e["ramp_d"] and e["ramp_d"] < RAMP_D), dominated=bool(extra and dominated))
    if extra and "rp" in V.ON:                    # L17 (Petrova 1.3, Ahmed's yes 17 Dec 2026, 8:35 pm): the dip repeats on the binary's clock
        f, sg = e.get("rep_f"), e.get("rep_s")
        out["repeat_p"] = bool(f is not None and sg is not None and f == f and sg == sg and f >= 0.5 and sg >= 8)
    if extra and "dp" in V.ON:                    # L22 (Petrova 1.6, 20 Dec 2026): the dip sits where the binary's own eclipse falls at the deep-dip period
        f, z = e.get("dp_f"), e.get("dp_z")
        out["deep_p"] = bool(f is not None and z is not None and f == f and z == z and f >= 0.5 and z >= 3)
    if extra and "of" in V.ON:                    # L25 (Petrova 1.7, 20 Dec 2026): the dip sits at the same offset from the star's deep eclipses on other orbits
        f, z = e.get("of_f"), e.get("of_z")
        out["offset_p"] = bool(f is not None and z is not None and f == f and z == z and f >= 0.5 and z >= 3)
    if extra and "qd" in V.ON:
        out["quad"] = ephem.quad(e["tic"], e["center"])
    if extra and "dg" in V.ON:                                    # study switches (vopts.py): the keys exist only when the switch is on, so a default run writes exactly what it always wrote
        out["too_deep"] = unphysical(e)
    if extra and "fl" in V.ON:
        out["flare"] = flare_flag(e)
    out["tier"] = tier_of({**e, **out})
    return out


def enrich_group(g, ephem, qlp_only, extra=True):
    """Enrich every event of one star-sector group JSON (needs the whole group to count repeats). Returns the list of enriched events."""
    from collections import Counter
    n = Counter((e["kind"], e["product"]) for e in g["events"])
    mx = {}
    for e in g["events"]:
        if "nd" in V.ON and unphysical(e):                       # study switch nd: a broken light curve's absurd event cannot make real events look dominated
            continue
        mx[(e["product"], e["kind"])] = max(mx.get((e["product"], e["kind"]), 0.0), e.get("snr") or 0.0)
    # v4 local false alarm calibration: an event is dominated if the strongest event of the OTHER kind (real vs upside-down) in the same light curve is at
    # least as strong. Symmetric, no setting: under noise alone real and upside-down dominate each other equally often.
    return [{**e, **enrich_event(e, ephem, qlp_only, n[(e["kind"], e["product"])], extra,
                                 e.get("snr") is not None and mx.get((e["product"], "flip" if e["kind"] == "real" else "real"), 0.0) >= e["snr"])} for e in g["events"]]


def sha(path):
    return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()


def settings_hash(s):
    return hashlib.sha256(json.dumps(s, sort_keys=True, default=str).encode()).hexdigest()


def class_sizes():
    """Star-sectors per brightness class of the whole campaign, derived from the data (Stage 2's report hard-coded 801, 1067 and 3196)."""
    best = pd.read_csv(BEST, usecols=["tic", "sector"]).drop_duplicates()
    tg = pd.read_csv(TARGETS, comment="#").drop_duplicates("tic").set_index("tic")
    tb = pd.cut(best.tic.map(tg.tmag), TBINS, right=False, labels=TLABELS)
    return {k: int(v) for k, v in tb.value_counts().items()}, len(best), int(tb.isna().sum())


def c5_timeline_cover(tg=None):
    """Share of each star's orbit inside the C5 windows (0.35 d either side of the primary and of phase 0.5): min(1, 4 x 0.35 / P)."""
    tg = pd.read_csv(TARGETS, comment="#") if tg is None else tg
    return (4 * PH_D / tg.p_bin_d).clip(upper=1).groupby(tg.tic).max()
