# Clock builder v0: design test, preregistered (Claude, 13 Dec 2026, 2:16 am, before any light opened)

Question: does a clock refitted on a star's own light predict a held-out late sector better than the catalogue clock, well enough for the mask?

Stars: design stars only (targets/r1_targets.csv, design_seen == 1, lists g2 and g3; Fence B never read; TIC 1883519478 excluded), with a catalogue clock (P, T0, wp finite), 0.5 d <= P <= 40 d, at least 3 sectors of light, and the last sector at least 300 days after the first.

Method per star: hold out the LAST sector. Build the clock on the other sectors (clockbuild.build, prior = catalogue clock). In the held-out sector, time every primary with clockbuild.time_eclipses using the TRUE-free prior of the builder clock and a window of max(w/2, 2 h) (the same timer for both clocks' checks; a held-out eclipse must reach SNR 7 and have both halves covered). Stars with no timed held-out primary are "not testable" and counted.

Per testable star, for each clock (builder; catalogue):
- prediction error = predicted minus measured time of the held-out primaries (median over them);
- pass if |error| <= max(3 x sqrt(sigma_pred^2 + sigma_meas^2), 15 min); catalogue sigma_pred from its eT0 and eP (0 when missing, as Petrova 1.0 does);
- also: does the held-out primary fall inside the Petrova 1.0 window (pad 1.5 x width, plus 3 sigma drift) built from that clock?

Gate (Donnie 056's design gate, taken over by Claude): of the first 20 testable stars in a fixed order (sorted by sha256 of the TIC id string), at least 18 builder clocks pass. Builder refusals count as fails in the gate.
Reported for all testable stars: builder OK and REFUSE counts with reasons, pass rates for both clocks, inside-window rates for both clocks, median |error| for both, binned by list (g2, g3) and period (under 3 d, 3 to 10 d, over 10 d).
Adoption is NOT decided by this test: if the gate passes, the next step is the T197 rerun and a bench score (T156 and planets) with builder windows.
Settings in clockbuild.py are frozen at commit of this file; no change after light is opened, except a recorded bug fix with the test rerun.
