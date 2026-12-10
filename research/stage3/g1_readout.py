"""G1 readout under G1-AMENDMENT-2026-12-10.md: counts first (no S1 verdict: no G1 reference exists), S2, period split, all-light tier-1,
then the PRIVATE lead list (real-arm tier-1, primary product, SNR >= 7, recovered OR kept light) into data/g1_leads/ (never in git).
Uses r1_readout's own loading so the counts match its totals. Run from pipeline/ with SS_SET=g1 SS_RUN=r1_g1_unseen_bcd29c7aabb0 VESPER_OPTS=c6,p1."""
import os, re, sys, pathlib
import numpy as np, pandas as pd
import r1_readout as RO
C, R, B = RO.C, RO.R, RO.B
KNOWN = {299096355: "Kepler-16", 158316612: "Kepler-38", 170348142: "PH1", 164457525: "Kepler-453", 170344769: "Kepler-1647", 122446960: "Kepler-1660"}
run = os.environ["SS_RUN"]; folder = C.DS.RUNS / run
ev, meta = R.load(str(folder / "groups"))
E = ev[ev.primary].copy(); E["rec"] = E.recovered.fillna(False).astype(bool)
ok = meta[(meta.status == "ok") & (meta["product"] == meta["best"])].drop_duplicates(["tic", "sector"])
rec_ss = ok[ok["p1"].apply(lambda d: bool(isinstance(d, dict) and d.get("recovered")))]
T1 = RO.T1; out = []
P = lambda s="": (out.append(s), print(s, flush=True))
P(f"G1 READOUT (G1-AMENDMENT-2026-12-10: lead hunt, no statistical verdict), run {run}, options {sorted(C.V.ON)}. Counts only.")
P(f"   star-sectors searched (best product ok): {len(ok)}, with recovered light: {len(rec_ss)}; stars: {ok.tic.nunique()}")
P(f"   primary events: real {(E.kind=='real').sum()}, upside-down {(E.kind=='flip').sum()}")
for lab, sub in (("recovered light", E[E.rec]), ("light both masks keep", E[~E.rec]), ("all light", E)):
    t = sub[sub.tier.isin(T1)]
    P(f"   tier-1 in {lab}: " + ", ".join(f"SNR>={b}: real {int(((t.kind=='real')&(t.snr>=b)).sum())} / upside-down {int(((t.kind=='flip')&(t.snr>=b)).sum())}" for b in RO.BARS))
P("   by tier, all light (real / upside-down): " + ", ".join(f"{tr}: {int(((E.kind=='real')&(E.tier==tr)).sum())}/{int(((E.kind=='flip')&(E.tier==tr)).sum())}" for tr in sorted(E.tier.dropna().unique())))
P("SPLIT BY BINARY PERIOD (tier-1, all light, SNR >= 7; real / upside-down)")
t = E[E.tier.isin(T1) & (E.snr >= 7)]
for lo, hi in RO.BINS:
    m = (t.p1_P >= lo) & (t.p1_P < hi)
    P(f"   {('%g-%g' % (lo, hi)) if hi < 1e8 else 'over %g' % lo:>9} d: real {int((m&(t.kind=='real')).sum()):4d}, upside-down {int((m&(t.kind=='flip')).sum()):4d}")
P(f"   no binary period on the event: real {int((t.p1_P.isna()&(t.kind=='real')).sum())}, upside-down {int((t.p1_P.isna()&(t.kind=='flip')).sum())}")
rec = E[E.rec]; k = int(((rec.kind == "flip") & rec.tier.isin(T1) & (rec.snr >= 7)).sum()); n = len(rec_ss)
fl = rec[(rec.kind == "flip") & rec.tier.isin(T1) & (rec.snr >= 7)]
clo, chi = RO.star_cluster_ci(fl.groupby("tic").size().to_dict(), rec_ss.groupby("tic").size().to_dict())
P(f"S2 false alarms (recovered light): upside-down tier-1 {k} in {n} star-sectors = {1000*k/max(n,1):.2f} per 1,000 (star-level 95% interval {clo:.2f} to {chi:.2f})")
L = E[(E.kind == "real") & E.tier.isin(T1) & (E.snr >= 7)].copy()
L["known_host"] = L.tic.map(KNOWN).fillna("")
L["light"] = np.where(L.rec, "recovered", "both-mask kept")
fmax = E[(E.kind == "flip") & E.tier.isin(T1)].snr.max()
P(f"LEADS: {len(L)} real tier-1 events (SNR >= 7) on {L.tic.nunique()} stars; {int((L.known_host!='').sum())} on known circumbinary hosts; {int((L.snr > fmax).sum()) if np.isfinite(fmax) else len(L)} above the best upside-down tier-1 SNR ({fmax:.1f}). Details private in data/g1_leads/.")
txt = "\n".join(out); assert not re.search(r"\b\d{8,9}\b", txt), "a long number in the readout"
pathlib.Path(C.ROOT / "research" / "stage3" / "G1-RESULT-2026-12-10.txt").write_text(txt + "\n", encoding="utf-8")
keep = [c for c in ("tic","sector","center","dur_h","depth","snr","tier","product","light","known_host","p1_P","flags") if c in L.columns]
L.sort_values("snr", ascending=False)[keep].to_csv(C.ROOT / "data" / "g1_leads" / "g1_petrova_leads_PRIVATE.csv", index=False)
