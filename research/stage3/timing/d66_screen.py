"""D6-6 cheapest screen (Claude, 14 Dec 2026): eclipse-timing sensitivity to a circumbinary planet from the clock builder's OWN fits (no new light).
Per-eclipse timing scatter sigma ~ eT0 x sqrt(n_timed) (eT0 already scaled by sqrt(chi2r) in the builder; approximation, exact for T0 at the epoch centroid).
5-sigma sinusoid amplitude floor A5 = 5 sigma sqrt(2 / N) (Donnie pass 6 section 5). Dynamical timing scale A = 0.30 (m_p / M_tot) P_bin^2 / P_out with P_out = 7 P_bin, M_tot = 2 M_sun
(Borkovits 2016 order of magnitude, C = 0.30 illustrative). Mass floor m5 = A5 / A(1 M_J). Light-travel time ignored (under 0.3 s per M_J)."""
import pathlib
import numpy as np, pandas as pd
ROOT = pathlib.Path(r"D:\second-sun")
c = pd.read_csv(ROOT / "data/clocks/clocks_all_v1b.csv"); c = c[(c.status == "OK") & (c.n_timed >= 10)].copy()
c["sigma_s"] = c.eT0 * np.sqrt(c.n_timed) * 86400
c["A5_s"] = 5 * c.sigma_s * np.sqrt(2 / c.n_timed)
MJ = 9.546e-4 / 2.0
c["A1MJ_s"] = 0.30 * MJ * c.P ** 2 / (7 * c.P) * 86400
c["m5_MJ"] = c.A5_s / c.A1MJ_s
print("OK clocks with >= 10 timed eclipses:", len(c), "| median per-eclipse sigma", round(c.sigma_s.median()), "s; median N", int(c.n_timed.median()))
print("5-sigma amplitude floor (s): median", round(c.A5_s.median()), "| 1 M_J signal (s): median", round(c.A1MJ_s.median(), 1))
for m in (1, 3, 5, 13):
    print(f"  systems sensitive to {m:>2} M_J or less: {int((c.m5_MJ <= m).sum())}")
print("best 12:"); print(c.nsmallest(12, "m5_MJ")[["list", "P", "n_timed", "sigma_s", "A5_s", "m5_MJ"]].round(1).to_string(index=False))
c.to_csv(ROOT / "data/clocks/d66_timing_screen.csv", index=False)
