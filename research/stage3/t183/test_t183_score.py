"""T183a: the 11 negative fixtures of AMENDMENT 1 (Donnie pass 5) plus the gate-1 33-per-lane case.
Each fixture has a correct twin that must pass, so a scorer that always says 'fail' is caught too.
Run: python test_t183_score.py            -> all fixtures
     python test_t183_score.py --mutants  -> each named mutation must turn at least one fixture red
"""
import sys, copy, importlib
sys.path.insert(0, __import__("pathlib").Path(__file__).parent.as_posix())
import t183_score as S

P = 9.0; T0 = 3000.0; TS = T0 + 0.68 * P          # secondary at phase 0.68 (eccentric)
PRED = dict(P=P, t_pri=T0, t_sec=TS, w14_h=6.0)    # tolerance min(1.5, 0.5) = 0.5 h
N = 120                                            # held-out cycle number


def meas(dp=0.0, ds=0.0, swap=False, sig=0.1, drop_sec=False, pri_t=None):
    tp = T0 + N * P + dp if pri_t is None else pri_t
    ts = TS + N * P + ds
    out = [dict(label="secondary" if swap else "primary", t=tp, sigma_h=sig)]
    if not drop_sec:
        out.append(dict(label="primary" if swap else "secondary", t=ts, sigma_h=sig))
    return out


def F01_clean():          return S.timing_trial(PRED, meas())[0] == "pass"
def F02_alias():          # measured primary half a period off: the 0.5x alias
    good = S.timing_trial(PRED, meas(dp=0.2 / 24))[0] == "pass"
    r = S.timing_trial(PRED, meas(pri_t=T0 + (N + 0.5) * P))
    return good and r == ("fail", "alias 0.5x")
def F03_label_swap():     r = S.timing_trial(PRED, meas(swap=True)); return r == ("fail", "label swap")
def F04_drift():          return (S.timing_trial(PRED, meas(dp=0.4 / 24, ds=0.4 / 24))[0] == "pass"
                                  and S.timing_trial(PRED, meas(dp=0.2, ds=0.2))[0] == "fail")   # 0.2 d drift
def F05_gap():            # secondary falls in a data gap: unassessable, counts as failure
    r = S.timing_trial(PRED, meas(drop_sec=True))
    trials = [("tess", "pass")] * 14 + [("tess", "unassessable")] + [("gaia", "pass")] * 12 + [("gaia", "unassessable")] * 3
    ok_trials = [("tess", "pass")] * 15 + [("gaia", "pass")] * 12 + [("gaia", "fail")] * 3
    short = [("tess", "pass")] * 20 + [("gaia", "pass")] * 10      # 5 extra tess trials must not fill gaia's gap
    return (r[0] == "fail" and S.gate2(trials) == ("fail", 26, 30) and S.gate2(ok_trials) == ("pass", 27, 30)
            and S.gate2(short) == ("NOT CLEAR", 25, 25))
def F06_bad_brightness():
    return (S.screen(dict(tmag=10.5, pbin=12.0, detached=True))[0] == "pass"
            and S.screen(dict(tmag=float("nan"), pbin=12.0, detached=True))[0] == "quarantine"
            and S.screen(dict(tmag=10.5, pbin=float("nan"), detached=True))[0] == "quarantine"
            and S.screen(dict(tmag=0.0, pbin=12.0, detached=True))[0] == "quarantine"
            and S.screen(dict(tmag=10.5, pbin=0.0, detached=True))[0] == "quarantine"
            and S.screen(dict(tmag=-9.0, pbin=12.0, detached=True))[0] == "quarantine"
            and S.screen(dict(tmag=12.0, pbin=12.0, detached=True))[0] == "fail"
            and S.screen(dict(tmag=None, pbin=12.0, detached=True))[0] == "provisional")
def F07_high_pm():        # Barnard-like 10 arcsec/yr over 10 years: catalogue position is 100 arcsec off
    base = dict(ra=150.0, dec=20.0, pmra=10000.0, pmdec=0.0, years=10.0)
    moved = S.propagate(150.0, 20.0, 10000.0, 0.0, 10.0)
    ok = S.identity_ok({**base, "obs_pos": moved})[0]
    wrong = S.identity_ok({**base, "obs_pos": (150.0, 20.0)})[0]
    nopm = S.identity_ok(dict(ra=150.0, dec=20.0, obs_pos=(150.0, 20.0), pmra=None, pmdec=None, years=10.0))[0]
    return ok and not wrong and not nopm
