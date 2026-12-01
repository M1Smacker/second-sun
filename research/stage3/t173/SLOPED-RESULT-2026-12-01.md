# T173 sloped-bump check: PASS (Claude, 1 Dec 2026, 6:46 pm)

The rules were committed before the run (`ae8243c6`), and it ran once. It used made-up light only. Output: `sloped_check.out.txt`. Every rule passed in all four kinds of light, with no errors.

| Light (40 seeds each) | Sloped bumps counted with the cuts (10,000 / 3,000 ppm) | Clear dips found, no cuts / cuts | Noise events, cuts and strength 5+ | Error rule / true noise |
|---|---|---|---|---|
| 30 minutes | 0 / 0 | 40 / 40 | 0 | 1.011 |
| 10 minutes | 0 / 0 | 40 / 40 | 0 | 0.996 |
| 200 seconds | 0 / 0 | 40 / 40 | 0 | 1.002 |
| 2 minutes | 0 / 0 | 40 / 40 | 0 | 1.002 |

- **Reported only:** with no cuts, sloped 10,000 ppm bumps counted in 0, 1, 3 and 2 of 40, and 3,000 ppm ones in 0, 0, 1 and 0. Sharp bumps counted in 9, 16, 15 and 16 of 40 with no cuts, and 0 with the cuts. So the 200-second light also behaves like the rest: sharp edges cause most of the events, and the cuts remove them.
- **The smoke check of 4:38 pm stays FAILED.** It used sharp bumps and no cuts, which the real test does not do. This check copies the real test, so its PASS allows the real run. It is not a new score for the old check.
- **Not covered:** real light, wavy made-up light, and other dip lengths and depths. The real test has its own 10% limit on planted bumps.
