"""FIX 124 study, alarm side (Claude, 14 Dec 2026): tier-1 real and upside-down counts on the stored Petrova 1.0 dev runs of the SEEN stars
when the common-moment window COMMON_D is widened (0.1 frozen; 0.25, 0.5). Counts as r1_reference_counts.counts (tier 1, PDCSAP half, SNR bars), recovered light.
Run per set: SS_SET=g2|g3 VESPER_OPTS=c6,p1, cwd pipeline. Frozen files are imported, never edited; COMMON_D is set in memory only."""
import os, sys; sys.path.insert(0, os.getcwd())
import stage3_core as C, stage3_report as R
T1 = ["1A", "1L", "1B"]
run = {"g2": "r1dev_g2_seen_bcd29c7aabb0", "g3": "r1dev_g3_seen_bcd29c7aabb0"}[C.DS.NAME]
for d in (0.1, 0.25, 0.5, 1.0):
    C.COMMON_D = d
    ev, meta = R.load(str(C.DS.RUNS / run / "groups"))
    E = ev[ev.primary].copy(); E = E[E.recovered.fillna(False).astype(bool)]
    t1 = E[E.tier.isin(T1)]; r, f = R.pdc_half(t1[t1.kind == "real"]), R.pdc_half(t1[t1.kind == "flip"])
    print(f"{C.DS.NAME} COMMON_D {d}: tier-1 real {len(r)} flip {len(f)}; SNR>=8 real {int((r.snr>=8).sum())} flip {int((f.snr>=8).sum())}; common flagged primaries {int(E.common.sum())}", flush=True)