def F08_repeated_aliases():   # one system listed 3 times (TIC, Gaia, near-duplicate row) + a 2 arcsec stranger
    sy = [dict(id="a", tic=1, gaia="9", ra=10.0, dec=10.0), dict(id="b", tic=1, gaia="", ra=10.0, dec=10.0),
          dict(id="c", tic=2, gaia="9", ra=10.0, dec=10.0), dict(id="d", tic=3, gaia="7", ra=10.0, dec=10.0 + 2 / 3600),
          dict(id="e", tic=4, gaia="8", ra=11.0, dec=10.0)]
    kept, quar, coll = S.dedupe(sy)
    return kept == ["e"] and quar == ["a", "d"] and coll == {"b": "a", "c": "a"}
def F09_missing_product():
    good = dict(sector=70, product="SPOC", version_ok=True, identity_ok=True, ooe_days=20.0, min_cad_8h=24, target_frac=0.91, neighbour_ppm=400.0)
    miss = {**good, "product": None}
    return S.sector_usable(good)[0] and not S.sector_usable(miss)[0] and S.exposure_days([miss]) == 0.0
def F10_two_products():
    a = dict(sector=70, product="SPOC", version_ok=True, identity_ok=True, ooe_days=20.0, min_cad_8h=24, target_frac=0.91, neighbour_ppm=400.0)
    b = {**a, "product": "TESS-SPOC", "ooe_days": 18.0}
    c = {**a, "sector": 71}
    return S.exposure_days([a, b]) == 20.0 and S.exposure_days([a, b, c]) == 40.0
def F11_alarms_one_star():   # 40 alarms on one star of 20 vs the same 40 spread out
    one = {f"s{i}": ((40, 0) if i == 0 else (0, 0)) for i in range(20)}
    spread = {f"s{i}": (2, 0) for i in range(20)}
    return S.gate4(spread, 6, 3, 20)[0] == "pass" and S.gate4(one, 6, 3, 20)[0] == "fail"
def G1_33_per_lane():        # RULES note: 30/30 per lane projects 55.04 (not justified); 33 per lane passes
    l30 = {k: dict(passed=30, attempts=30, queued=30, cap=30, budget=30) for k in ("tess", "gaia")}
    l33 = {k: dict(passed=30, attempts=30, queued=33, cap=33, budget=33) for k in ("tess", "gaia")}
    return S.gate1(l30) == ("60/week not established", 55.04) and S.gate1(l33)[0] == "scale trial justified"
def B_boundaries():   # Donnie pass 7 section 1 boundaries
    sc = lambda t, p: S.screen(dict(tmag=t, pbin=p, detached=True))[0]
    sec = dict(sector=1, product="SPOC", version_ok=True, identity_ok=True, ooe_days=12.0, min_cad_8h=6, target_frac=0.8, neighbour_ppm=999.0)
    u = lambda **k: S.sector_usable({**sec, **k})[0]
    pr = dict(P=10.0, t_pri=2000.0, t_sec=2006.8, w14_h=2.0)
    tt = lambda dsec, sig_s=600: S.timing_trial(pr, [dict(label="primary", t=2000.0 + 50 * 10 + dsec / 86400, sigma_h=sig_s / 3600),
                                                    dict(label="secondary", t=2006.8 + 50 * 10, sigma_h=sig_s / 3600)])[0]
    pr1 = {**pr, "w14_h": 1.0}
    t1 = lambda dsec: S.timing_trial(pr1, [dict(label="primary", t=2500.0 + dsec / 86400, sigma_h=0.1),
                                          dict(label="secondary", t=2506.8, sigma_h=0.1)])[0]
    return (sc(11.999, 7.001) == "pass" and sc(12.0, 7.001) == "fail" and sc(11.999, 7.0) == "fail"
            and u() and not u(ooe_days=11.999) and not u(min_cad_8h=5) and not u(target_frac=0.7999) and not u(neighbour_ppm=1000.0)
            and tt(1799) == "pass" and tt(1800) == "pass" and tt(1801) == "fail"
            and tt(0, 900) == "pass" and tt(0, 901) == "fail" and t1(900) == "pass" and t1(901) == "fail"
            and S.gate3(14.999, 10.0)[0] == "fail" and S.gate3(15.0, 10.0)[0] == "pass" and S.gate3(15.0, 0)[0] == "NOT CLEAR")
def G_oracle():       # Donnie pass 7: 33 x (0.917276 + 0.863596) = 58.77
    lanes = dict(tess=dict(passed=30, attempts=30, queued=33, cap=33, budget=33), gaia=dict(passed=29, attempts=30, queued=33, cap=33, budget=33))
    return (abs(S.wilson_lower(30, 30) - 0.917276) < 1e-6 and abs(S.wilson_lower(29, 30) - 0.863596) < 1e-6
            and S.gate1(lanes) == ("60/week not established", 58.77))
