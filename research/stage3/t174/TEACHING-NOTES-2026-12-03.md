# How to teach planet spotting: research notes (Claude, 3 Dec 2026, 1:20 am)

Question tied to a decision: how should the T174 training set be built so Ahmed's eye gets better on NEW stars (transfer), not just on the cards he saw?

## Read in full
1. **Sha, Toh, Remington and Jiang 2020**, "Perceptual learning in the identification of lung cancer in chest radiographs", Cogn. Res. 5:4. https://pmc.ncbi.nlm.nih.gov/articles/PMC6997313/ (whole article read: intro, methods, results, discussion).
2. **Brunmair and Richter 2019**, "Similarity matters: a meta-analysis of interleaved learning and its moderators", Psychol. Bull. 145:1029. Accepted manuscript, https://www.psychologie.uni-wuerzburg.de/fileadmin/06020400/2019/Brunmair_Richter_in_press__2019_META-ANALYSIS_OF_INTERLEAVED_LEARNING.pdf (body read in full, references skimmed). Stored at `data/teaching-papers-2026-12-03/` (4.9 MB, not in Git).

## Not read in full (lead only)
3. Maddox, Ashby and Bohil 2003, delayed feedback (JEP:LMC 29:650): from citing papers only (https://pmc.ncbi.nlm.nih.gov/articles/PMC11970646/). Claim: feedback 2.5 s or more late almost stops learning of "look and feel" categories that cannot be put in one rule. **LIKELY**, not read.

## Findings
| # | Finding | Label | Exact words |
|---|---|---|---|
| 1 | Novices at chance became better on NEW images after 4 short sessions with feedback. Learning transfers. | CONFIRMED (1) | "Performance improved across training sessions, and notably, the improvement transferred to the classification of novel images." |
| 2 | Feedback should show WHERE the sign is, not only right or wrong; it points attention at the relevant part. | CONFIRMED (1) | "guides participants to attend to the relevant region of the images." |
| 3 | The sign plus its surroundings is what is learned; the sign cut out alone, or the background alone, transfers poorly. So show the dip with enough light around it to compare. | CONFIRMED (1) | "the regions immediately surrounding the tumor were important." |
| 4 | People also memorise incidental features of a trained image that do not transfer. So the test must use stars never seen in training. | CONFIRMED (1) | "participants learned incidental properties in the background of a specific image" |
| 5 | Interleaving (mixing kinds) beats blocking (one kind at a time) for visual categories, moderate to large effect: paintings g = 0.67, overall g = 0.42 from 59 papers. | CONFIRMED (2) | "Interleaved practice was best for studies using paintings (g = 0.67) and other visual materials." |
| 6 | Interleaving helps most when different kinds look alike and members of one kind vary a lot. That is exactly planets vs fakes. | CONFIRMED (2) | "Interleaving is clearly effective for inductive learning of complex visual material with high similarity between categories but not within categories." |
| 7 | Items must follow each other closely; gaps or spacing between them kills the interleaving gain (g 0.73 immediate vs 0.22 spaced). | CONFIRMED (2) | "interleaving is effective only when items are presented in immediate succession without spacing." |
| 8 | Repetition of fewer cards and more different cards gave about the same transfer; both matter. | CONFIRMED (1) | "a two-fold increase in repetition largely offset the cost of a two-fold decrease in image variability." |
| 9 | Feedback must be immediate. | LIKELY (3) | not read |
| 10 | Side by side pairs (one planet, one fake) are a good training format, and single cards are the real test format. | CONFIRMED (1) for the method; (2) found no significant extra gain from simultaneous display (g 0.44 vs 0.29, n.s.) | "the task facilitated perceptual comparison" |

## Plan changes (what the training page will do)
- Mixed deck, kinds shuffled, one card straight after another (5, 6, 7).
- Answer, then at once a short reveal: the kind, and the dip marked on the plot with one clue line (2, 9).
- Each card shows the dip with a wide stretch of light around it (3).
- Training stars never overlap the scored T174 deck or any fenced star (4).
- Many different stars, each seen more than once across rounds (8).
- Some rounds as side by side pairs ("which one is the planet?") before single cards (10).
- Wide variety in each kind, not stacked with the hardest cases (5, 6; Sowden 2000 via note in summary).
