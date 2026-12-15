"""Preregistered excess test (RS2 prereg 9fb2a766 item 4, G1 prereg a7a33fe9 item 5): real tier-1 vs upside-down tier-1
per SNR bar 7/8/10/12, Poisson P(X >= real | mean = upside-down). Tiers depend on the set's own targets (SS_SET), so:
  count mode (cwd pinned_p11, SS_SET=<set>): excess_test.py count  -> one COUNTS line for that set
  sum mode: excess_test.py sum <file of COUNTS lines>. Counts only. Claude, 15 Dec 2026."""
import os, sys, glob
if sys.argv[1] == "count":
    sys.path.insert(0, os.getcwd()); import dataset as DS, stage3_report as R
    run = sorted(glob.glob(str(DS.RUNS / f"{DS.NAME}_pinned_*")))[-1]; ev, _ = R.load(run + "/groups")
    E = ev[ev.primary & ev.tier.isin(["1A", "1L", "1B"])]
    out = [int(((E.kind == k) & (E.snr >= b)).sum()) for b in (7, 8, 10, 12) for k in ("real", "flip")]
    out += [E[E.kind == "real"].tic.nunique(), E[E.kind == "flip"].tic.nunique()]
    print("COUNTS", DS.NAME, *out)
else:
    from scipy.stats import poisson
    L = [l.split() for l in open(sys.argv[2]) if l.startswith("COUNTS")]; S = [sum(int(l[i]) for l in L) for i in range(2, 12)]
    print("sets", len(L))
    for j, b in enumerate((7, 8, 10, 12)):
        r, f = S[2 * j], S[2 * j + 1]; print(f"SNR >= {b:>2}: real {r:>3} | upside-down {f:>3} | P(X>={r} | mean {f}) = {poisson.sf(r - 1, max(f, 0.5)):.4f}")
    print(f"stars with a tier-1 event (summed over sets): real {S[8]} | upside-down {S[9]}")
