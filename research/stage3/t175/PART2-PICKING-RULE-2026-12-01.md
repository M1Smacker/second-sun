# T175 part 2: how the missed planets are picked (Claude, 1 Dec 2026)

**Committed before any example was chosen, drawn or looked at.** This is a lesson and a source of questions. It is **not a score or a rate, and it does not raise P.** It is not T174, and no setting is chosen from it.

## The two groups (T175 part 1, unchanged)
- **Bright, held:** magnitude under 12, "seen, then held back" (best saved score 7 or more, not found).
- **Faint, too faint:** magnitude 12 to 14, "too faint" (every scored crossing under 7).
- Only the 968 possible choosing planets on `design_seen == 1` stars. The script must get T175's bucket sizes again, or it stops.

## The order, with nobody choosing
1. In each group, sort the stars by the SHA-256 of `T175-part2-2026-12-01|<group>|<campaign>|<star>`. For each star, take only the first planet, sorted by the same text plus `|<trial>`. So each star gives one example, and a star with many missed planets does not get more.
2. For each planet, use its highest-scoring saved crossing. For a tie, use the earliest sector, then the product name in A to Z order. **This is the planet's strongest crossing by score, so it is easier than its average crossing.**
3. Show up to three from each group, in this order: bright 1, faint 1, bright 2, faint 2, bright 3, faint 3. They come one at a time, and Ahmed can stop at any point.
4. **The only reasons to skip one:** the file cannot be replayed, or the crossing's replayed score is more than 0.02 from the saved one. The script prints how many were skipped in each group and why, but not which stars. A boring, ugly or confusing picture is **never** skipped. If an example has been drawn, it stays.

## The picture
- It shows the real star's light, with the same planet planted in the loaded light as in X4 (`x4_faint.py`). The same frozen safe windows, eclipse mask and smoothing follow.
- Top: the light in the safe windows, before eclipses are cut. Grey areas were cut as eclipses. Bottom: the smoothed light that Petrova scores. Each row covers about 7 days, and days count from the start of the plotted light.
- It shows the group and the number, but no star name, sector, product, dates, dip marks, depth or score. The brightness scale comes from the light left after the eclipse cut, with fixed percentiles. It never uses the planted dip. Points outside the scale are not shown, so deep eclipses can run off the picture.
- **The group name tells us that the dip is planted and that Petrova missed the planet.** So this is practice at finding and judging a dip. It cannot measure how well either of us spots planets.

## Blind for both of us
- The script writes the answer to `data/t175/truth-<group>-<number>.json` and never prints it. Claude does not open that file, or look up the star, until both answers are saved.
- Claude looks at the picture, then writes and commits an answer. **Claude's answer is not shown to Ahmed first.** Then Ahmed answers in the chat. Only after that is the truth opened.
- **Questions:** (1) On which day is the planet's dip, and how sure are you? "I can't tell" is a good answer. (2) What made you choose it, and which other dip could fool you? For the bright group there is one more: why do you think Petrova held it back?
- After both answers, both are kept word for word with the truth. The saved reason Petrova held it is checked only then, if it is on file. If it is not, say so. A wrong answer is never called a failure.

## Limits
- At most six hand-sized examples, all from planets that helped choose B. Any idea they give is only a question. It would need its own written test on fresh planets, and the four-week plan's limits stay.
- The dip was added after the light was made. So the picture cannot show what the light product itself does to a real dip. That is T176's question.
- The same star may also have real dips. Nobody calls any of them a planet or a lead.
- Every star shown here is left out of any T174 scored set, because we have seen its light. The G1 stars, the hold-out and T167's items are not used: the stars come only from the design list.
- Pictures stay under `data/t175/`. They go only to Ahmed, never into the book or the repo.
