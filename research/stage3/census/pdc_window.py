"""FIX 130 test (Claude, 15 Dec 2026): the v7 PDC check takes the best PDCSAP SNR within +-(dur/2 + 0.1 d) of a SAP-only dip, so a different feature
up to ~5 h away can 'confirm' it. Recompute it within +-1 h on seen G2+G3 tier-1 SAP-product events; count real and upside-down that drop under PDC_MIN.
Run from pipeline/ with SS_SET=g2|g3."""
import os, sys, glob, pathlib; sys.path.insert(0, os.getcwd())
import numpy as np, pandas as pd
import stage3 as S3, stage3_core as C, stage3_report as R, stage2_search as S2, sap_twin as T
sys.path.insert(0, r"D:\second-sun\research\stage3\census"); import straylight_ramp as SR
S3._init_pdc()
S = C.DS.NAME; runn = {"g2": "r1dev_g2_seen_bcd29c7aabb0", "g3": "r1dev_g3_seen_bcd29c7aabb0"}[S]
r1 = pd.read_csv(r"D:\second-sun\targets\r1_targets.csv", comment="#"); seen = set(r1[(r1["list"] == S) & (r1.design_seen == 1)].tic)
ev, _ = R.load(str(C.DS.RUNS / runn / "groups"))
E = ev[ev.primary & (ev.snr >= 7) & ev.tic.isin(seen) & ev.tier.isin(["1A", "1L", "1B"]) & ev["product"].astype(str).str.endswith("SAP")]
cache = {}; out = []
for r in E.itertuples():
    f = SR.file_for(C.DS.DATA, int(r.tic), int(r.sector), r.product)
    key = (f, r.kind)
    if key not in cache:
        try:
            d, _ = S2.prepare(f + T.SUFFIX_PDC); cache[key] = S2.Prod(d["t"], d["f"], 1 if r.kind == "real" else -1) if d is not None else None
        except Exception:
            cache[key] = None
    P = cache[key]
    if P is None: out.append(np.nan); continue
    cc, snr, _ = P.scores(r.dur_h); sel = (np.abs(cc - r.center) < 1 / 24) & np.isfinite(snr)
    out.append(float(np.max(snr[sel])) if sel.any() else np.nan)
E = E.assign(pdc1=out)
drop = E[E.pdc1.notna() & (E.pdc1 < C.PDC_MIN)]
print(S, "tier-1 SAP-product events", len(E), "(real", int((E.kind == "real").sum()), "upside-down", int((E.kind == "flip").sum()), ") | would drop to tier 3 with +-1 h: real", int((drop.kind == "real").sum()), "upside-down", int((drop.kind == "flip").sum()), "| not measurable", int(E.pdc1.isna().sum()))