def F02b_extra_eclipse():
    return S.timing_trial(PRED, meas() + [dict(label="extra", t=T0 + N * P + 4.5, sigma_h=0.1)]) == ("fail", "extra eclipse not in the hypothesis")
def V_verdict():
    return (S.verdict(["scale trial justified", "pass", "pass", "pass"]).startswith("PASS")
            and S.verdict(["60/week not established", "pass", "pass", "pass"]) == "FAIL"
            and S.verdict(["scale trial justified", "NOT CLEAR", "pass", "pass"]) == "NOT CLEAR")

FIXTURES = [F01_clean, F02_alias, F03_label_swap, F04_drift, F05_gap, F06_bad_brightness, F07_high_pm,
            F08_repeated_aliases, F09_missing_product, F10_two_products, F11_alarms_one_star, G1_33_per_lane, V_verdict,
            B_boundaries, G_oracle, F02b_extra_eclipse]

MUTANTS = {   # (old, new) text replacements in t183_score.py, each a plausible wrong scorer
    "no alias check": ("for f in (0.5, 2.0):", "for f in ():"),
    "no label-swap check": ("return \"fail\", \"label swap\"", "pass"),
    "tolerance in days": ("min(pred[\"w14_h\"] / 4.0, TIMING_HMAX)", "min(pred[\"w14_h\"] / 4.0, TIMING_HMAX) * 24"),
    "missing secondary allowed": ("if not got[\"primary\"] or not got[\"secondary\"]:", "if not got[\"primary\"]:"),
    "NaN brightness passes": ("v == v and", "True and"),
    "no proper motion": ("p = propagate(ra, dec, pmra, pmdec, years)", "p = (ra, dec)"),
    "missing PM passes": ("return False, \"missing proper motion or epoch\"", "pmra, pmdec, years = 0.0, 0.0, 0.0"),
    "near stranger merged": ("quar.update({sid, k})", "pass"),
    "dec window too narrow": ("reach = POS_TOL_ARCSEC / 3600 + 1e-9", "reach = 1 / 3600"),
    "missing product passes": ("if any(sec.get(k) is None for k in need):", "if False:"),
    "products double counted": ("best[k] = max(best.get(k, 0.0), s[\"ooe_days\"])", "best[(k, s['product'])] = s['ooe_days']"),
    "dips not stars": ("mean + Z95 * sd", "mean"),
    "unassessable not a failure": ("passed = sum(o == \"pass\" for", "passed = sum(o != \"fail\" for"),
    "two-sided Wilson": ("Z95 = 1.644853626951", "Z95 = 1.96"),
    "z rounded": ("Z95 = 1.644853626951", "Z95 = 1.65"),
    "sentinel zero passes": ("(t == 0 or not", "(not"),
    "no target fraction": ("if sec[\"target_frac\"] < MIN_TARGET_FRAC:", "if False:"),
    "neighbour strict": ("if sec[\"neighbour_ppm\"] >= MAX_NEIGHBOUR_PPM:", "if sec[\"neighbour_ppm\"] > MAX_NEIGHBOUR_PPM:"),
    "extra eclipse ignored": ("return \"fail\", \"extra eclipse not in the hypothesis\"", "continue"),
    "sigma not halved": ("m[\"sigma_h\"] > tol_h / 2", "m[\"sigma_h\"] > tol_h"),
    "residual strict": ("if res_h > tol_h:", "if res_h >= tol_h:"),
    "faint edge inclusive": ("if t is not None and t >= TMAG_MAX:", "if t is not None and t > TMAG_MAX:"),
    "fill across lanes": ("first[lane].append(out)", "first.setdefault('_all', []).append(out)"),
}


def run(mod):
    global S
    S = mod
    bad = []
    for f in FIXTURES:
        try:
            ok = f()
        except Exception as e:      # a crash is a red fixture
            ok = False
        if not ok:
            bad.append(f.__name__)
    return bad


if __name__ == "__main__":
    import t183_score as base
    red = run(base)
    print("fixtures:", len(FIXTURES), "red:", red or "none")
    if "--mutants" in sys.argv:
        src = open(base.__file__, encoding="utf-8").read()
        import types
        survived = []
        for name, (old, new) in MUTANTS.items():
            assert old in src, f"mutant text not found: {name}"
            m = types.ModuleType("mut"); m.__file__ = base.__file__
            exec(compile(src.replace(old, new, 1), "mut", "exec"), m.__dict__)
            r = run(m)
            print(f"mutant {name!r}: red {r or 'NONE (survived)'}")
            if not r:
                survived.append(name)
        print("mutants:", len(MUTANTS), "survived:", survived or "none")
        sys.exit(1 if (red or survived) else 0)
    sys.exit(1 if red else 0)
