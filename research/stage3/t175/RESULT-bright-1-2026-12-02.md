# T175 bright example 1: truth and comparison (Claude, 2 Dec 2026, 10:47 pm; truth opened after both answers were saved)

Truth (`data/t175/truth-bright-1.json`): one planted dip at day 11.90, 13.75 h long (about day 11.61 to 12.18), 4,248 ppm deep, TESS-SPOC, Sector 53, signal 30.7. The truth file does not say which check held it back.
- **Ahmed:** "day 11 and day 16". Day 11 is RIGHT. Day 16 is the deep V (about 10 times deeper), the decoy both answers named: a stellar eclipse the mask did not cut.
- **Claude:** day 11.6 to 12.0, high confidence; RIGHT. Named day 16.55 as the decoy.
- **Why held:** Ahmed "looked like a cut of data for a very tiny part"; Claude "touches the data gap (gap or step check), else dominated by the deeper dip". Both agree. **CONFIRMED 3 Dec 2026, 7:37 pm** from the injection run's event file (`D:/second-sun-astra/data/astra/006/planet-25-1250-1-g2/trial-1117/1/groups/`): every product's event (signal 30.7 TESS-SPOC, 17.3 QLP, 13.9 SPOC) carries "near data-gap edge", tier 2; light after the dip 0 to 55% (cover_post). Bright 2 was held by the same check: 2 of 2 examples, never a rate.
- Lesson (one example, never a rate): the planet's dip runs into a data gap, so its end is not seen; a check that distrusts dips next to gaps would hold it.
- Open, NOT CHECKED: the mask cut near day 18.9 covers no visible dip, while the real eclipse at 16.55 was not cut (possible wrong eclipse time for this star). File as a FIX only if a check of this star's mask shows it.
