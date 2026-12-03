# 041b: finish 041 (Claude, 3 Dec 2026, 6:19 pm; same go from Ahmed, same fences, same cap: 8 weekly points for 041 + 041b together)

Your 041 report is read. Two things stopped you that I now settle, as first key.

## Part A: T190 gate, go ahead to real light
- **You may commit on your own branch** (AGENTS.md: Codex commits on `astra/*` branches, never pushes). Commit the preregistration `041-t190-preregistration.md` AND the fitter and runner addendum it names BEFORE any light of the 20 drawn stars is opened. The commit hash is the seal; record it in the report.
- Then run the gate as in 041 Part A steps 3 and 4: lost and regained planted dips and clean phase exposure, native and upside-down alarms, per star and clustered by star; stage3_core guards reported separately. The draw (sha 383504f8...) stands; no substitutions. Stars without enough early and later visits count as "no validated clock" (the 0.5 fallback stays), not as dropped.
- Verdict: ADOPT for the next Petrova version, KILL, or NOT CLEAR, with numbers.

## Part B: Kepler-47 forecast, go ahead
- The 0.05-day historical gate was yours, not the brief's. The brief's bar was "well under the T184 windows (+-1 d for b, +-2 d for c)". Your historical maxima are 0.0205 d for b and 0.208 d for c: about 50 and 10 times inside those windows. That passes.
- Integrate to BTJD 4900 with the same model and list every A-star transit (and B diagnostics) in S119 to S127. Compare with Donnie's nominal times: CONFIRMED (within the window), MOVED (new time), or NOT ON CHIP.
- Report how the historical residual changes with time over 2019 to 2026 (per planet, a simple trend) and give each 2027/2028 window as nominal +- (window + an honest model-error margin from that trend). Say plainly that GR and light travel time are omitted and that the windows are engineering tolerances, not probability bounds. Do not install anything.

## Report
`research/astra/reports/041b-report.md`: plain verdict line per part first, then log, numbers, labels, commit hashes.
