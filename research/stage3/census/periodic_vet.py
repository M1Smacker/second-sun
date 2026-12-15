"""Census lead vet 1 (Claude, 14 Dec 2026, 9:48 pm; after batch 1, applies the same to every batch, search and lock unchanged): strict-period test.
A circumbinary planet's dips drift by hours from crossing to crossing; an eclipse (the target's own, on a wrong catalogue period, or a second pair blended in)
repeats on a strict period. For each star with a real tier-1 event: take all its real events (tier 1 and 2, SNR >= 7) and find the period in 0.5 to 40 d that puts
the most events within +-1 h of one linear ephemeris. A tier-1 event on an ephemeris holding at least 3 events in at least 2 sectors (or 4 events in one) is
labelled 'periodic: eclipse-like' (not a planet); otherwise 'not periodic: keep for pictures'. Usage (cwd = census_runner/pinned, SS_SET=c_census<k>, VESPER_OPTS=c6,p1): periodic_vet.py <k> [real|flip].
9:50 pm fix (first version could not fail: at 0.5 d periods a +-1 h window matches by chance): periods 2 to 40 d only, and an event counts on the ephemeris only if
its depth is within a factor 1.5 of the tier-1 event's depth (eclipses repeat at one depth). Null control: the same test on the upside-down arm must mostly say 'not periodic'."""
import os, sys, glob; sys.path.insert(0, os.getcwd())
import numpy as np, pandas as pd
import dataset as DS, stage3_report as R
k = int(sys.argv[1]); kind = sys.argv[2] if len(sys.argv) > 2 else "real"
run = sorted(glob.glob(str(DS.RUNS / f"{DS.NAME}_pinned_*")))[-1]; ev, meta = R.load(run + "/groups"); E = ev[ev.primary]
L = E[(E.kind == kind) & E.tier.isin(["1A", "1L", "1B", "2"]) & (E.snr >= 7)]
sys.path[:0] = [r"D:\second-sun\research\stage3\t201", r"D:\second-sun\research\stage3\t197", r"D:\second-sun\research\stage3\clocks", r"D:\second-sun\research\stage3\census"]
import pathlib, seed2 as S, periodcheck as PC
import os; RH = os.environ.get("REHUNT") == "1"   # re-hunt of seen G2+G3 (15 Dec): clocks, light and output under data/rehunt
VB = os.environ.get("VETBASE")   # 15 Dec: Re-search 2 / G1 layout (VETBASE=D:/second-sun/data/rs2 or g1run: clocks_s<k>.csv, s<k>/lc, output there)
_c = pd.read_csv(f"{VB}/clocks_s{k}.csv" if VB else rf"D:\second-sun\data\rehunt\clocks_r{k}.csv" if RH else rf"D:\second-sun\data\census\clocks_b{k}.csv").set_index("tic")
cat = _c["cat_P"] if "cat_P" in _c else _c["P"]
TOL = 1 / 24; out = []
# 9:52 pm, version 3 (version 2 could still fit any 3 dips with some period out of 300,000): only 6 candidate periods per star, all measured
# BEFORE looking at the events: the light's own box-search period (periodcheck.measure, no catalogue hint) and the catalogue period, each x 0.5, 1, 2.
for tic, g in L.groupby("tic"):
    t1 = g[g.tier != "2"]
    if t1.empty:
        continue
    tt, ff = S.train((pathlib.Path(f"{VB}/s{k}/lc") if VB else pathlib.Path(rf"D:\second-sun\data\rehunt\r{k}\lc") if RH else pathlib.Path(r"D:\second-sun\data\census\lc")) / str(int(tic)), heldout=-1)
    m = PC.measure(tt, ff); cands = [x * q for x in ([m["P"]] if m["ok"] else []) + [float(cat[tic])] for q in (0.5, 1, 2) if x * q >= 1.0]
    for r in t1.itertuples():
        gg = g[(g.depth_ppm > r.depth_ppm / 1.5) & (g.depth_ppm < r.depth_ppm * 1.5)]; t = gg.center.values; sec = gg.sector.values
        best = (0, np.nan, 0)
        for c in cands:
            d = (t - r.center) / c; on = np.abs(d - np.round(d)) * c < TOL; n = int(on.sum())
            if n > best[0]:
                best = (n, c, int(len(set(sec[on]))))
        n, p, ns = best
        lab = "periodic: eclipse-like" if n >= 3 and ns >= 2 else "not periodic: keep for pictures"
        out.append(dict(tic=tic, sector=r.sector, center=round(r.center, 3), snr=round(r.snr, 1), depth_ppm=int(r.depth_ppm), tier=r.tier, n_on=n, P_on=round(p, 4), n_sectors=ns,
                        P_light=round(m.get("P", np.nan), 4), P_cat=round(float(cat[tic]), 4), label=lab))
o = pd.DataFrame(out); o.to_csv(f"{VB}/periodic_vet_s" + f"{k}_{kind}_PRIVATE.csv" if VB else rf"D:\second-sun\data\{'rehunt' if RH else 'census'}\periodic_vet_{'r' if RH else 'b'}{k}_{kind}_PRIVATE.csv", index=False)
print(o.groupby("label").size().to_dict()); print(o.to_string(index=False))
