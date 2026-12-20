"""Census clocks for one batch (lock: CENSUS-LOCK-2026-12-14.md): seed near the catalogue period (t201/seed2), then builder v1c with the catalogue
secondary phase and width where known; local clocks use the all-years period; a refused clock falls back to the seed ephemeris. Usage: clocks.py <batch>. Claude, 14 Dec 2026."""
import sys, pathlib, os
import numpy as np, pandas as pd
ROOT = pathlib.Path(r"D:\second-sun"); sys.path[:0] = [str(ROOT / "research/stage3/t201"), str(ROOT / "research/stage3/clocks"), str(pathlib.Path(__file__).parent)]
os.environ["CLOCK_REFUSE_QLP119"] = "1"
import seed2 as S, clockbuild1c as C, batch as B
k = int(sys.argv[1]); rows = []
for r in B.stars(k).itertuples():
    tic = int(r.tic); d = pathlib.Path(os.environ.get("CENSUS_LC", str(ROOT / "data/census/lc"))) / str(tic)   # 20 Dec 2026: CENSUS_LC
    try:
        t, f = S.train(d, heldout=-1)
    except Exception as e:
        rows.append(dict(tic=tic, status="NOLIGHT", reason=repr(e)[:120])); print(tic, "NOLIGHT", flush=True); continue
    t_raw, f_raw = np.array(t, float), np.array(f, float)       # FIX 131b: untouched copy for the fallback clock
    sig = float(r.p_err_d) if np.isfinite(r.p_err_d) else 0.0
    Pb, T0, dur = S.seed(t, f, float(r.p_bin_d), sig)
    phs = float(r.phase_sec) if np.isfinite(r.phase_sec) else np.nan
    ws = float(r.w_sec_d) if np.isfinite(r.w_sec_d) else np.nan
    b = C.build(t, f, dict(P=Pb, T0=T0, wp=dur, phs=phs, ws=ws))
    if b["status"] == "OK":
        use = dict(b); use["P"] = b.get("P_global", b["P"]) if np.isfinite(b.get("P_global", np.nan) or np.nan) else b["P"]
        if "eP_global" in b and np.isfinite(b["eP_global"] or np.nan): use["eP"] = b["eP_global"]
    else:
        use = dict(P=Pb, T0=T0, eT0=np.nan, eP=np.nan, wp=dur, ws=ws, phs=phs)
        import fallback_clock as FB                 # FIX 131b (15 Dec 2026): seed misses the light's eclipses -> light-measured P, T0 and secondary phase
        fb = FB.build(t_raw, f_raw, Pb, T0)
        if fb:
            use = dict(P=fb["P"], T0=fb["T0"], eT0=np.nan, eP=np.nan, wp=max(fb["w"], dur), ws=np.nan, phs=fb["phs"])
            b = dict(b); b["reason"] = (b.get("reason", "") + f" | FIX131b light clock (seed fold {fb['seed_fold']:.0f} ppm, light {fb['light_fold']:.0f} ppm)").strip(" |")
    rows.append(dict(tic=tic, status=b["status"], reason=b.get("reason", ""), P=use["P"], T0=use["T0"], eT0=use["eT0"], eP=use["eP"], wp=use["wp"],
                     ws=use["ws"], phs=use["phs"], tmag=float(r.tic_tmag), rad=float(r.tic_rad) if np.isfinite(r.tic_rad) else np.nan, cat_P=float(r.p_bin_d)))
    print(tic, b["status"], round(use["P"], 6), "cat", round(float(r.p_bin_d), 6), round(use["wp"] * 24, 2), "h", flush=True)
pd.DataFrame(rows).to_csv(ROOT / f"data/census/clocks_b{k}.csv", index=False)
