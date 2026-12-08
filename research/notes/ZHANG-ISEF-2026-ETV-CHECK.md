# Check: "ISEF Second Award, hidden circumbinary planets" (Ahmed's link, 9 Dec 2026, 2:13 am)

**Verdict:** the project is real and solid student work, but it is not machine learning and not new to us. The blog post Ahmed found is marketing copy that adds details the official abstract does not contain.

## What was read
- The blog post in full (riseglobaleducation.com, Shreyans Lodha, 7 Dec 2026). It names no student and is an admissions advert.
- The official ISEF abstract in full: abstracts.societyforscience.org, projectId 28164, booth PHYS039, Elizabeth Zhang (The Harker School), "Orbital Reconstruction and Discovery of Hidden Circumbinary Planets Through Eclipse Timing Residuals and N-Body Dynamics". It won a Second Award ($2,400) and the TUBITAK 1st Prize. CONFIRMED.
- Search-result summaries only (no full text read): CSEF 2026 award list S-17-03; Getley et al. 2017 (arXiv:1703.03518, MNRAS 468, 2932), Kepler-1660 / KIC 5095269, 7.70 MJ, found by Kepler eclipse timing; Getley et al. 2021 (arXiv:2104.12316), minimum detectable mass near 9.6 MJ at that period.

## What the abstract says
- Data: Kepler eclipsing binaries.
- Mid-eclipse times come from Bayesian nested sampling.
- The residuals are fitted with a light-travel-time (LTTE) model, started from a trust-region optimiser.
- Fits are judged by reduced chi-squared and a false-alarm probability.
- N-body simulations check that the orbit is stable.
- Results: 2 candidates "not listed in the NASA Exoplanet Archive", plus an independent recovery of Kepler-1660 b.

## The blog's claims compared with the abstract
| Blog claim | Abstract | Label |
|---|---|---|
| Machine learning is the core, trained on known CBPs | No ML anywhere; the method is model fitting | Blog WRONG |
| Kepler and TESS data | Kepler only | Blog WRONG |
| Transit dimming, twice Neptune, habitable zone, 1,200 ly | ETVs "without requiring planetary transits"; no sizes, distances or zones given | Blog UNSUPPORTED (likely invented) |
| Three candidates, one a two-planet system | Two candidates plus one known-planet recovery | Blog WRONG |
| Weeks on supercomputers vs hours on a laptop | Not stated | UNSUPPORTED |

## Limits of the method (my estimate, from the textbook LTTE formula, not measured)
- A 1 MJ planet at 1 au around a 2 Msun binary moves the binary by about 5e-4 au, which is about 0.25 s of light travel.
- Kepler eclipse times are good to seconds or tens of seconds. So LTTE only reaches massive planets or brown dwarfs on long orbits. This fits Getley 2021's floor of about 9.6 MJ near 238 d.
- Eclipse-timing planet claims have a poor track record. Starspots, apsidal motion and stellar third bodies all mimic them. The MNRAS 2025 study of seven post-common-envelope binaries found that most proposed models failed to predict new eclipses. A reduced chi-squared plus a FAP does not rule these out.
- Her candidates are unpublished (no names, no paper), so they cannot be checked. NOT TESTED.

## What it changes for us
- Nothing new on the plan. Eclipse timing is already Donnie task 049 (sent 9 Dec), which never counts toward P. The published TESS version, Thornton et al. 2025 (arXiv:2512.07934, 27 candidates), was already in the wave-1 gap check and the Donnie audits.
- Kepler-1660 is a G1 star (Fence A) and is on 049's no-light list, so we cannot reuse her known-answer test.
- Her pipeline steps are a useful template, already covered by 049's two-way precision check: nested-sampled eclipse times, an LTTE fit, and an N-body stability gate.
