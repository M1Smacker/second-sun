---
hide: [toc, footer]
title: "6.1 Smoothing out slow changes"
---

# Smoothing out slow changes

Stars wander. Our two-sun star drifts by about 0.1% over days (lesson 5.1), more than a small planet's whole dip. Before searching for dips, every search first divides out these slow changes. This plot shows what that does, done with a window half a day wide.

<div class="tw-plot" data-src="u6-smoothed"></div>

<p class="tw-plot__ask">The slow drift is gone, but look at the two eclipses: they used to remove 36% of the light. Touch their bottoms now. Before reading on, guess: where did the rest of the eclipse go?</p>

## The running median

The simplest way to follow a slow change: at each moment, take the **median** of all the measurements within a window around it, and divide by it. A slow drift is the same across the window, so it divides away. A short dip is only a small part of the window, so the median mostly ignores it, and most of the dip survives.

<aside class="tw-mn" markdown>
**Running median.** For each moment, the middle value of the measurements in a window of fixed width centred on it. It follows changes slower than the window and ignores changes much shorter than it.
</aside>

The catch is in "much shorter". When a dip lasts as long as the window, the median falls into the dip and divides most of it away. The smoothing cannot tell a slow change from a long dip: it only knows how long each one lasts.

## Measured on our star

In sector 46 both visible eclipses are secondaries, each about 13 hours long (lesson 4.3). Our script divides the light by running medians of five widths and measures how much of each eclipse's depth survives:

| Window | Depth kept |
|---|---|
| 6 hours | 17% |
| 12 hours | 48% |
| 1 day | 91% |
| 2 days | 100% |
| 3 days | 100% |

A window shorter than the eclipse eats most of it. A window about twice as long keeps nearly all of it, **but only because this dip is huge**: it removes 36% of the light. A planet's dip is a hundred times smaller, and it does much worse.

## A small dip loses more

So we planted dips of three depths in this same sector's real light, at 16 places with a full 2-day window, and smoothed each one with a 2-day running median. This table shows the average share of the dip's depth that survives:

| Dip length | 360,000 ppm (like our eclipse) | 3,000 ppm (like our planet) | 1,000 ppm |
|---|---|---|---|
| 13 hours | 100% | 84% | 73% |
| 15 hours | 100% | 80% | 68% |
| 20 hours | 100% | 66% | 56% |

Why would a smaller dip lose a bigger share? A 13-hour dip fills 27% of a 2-day window. Those low points push the middle value down into the lower part of the ordinary scatter. For a dip far deeper than the scatter, that moves the middle by about half the scatter. For this star that is about 400 ppm: too small to see beside 360,000 ppm, but a seventh of 3,000 ppm. A 1,000 ppm dip is barely bigger than the 2-minute scatter (861 ppm), so it mixes with it and the simple estimate no longer works. The star's own slow changes also matter, and we have not measured their share of the loss. The results vary from place to place: for the 3,000 ppm, 15-hour dip, from 65% to 87%. Many of the 16 places are only a day apart, so their 2-day windows overlap. They are not 16 independent tests, and this is one bright star in one sector.

## Think it through

<div class="tw-prob" data-answer="48" data-tol="0.03" data-unit="percent" data-hints='{"52":"That is the part eaten. The question asks for the part kept."}' data-why="The 12-hour window keeps 48% of the eclipse's depth." markdown>
**a.** With the half-day (12-hour) window of the plot, what share of the eclipse's depth is kept, in percent?
</div>

!!! example "Worked example: the depth you would measure"
    The secondary eclipse is 35.8% deep. A 12-hour window keeps 48% of it.

    **Step 1. Multiply.** \(0.358 \times 0.48 = 0.172\).

    **Step 2.** After smoothing, the eclipse looks only **17% deep**: less than half its real depth.

!!! question "Your turn, half done: a planet's dip"
    A planet's dip 3,000 ppm deep, smoothed with a window that keeps 91% of a dip that long. Step 1: kept share 0.91. Finish: the depth after smoothing, in ppm.

<div class="tw-prob" data-answer="2730" data-tol="0.02" data-unit="ppm" data-hints='{"270":"That is the part lost. Multiply 3,000 by the kept share, 0.91."}' data-why="3,000 x 0.91 = 2,730 ppm." markdown>
**Your turn.** The depth after smoothing, in ppm:

