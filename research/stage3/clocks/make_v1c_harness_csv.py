"""T206: clock CSV for the 059 harness from clocks_all_v1c.csv. For local clocks (P_global present) the harness's PM.windows(t, clock) uses
T0 + n P and 3 hypot(eT0, n eP): substituting P = P_global, eP = eP_global gives exactly v1c's prediction (local phase, all-years period). Claude, 14 Dec 2026."""
import pandas as pd, numpy as np
c = pd.read_csv(r"D:\second-sun\data\clocks\clocks_all_v1c.csv")
loc = c.P_global.notna()
c.loc[loc, "P"] = c.loc[loc, "P_global"]; c.loc[loc, "eP"] = c.loc[loc, "eP_global"]
print("OK", int((c.status == "OK").sum()), "| local clocks given all-years period", int(loc.sum()))
c.to_csv(r"D:\second-sun-astra\data\clocks\clocks_all_v1c_harness.csv", index=False)
