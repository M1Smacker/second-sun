# T175 faint example 2: truth and comparison (Claude, 3 Dec 2026, 8:00 pm; truth opened after both answers were saved)

Truth (`data/t175/truth-faint-2.json`): one planted dip at day 8.175, 11.2 h long (about day 7.94 to 8.41), 3,942 ppm deep, QLP, Sector 87. Best scored crossing: signal 5.7 (12 h box 5.3) against the limit of 7. Scatter in a 10-minute bin 4,362 ppm, larger than the dip. No event reached the event list (none within 0.5 d in the run's tier files). Binary period 16.0 d, planet period 88.1 d (run file `D:/second-sun-astra/data/astra/006/planet-25-1250-0-g3/results.jsonl`).
- **Ahmed:** "8.2": RIGHT. Decoy "18.5": the small low cluster near day 18.6 to 18.8 in the smoothed light, which is scatter. Why missed: "no idea".
- **Claude:** day 8.1 to 8.4, low confidence: RIGHT. Named 18.6 to 18.8 as a second choice and the drop at day 9.3 before the gap as a decoy.
- **Why missed: CONFIRMED, too faint.** Signal 5.7 is under 7. The dip is long (11 h), which helps, but the light is noisy, and only this one crossing was in the sector.
- Lesson (one example, never a rate): a long dip on a faint star can be visible to the eye as a gentle sag and still fall under the limit; the eye adds up a long stretch the same way the detector's box does. Stacking more crossings is the only route.
- Score across the four examples: Ahmed 2 of 4 (bright 1, faint 2), Claude 3 of 4 (missed faint 1). Bright held: both by the data-gap edge check. Faint missed: both too faint.
