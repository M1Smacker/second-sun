---
hide: [toc, footer]
title: "7.3 Too deep, too early"
---

# Too deep, too early

<div class="tw-plot" data-src="u7-too-deep"></div>

<p class="tw-plot__ask">Touch the bottom of this dip. How much of the star's light is missing?</p>

## The size limit

A planet can only block as much light as its shadow covers. The fraction blocked is the planet's area over the star's area: (planet radius / star radius) squared. The largest planets are about twice Jupiter's size, 0.2 times the Sun's radius. So on a star of radius \(R\) (in Suns), no planet can block more than \(d_{\max} = (0.2/R)^2\).

This star has a radius of 2.46 Suns. The most a planet could block is (0.2 / 2.46) squared, about 0.0066, or 6,600 ppm. The dip removes about 32%: nearly fifty times too much. It is an eclipse by a star.

<aside class="tw-mn" markdown>
**Size check.** If a dip is more than three times deeper than a two-Jupiter planet could make on this star, it is not a planet. (Our rule L16. Three times, because a star's catalogue radius can be off when it is really two stars.)
</aside>

## The edge of the data

<div class="tw-plot" data-src="u7-gap-edge"></div>

<p class="tw-plot__ask">Where does the dip begin? What was happening just before it?</p>

When TESS sends its data home it stops observing for a few hours. When it starts again, the camera has cooled or warmed a little, and the light often restarts too low and climbs back. A search sees a low stretch with normal light after it: a dip. Dips that start exactly at a gap deserve suspicion. We tested a rule that removes them, and rejected it: real planets fall near gaps too, and the rule would have thrown away too many of them (rule L15, rejected).

## Think it through

<div class="tw-prob" data-answer="6600|6610|6611" data-tol="0.03" data-unit="ppm" data-why="(0.2 / 2.46)^2 = 0.00661 = 6,610 ppm." markdown>
**1.** A star has a radius of 2.46 Suns. What is the deepest dip a planet of 0.2 Sun radii could make, in ppm?
</div>

<div class="tw-prob" data-answer="10000" data-tol="0.02" data-unit="ppm" data-why="(0.2 / 2)^2 = 0.01 = 10,000 ppm." markdown>
**2.** And on a star of 2 Suns?
</div>

## Sources

- TIC 469524265: radius 2.46 Suns from its TESS file header; dip 316,252 ppm (Census 2 batch 138).
- Size rule L16 and its test (real 51.9%, upside-down 12.9% of flagged dips; 2.6% of found test planets, all of them deeper than any real planet): `research/PETROVA-LESSONS-REGISTER.md`, 17 Dec 2026.
- Gap-edge rule L15, rejected 16 Dec 2026: same register. TIC 283950549: `research/stage3/census/OPEN5-CHECK-2026-12-16.md`.
- Plot data: `research/stage3/census/p13/make_u7.py`.
