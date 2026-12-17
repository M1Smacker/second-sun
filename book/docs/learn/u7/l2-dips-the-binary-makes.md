---
hide: [toc, footer]
title: "7.2 Dips the binary makes"
---

# Dips the binary makes

Every star in our hunt is an eclipsing binary: two stars that take turns blocking each other. Petrova hides their eclipses before it searches, using a clock: the binary's period and the time of one eclipse. When the clock is right, the eclipses disappear. When it is wrong, they come back as "dips".

<div class="tw-plot" data-src="u7-repeat"></div>

<p class="tw-plot__ask">Ignore the deep dips: those are the pair's own eclipses. Touch the small ones at the blue and grey lines. How many days apart are the two blue ones?</p>

## A dip that comes back

A planet around two stars does not keep time with them. It orbits both stars on its own, slower path, so its transits fall at different moments of the binary's orbit every time. An eclipse does the opposite: it comes back at the same moment of every orbit. So the test is simple. Fold the star's light at the binary's period and look at the same moment on the other orbits. If the dip is there again, at least half as deep (\(d_{\text{other}}/d_{\text{dip}} \ge 0.5\)), it belongs to the binary.

<aside class="tw-mn" markdown>
**Fold.** Cut the light curve into pieces one period long and stack them. Anything that keeps time with that period lines up; anything else spreads out.
</aside>

This star's small dips come every 4.17 days, exactly half the pair's 8.33-day period, always at the same two moments of its orbit. Most likely a second eclipsing pair is blended into the same pixels. Either way, they keep time, so they are not a planet.

In our Census, 109 of the 364 real dips Petrova flagged came back like this on other orbits. Of the 62 upside-down dips, 1 did. Upside-down light has no eclipses to come back, so this check is almost blind to them, which is exactly what you want from a check.

## A clock that is wrong

<div class="tw-plot" data-src="u7-wrong-clock"></div>

<p class="tw-plot__ask">The grey lines show where the catalogue says the eclipses are. Count the real eclipses instead: how many fit between two grey lines?</p>

The catalogue gave this star a period of 10.11 days. Its eclipses actually come every 1.69 days, one sixth of that. Petrova hid the eclipses where the catalogue said they were, so the other five out of every six came through, and one of them was flagged as a dip. Another 29 dips in the Census repeat at a simple fraction or multiple of the catalogue period (a half, a third, double), the same mistake.

## Between the eclipses

Some pairs orbit so closely that they pull each other into egg shapes, and their light swells and dips between eclipses as they turn. A swing like that can look like a dip a quarter of an orbit away from an eclipse.

<div class="tw-plot" data-src="u7-quadrature"></div>

<aside class="tw-mn" markdown>
**Quarter-phase check.** Binary period under 7 days and a dip 0.15 to 0.35 or 0.65 to 0.85 of an orbit after an eclipse: treat it with suspicion. (Our rule L9.)
</aside>

## Think it through

<div class="tw-prob" data-answer="6" data-tol="0.05" data-unit="" data-why="10.11 / 1.69 = 6.0: the catalogue period is six of the real ones." markdown>
**1.** The catalogue period is 10.11 days; the real eclipses come every 1.69 days. How many real periods fit in the catalogue period?
</div>

<div class="tw-prob" data-answer="30|29.9" data-tol="0.03" data-unit="percent" data-why="109 / 364 = 0.299, about 30%." markdown>
**2.** 109 of 364 flagged real dips came back on other orbits. What percentage is that?
</div>

## Sources

- Repeat test on all 364 real and 62 upside-down tier-1 dips of Census 2 batches 101 to 150: our measurement, `research/stage3/census/p13/leak_study.py` (17 Dec 2026).
- TIC 22698381: catalogue clock 10.112 d (Census target list); eclipses every 1.686 d measured in its sector 13 light (14 eclipses).
- TIC 257687262 is HD 32124, listed in SIMBAD as an eclipsing binary. Rule L9: `research/PETROVA-LESSONS-REGISTER.md`.
- Plot data: `research/stage3/census/p13/make_u7.py`.
