# RS-047: is ChatGPT's "recent TESS search methods" report right, and does it change our plan? (Claude Opus 5.5 high, 30 Nov 2026, 2:05 am)

**Question (decision it feeds):** should anything in Ahmed's ChatGPT report (30 Nov, kept in his Downloads folder, not in the repo) change what comes after D1? The cap was not written down before starting (a miss of the blueprint rule). What was used: own files, two page-reading helpers, six arXiv papers.
Method: its project claims against our own files; its paper claims against arXiv abstract and HTML pages. Claude then searched the NEMESIS II and RAVEN full text for the passages that mattered. Helper readings marked "summary" were not read word for word. No files saved.

**Plain line: a careful, mostly correct report with nothing that beats the plan. D1 first stays right. Its main target, a check for fake dips that have no upside-down twin, is our known bottleneck. One idea is worth filing in a changed form: a pixel test on the HELD dips, not only on final leads.**

## Project claims
| Claim | Verdict |
|---|---|
| P 48.11%, alarms 174 real and 79 upside-down, T156 R 34.21% | match our Tree |
| NEMESIS II is newer than our 18 Nov literature pass | WRONG. It was submitted 16 Nov and is in our 18 Nov notes (`rs039/NOTES-RAW.md` line 23), but only from a search summary. Its details are new to us. |
| RAVEN (it does not claim this is new) | not found in our research notes before today |
| D1 had 98 completed phases and one remaining | OUR ERROR, copied. There are 101 planned tasks: 90 were done and 11 left. The other 8 markers are from earlier checks. Left: D1 on T156_new (6 generate, 2 score), summary, verify, report. |
| 96 of 5,192 matched stars have 2-minute light from sector 27 | OUR ERROR, copied: 96 of **5,150** (1.9%). See the RS-046 correction. |
| Witness coincidence covers little of the excess | RIGHT (W0: 2%) |

## Paper claims
| Paper | Verdict |
|---|---|
| NEMESIS II ([2611.21758](https://arxiv.org/html/2611.21758v1)) | 558 detections, 525 signals, 329 expected false alarms, all but 14 of them among the 408 below MES 8: CONFIRMED (abstract). Full text IS available; ChatGPT says it could not open it. CONFIRMED in it: 37 of 6,248 scrambled detections escape the tests; reliability 0.818 overall but about 0.23 below MES 8; vetting completeness 0.835. So a check that rejects 99.4% of false alarms can still leave a list that is mostly false at low signal. How the orbits are swapped: helper summary only, LIKELY. |
| RAVEN ([2603.22597](https://arxiv.org/html/2603.22597v1), method [2509.17645](https://arxiv.org/abs/2509.17645)) | CONFIRMED (section 4.4): "a few" strong single dips scored 0.9 or more with wrong periods and were later discarded by further checks. The "four" are the newly identified ones in its Table 3, not all of them. The lower sensitivity in crowded fields, and signal strength affecting the positional result: CONFIRMED (5.4.4). |
| Oddo ([2610.22625](https://arxiv.org/html/2610.22625v1)) | 33.0% and 40.2% limits, and the disabled tests: CONFIRMED by the helper's verbatim reading. Over 1 million injections, about 60%, redraws, no pixel vetting: helper summary, LIKELY. |
| Davies ([2604.09435](https://arxiv.org/html/2604.09435)) | 512 binaries, 1 candidate, 49 cells of 1,000, 3,191 inverted events in 3,808 light curves, inversion flips trends: CONFIRMED by the helper's verbatim reading. 945, then 28 transit plus 520 ambiguous (548 is their sum), and the detrending flag: helper summary, LIKELY. arXiv says accepted by MNRAS; no journal reference was seen. |
| LEO-Vetter ([2509.10619](https://arxiv.org/html/2509.10619)) | 91% and 97%, at least 3 transits: CONFIRMED by the helper's verbatim reading. Best at SNR over 12 and 5 or more transits: helper summary, LIKELY. |

## Its four proposals
1. **Finish D1:** agreed and already planned; restarted 2:02 am.
2. **Dip-only control:** the right target (P75-REESTIMATE), and the report does not claim to solve it. Matched ordinary stars are close to W0: 1,000 bystander stars, where cross-star pile-ups caught 2% of the excess and the excess is per star. W0 tested coincidence, not whether matched stars predict each target's RATE, so that exact version is NOT TESTED. It may also miss eclipse leftovers, which ordinary stars do not have. Its warning about scrambling agrees with our 14 Nov reasoning (RS-024, T101 dropped).
3. **Pixel location pilot:** the useful one, filed as T167 in a changed form. The report keeps it for final leads (close to our parked T47). The held dips need new evidence more (RS-040 S0: "pixel or centroid"). RS-032 found that the light-curve centroids do NOT separate released real events, LIKELY artefacts, from planted planets near dumps. Real pixel files may not either.
4. **End-to-end Census test:** right, and needed before a Census search of a new kind of light. T156 and the planet bench already inject before the mask; full-frame light for the Gaia pool is new ground (T152).

Its "three arm, raw flux end to end comparison" headline is mostly our current bench: injection into raw light before the mask, plus real and upside-down background. The new part would be a working dip-only control, which we do not have (NOT TESTED). Its loss table by stage, duration, binary period and light source is a good reporting habit.

## Plan change
T167 filed (nothing started). No change to D1, D2 or the order of work. Still NOT TESTED: whether any pixel measure separates held fake dips from planets.
