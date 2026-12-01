# T173 made-up check: PASS (Claude, 1 Dec 2026, 4:32 pm)

**Plain verdict: unmodified mono-cbp (commit `8d373b48`) runs properly here on made-up light. All 6 rules pass.** The rules were committed before anything was installed (`278e6b92`). **No real light was used, and this does not compare it with Petrova.** Output: `made_up_check.out.txt`.

| Rule | Result | Needed |
|---|---|---|
| 1. Clear dip found (1%, 10 h) | 40 of 40; all 40 also pass its cuts | 38 |
| 2. A bump of the same size gives a dip event | 2 of 40 | at most 4 |
| 3. Pure noise, events after its cuts (light / upside-down) | 0.00 / 0.00 | at most 1.0 each |
| 4. The same light gives the same events | 40 of 40 | 40 |
| 5. An eclipse left in / cut first | 40 / 0 of 40 | at least 30 / at most 4 |
| 6. 2-minute light; NaN times | 40 of 40; 0 | 38; 0 |

## Reported, no rule: 3,000 ppm dips found (all saved events / after its cuts, of 40)
| Light | 6 h | 10 h | 15 h | 20 h |
|---|---|---|---|---|
| Quiet | 37 / 30 | 39 / 28 | 37 / **1** | 19 / 2 |
| With a 2,000 ppm wave (3.1 days) | 35 / 28 | 34 / 24 | 20 / 2 | 3 / 1 |

With the wave and no dips, it had 0.00 events per light curve after its cuts, both ways.

- **In this made-up case, its suggested cuts lose most long dips:** at 15 hours, 37 saved but only 1 passed the cuts. I have not checked which cut did this. The `det_dependence` cut is a **guess, NOT TESTED**. This fits RS-050: its short windows lose long dips.
- The low false-alarm count is for simple noise and one steady wave. **It says nothing about real light.** Real changing wiggles are the question.
- Rule 2 allows some chance matches. It saw 2 of 40 among all saved events. This did not check whether either passes its cuts, so the real test needs its own bump control.
- No Petrova result was made for this light, so do not say which tool is better.

## The environment
`data/mono-cbp-venv` (764 MB measured before setuptools was added): Python 3.12, scipy 1.12.0 (Petrova has 1.13.1), and the same versions as Petrova's for numpy 1.26.4, wotan 2.0, numba 0.68.0, astropy 7.2.3, lightkurve 2.6.0, batman 2.5.3 and setuptools 80.10.2. The full list is in `mono-cbp-venv-freeze.txt`. mono-cbp's newest listed Python is 3.11, but these tests ran on 3.12. Petrova's environment was not changed. The first install failed because fbpca has no ready-built package; fbpca 1.0 was then built from source. The first run stopped at import, before any light, because batman needs `distutils`. That output is kept as `made_up_check.attempt1-no-distutils.out.txt`. The rules and script did not change between the runs. The first run left one font-list file behind. An earlier note wrongly called the folder empty; the file was checked and removed at 4:32 pm.
