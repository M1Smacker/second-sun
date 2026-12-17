---
hide: [toc, footer]
title: "7.1 Dips the spacecraft makes"
---

# Dips the spacecraft makes

Petrova flagged a dip on this star, in sector 34, near BTJD 2247.6. On its own the light is noisy, and the dip is hard to see.

<div class="tw-plot" data-src="u7-shared-c"></div>

Now the same days for all 39 Census stars where Petrova's search marked something in that window, averaged. Each star's own noise is different, so it averages away: random noise shrinks by about \(\sqrt{N}\), and \(\sqrt{39} \approx 6\). Whatever they share is left.

<div class="tw-plot" data-src="u7-shared-stack"></div>

<p class="tw-plot__ask">Touch the light before and after the orange line. Before reading on, guess: what could make stars hundreds of light years apart dim together, and recover together?</p>

## One camera, many stars

Stars do not coordinate. When many stars dim at the same moment, the cause is the thing they share: the telescope. Averaged, the 39 stars sag by about 0.02% (200 ppm) for most of a day, from about BTJD 2247.0, and recover right after the thrusters fire at 2248.02. A planet crosses one star. The spacecraft touches every star on the camera at once.

<aside class="tw-mn" markdown>
**Shared-time check.** Count how many other stars in the whole hunt dip within 0.1 day of this dip, on the same camera in the same sector. Three or more: the dip is very likely the spacecraft. (Our rule L11.)
</aside>

This only works if you look across the whole hunt. Our Census searches 50 stars at a time, so each batch saw only one or two of them. Petrova judged each star alone, and each dip looked fine on its own.

## The thrusters

TESS keeps itself pointed with spinning wheels. Every few days the wheels spin too fast, and small thrusters fire to slow them: a **momentum dump**. For a few hours afterwards the pointing can wander a little, and the star's light slides across the edges of its pixels.

<div class="tw-plot" data-src="u7-dump"></div>

<p class="tw-plot__ask">The orange line is the thruster firing. Touch the light just after it, then the dip. What does the light do first?</p>

After the dump, the light rises by about 0.4% for half a day, then falls for about 0.6 day. Measured against that bump, the fall looks like a dip of 3,242 ppm. The light curve alone did not show what happened. The pictures did: when we cut out the star's own pixels, neighbouring pixels moved in opposite directions (one brighter, one dimmer). That is light sliding sideways as the image moves, and the strongest dimming sat on a different star five pixels away.

## Think it through

<div class="tw-prob" data-answer="220" data-tol="0.15" data-unit="ppm" data-why="The averaged light sits about 200 to 260 ppm low between BTJD 2247.0 and 2247.9." markdown>
**1.** On the averaged plot, about how many ppm below normal is the light between BTJD 2247.0 and 2247.9?
</div>

<div class="tw-prob" data-answer="0.86|0.9" data-tol="0.06" data-unit="days" data-why="1782.65 - 1781.79 = 0.86 days." markdown>
**2.** The thrusters fired at BTJD 1781.79 and the dip is centred at 1782.65. How many days after the dump is the dip?
</div>

## Sources

- Shared moment in sector 34 (29 stars in 23 batches by batch 139; 39 stars with a dip in the window by batch 150, averaged here) and rule L11: our measurement, `research/stage3/census/LEADS-29-CHECK-2026-12-16.md` and `research/PETROVA-LESSONS-REGISTER.md` (16 Dec 2026).
- TIC 201521488: light curve and pixel check, `research/stage3/census/LEADS-B137-150-CHECK-2026-12-17.md` (QLP light; TESScut 11x11 pixels from MAST, 17 Dec 2026).
- Plot data: `research/stage3/census/p13/make_u7.py`, from TESS light curves (QLP and TESS-SPOC) downloaded from MAST. Each light curve is binned to 30 minutes.