<details class="tw-sol" markdown><summary>Worked solution</summary>

\(3{,}000 \times 0.91 = 2{,}730\) ppm. A shallower dip is harder to find, and a dip that seems shallower than it is would give a planet that seems smaller than it is.

The rule: **the smoothing window must be much longer than the dips you hope to find**.

</details>
</div>

## Why this matters for Second Sun

A planet around two stars can make long dips: crossing a star slowly takes many hours (lesson 4.4's 0.4-day dip lasted almost 10 hours). Petrova smooths with a 2-day window. It uses a biweight, a close cousin of the median that gives points far from the middle less weight. On the same planted 1,000 ppm dips, the biweight keeps 68% at 15 hours and 57% at 20. Our older test on made-up light (FIX 11) found 68% and 57%. The new test covers one bright star in one sector, so other stars can differ. A longer window would keep more, but follow the star's slow changes less well, leaving more of them to look like dips. Choosing the window is a trade, and like every Petrova setting it is fixed before a search and never tuned on its results.

## In a few sentences

Searches divide out a star's slow changes first, often with a running median: the middle value in a window around each moment. Changes slower than the window vanish; dips much shorter than it survive; dips as long as the window are eaten. On our star's 13-hour eclipses, windows of 6 hours, 12 hours, 1 day and 2 days keep 17%, 48%, 91% and 100% of the depth. Those numbers are for a huge, 36% deep eclipse. A small dip loses more: with the same 2-day median, a 13-hour planet dip of 3,000 ppm keeps 84% and one of 1,000 ppm keeps 73%. The window must be much longer than the dips we hope to find, and a test on a deep eclipse does not show how well a planet's dip survives.

## Problems

<div class="tw-prob" data-answer="2400" data-tol="0.02" data-unit="ppm" data-hints='{"600":"That is the part lost. Multiply 3,000 by the share kept, 0.80."}' data-why="3,000 x 0.80 = 2,400 ppm." markdown>
**1.** A 15-hour planet dip is 3,000 ppm deep. From the second table, a 2-day window keeps 80% of it on average. How deep does it look after smoothing, in ppm?

<details class="tw-sol" markdown><summary>Worked solution</summary>

\(3{,}000 \times 0.80 = 2{,}400\) ppm. A deep eclipse of the same length would have kept all of its depth.

</details>
</div>

<div class="tw-prob" data-answer="no" data-hints='{"yes":"How deep did the eclipse look after a 6-hour window? 17% of its depth."}' data-why="A 6-hour window keeps only 17% of a 13-hour eclipse: most of the dip is divided away." markdown>
**2.** Would a 6-hour window be a good choice for finding 13-hour dips? (Yes or no.)

<details class="tw-sol" markdown><summary>Worked solution</summary>

**No.** It keeps only 17% of their depth.

</details>
</div>

## Sources

- Our measurement (`book/tools/lesson_plots_u6a.py`, 24 Nov 2026): TESS sector 46 SPOC 2-minute light of TIC 172900988 (MAST), divided by centred running medians 0.25, 0.5, 1, 2 and 3 days wide; depth kept 0.17, 0.48, 0.91, 1.00, 1.00 for the two 13-hour secondary eclipses. The script finds eclipses by their depth and stops unless the kept share rises with the window, a 6-hour window keeps under half and a 2-day window over 90%. (Its first version wrongly took the deepest visible dip for the primary eclipse; in sector 46 the primary falls inside the data-sending hole of lesson 5.2.)
- Small dips: our test `book/tools/lesson_checks_2026_11_30.py` part C (30 Nov 2026). It plants box-shaped dips of 13, 15 and 20 hours at 16 places in the same sector, with the eclipses cut out and at least 95% of the 2-day window's points present. It measures the dip after a 2-day median and after Petrova's 2-day biweight (wotan). The biweight keeps 80%, 74% and 60% of a 3,000 ppm dip, and 73%, 68% and 57% of a 1,000 ppm one.
- The older 57% and 68% for 20-hour and 15-hour dips: FIX 11 (`research/stage3/FIX-QUEUE.md`), from one random draw of made-up light. This lesson first put it beside our deep-eclipse numbers without explaining why they differ.
