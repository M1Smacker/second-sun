# T176 step A result: ready-made Eleanor light DOES NOT HELP our faint stars (Claude, 1 Dec 2026, 2:36 pm)

**Plain verdict: DOES NOT HELP.** At the same times, a 10-hour dip stands out **1.03 times** as much in Eleanor light as in the best light we already have (95% interval 0.96 to 1.08; 150 stars, 274 star-sectors). The committed rule needs the top of the interval to be below 1.10. **Do not add the ready-made light as it is.** It ran once, under rules committed first (`6aaf7a2c`). The full output is in `step_a.out.txt`.

| Eleanor light, 10 hours, magnitude 12 to 14 | Middle gain | 95% interval | Stars |
|---|---|---|---|
| **Against our best light (MAIN)** | **1.03** | **0.96 to 1.08** | **150** |
| Against QLP only | 1.11 | 1.05 to 1.16 | 142 |
| Against TESS-SPOC only | 0.97 | 0.89 to 1.03 | 70 |
| Against SPOC (2-minute) only | 0.87 | 0.75 to 1.08 | 24 |

- The other lengths agree: 1.00 at 6.5 hours and 1.01 at 15 hours. The other Eleanor column (PCA) gives 0.98 to 1.00. They decide nothing.
- **Eleanor beats QLP alone by about 11%, but not TESS-SPOC light, so there is little or no gain over our best light.** The QLP result was reported as written, but it is not the main question. It is not a new route, and the reach estimate says that 1.1 times gives at most 1.0 point reaching the limit, before checks.
- Over all product pairs, the middle relative depth was 0.98, and our 10-hour noise was 1.12 times Eleanor's. These are separate middle values, so multiplying them does not give the gain.

## Limits
- 15 of 365 star-sectors had no product of ours with 200 matched points. Another 76 had no usable gain. In 135 of the 556 product pairs, the eclipse depth could not be measured. **So the result covers 274 of the 365 star-sectors (75%) and may not hold for stars without clear eclipses.**
- Picking the best of up to three products favours ours a little. Eclipse depth is only an approximate stand-in for planet depth.
- It uses matched times only. A middle 89% of our light had an Eleanor match, and step A cannot show a gain from times that only Eleanor has.
- It covers Sectors 1 to 26 only and says nothing about dips planted in pixels, newer sectors or an improved version.
- It is a diagnosis on design stars. No P, filter or old verdict changes.

## What it means
**"Is it the light?" gets one part of an answer:** another ready-made light, made in a different way, gives about the same dip strength as our best light. This does **not** show that better light is impossible. But swapping in this product is not the missing 10 points, so our own version would need a real change in method.

**Next:** step B (our own version) stays a draft (`ad9e3263`, committed before this result). Its rules and its 1.5 times mark do not change because of this result. First, read the FIX 109 check, because step B needs a fair QLP comparison.
