# Versions

A version number says which exact rules or pages a result, a score or a progress mark belongs to. A baseline is the frozen copy we compare later versions against. Only things whose results or your progress depend on them have one.

| Thing | Version now | Baseline (frozen reference) | Why it has one |
|---|---|---|---|
| Petrova, the search (called Vesper until 11 Nov 2026) | 1.8.0 | Vesper 0.8.1 stays as the old reference; 0.7.1 for the study; 0.8.0 on the sealed G2 stars (scored 30 Oct) | every result depends on its exact rules |
| The G2 test (lists, rules, scorecard) | rules 1.1, scorecard 1.0 | the lock of 29 Oct | the rules were written before the results |
| The book | 3.19.2 | 2.12.0, kept whole at /v2/ | it changes often and you read it daily |
| Learning (Twinlight) | 1.2 (lessons 1.1 to 2.2) | the old track 1.11, kept at /v2/ | a lesson marked read means what the lesson contained that day |
| Eyes mode | 1.3 | 1.3 | scores are compared over time |

Version numbers follow one rule: the first number changes when the old and new results or pages are no longer directly comparable, the second when something is added, the third for fixes that change no result.

## Petrova (called Vesper until 11 Nov 2026)

Earlier names: Stage 2 and "v1 to v7". The full record, with fingerprints of each frozen version, is `research/stage3/VESPER-VERSIONS.md` in the project folder.

| Version | Date | What changed |
|---|---|---|
| 0.0.0 | 23 Oct | Trial search on 50 stars: boxes 3 to 15 hours, upside-down control, the first checks |
| 0.1 to 0.2 | 27 to 28 Oct | Tiers; checks for overlap with eclipses and for many repeated dips |
| 0.3.0 | 27 Oct | Check for a step in the baseline |
| 0.4.0 | 28 Oct | Check for the slow ramp after data resumes; check for a stronger event of the other kind |
| 0.5.0 | 28 Oct | The 20 hour box |
| 0.6.0 | 28 Oct | The raw-light (SAP) twin is searched too |
| 0.7.0 | 28 Oct | One shared-moment check for both kinds replaces the old burst check; raw-light dips must show in the cleaned light |
| 0.7.1 | 29 Oct | A switch between the two star lists, no rule changed. **Baseline of the improvement study** |
| 0.8.0 | 30 Oct | The orbit-locked check. Frozen (fingerprint 5f73692944aa) and used for the one-time search of the sealed G2 stars. Result: no excess of real dips over noise |
| 0.8.1 | 3 Nov | The same rules, now able to read the third star list (G3). Frozen (fingerprint e7886a71a61f). Proved to give exactly the same events as before on three samples of 300 test star-sectors each. Used once, for the G3 search (4 Nov) |
| 1.0.0 | 11 Nov | The eclipse mask changed: eclipses are hidden from a catalogue of binary periods, start times and widths instead of from the data, so planet dips in slow binaries are no longer deleted (audit finding F-01); dips that repeat at the same binary phase inside one sector are masked; an event check across sectors flags (never deletes) repeats. Renamed from Vesper at the freeze. Frozen (fingerprint bcd29c7aabb0). With the new switch off it gives exactly the old events (three samples of 300 test star-sectors, 300 of 300 each). Used for Re-search 1 |
| 1.1 to 1.5 | 16 Nov to 18 Dec | The Census versions: smarter eclipse masks, the repeat test on the binary's clock, the period measured from the light, a second-period search, the size check, the known-planet and quality fixes. Each one passed the planted-planet bench before use |
| 1.6.0 | 20 Dec | Two new checks for the star's own eclipses and for spacecraft moments: the deepest dips of the star give its binary period, and a dip that sits where the binary's own eclipse falls on other orbits is demoted; after the hunt, a dip shared in time with three or more other stars on the same camera is flagged. Plus three fixes (a crash in a report step, a much faster period search that gives the same answers, and the passing period now wins). Bench: 886 planted planets found and 519 at top tier, exactly as 1.5. Frozen and used for the last 18 Census 2 batches |
| 1.7.0 | 20 Dec | A second check for the star's own eclipses that needs no binary period: a dip that sits the same time before or after a deep eclipse on two or more orbits is demoted. The repeat test now keeps the strongest passing period. Five fixes: honest error bars when windows cover the light unevenly, deep-dip times kept when the period solver fails, error bars that allow for slow wobbles in the light, the hunt step reads the right version's runs, and the deep-dip light uses one product per sector and never smooths across a gap (that made fake dips). Bench: 886 planted planets found, as 1.6; 2 dropped from top tier, 0 gained (Ahmed accepted up to 3). On Census 2 the two own-eclipse checks remove 18 of 72 real false alarms and 0 of 52 upside-down ones. Frozen, replaced the same evening by 1.8 |
| 1.8.0 | 20 Dec | The fairness rule for "a stronger dip nearby" (adopted 14 Nov) now runs in the search itself: until today it lived only in the test bench, so the hunts used the older one-sided rule. Now a dip counts as outshone only by a stronger dip of either kind within 6.85 days, and never by one already rejected as the star's own eclipse. Bench: identical to 1.7 (886 found, 519 top tier, nothing moved), because the bench already used this rule. On Census 2 it adds 2 real and 2 upside-down events at top tier: even, as a fairness fix should be. Frozen for Census 3 |

Tested in the study and not taken: wider smoothing windows, a looser step test, retrained check weights, a waiver for strong dips, and dropping the 3 hour box. None gave more real dips without more false alarms than our budget allows.

## The G2 test

| Part | Version | Date | Note |
|---|---|---|---|
| Star lists | G1: 549 stars. G2: 895 stars, 301 development and 594 sealed | 20 Oct, 29 Oct | Hash-locked lists |
| Preregistration | 1.0 | 29 Oct | Locked by Ahmed before any G2 search |
| Preregistration | 1.1 | 30 Oct | Amendment 1: the sealed download is approved, the sealed search is also the Vesper benchmark |
| Scorecard | 1.0 | 30 Oct | Eight lines with pass marks written before the sealed run |
| Data downloaded | G2 development: 29 Oct. G2 sealed: 30 Oct (594 stars, 17,383 files) | | The same star can have different files later |
| Software | Python 3.12.10 and the library versions recorded on 30 Oct | 30 Oct | File `research/stage3/ENVIRONMENT-BASELINE-2026-10-30.txt` |

## The book

The numbers before 2.4.0 were worked out afterwards from the project history, on 30 Oct.

| Version | Date | What a reader notices |
|---|---|---|
| 1.0.0 | 20 Oct | The first complete book: 15 chapters, labs, learning track, glossary |
| 1.1.0 | 21 Oct | The mission readiness bar and one label vocabulary |
| 2.0.0 | 23 Oct | New navigation: the sky map on the home page, three tabs, one chapter layout |
| 2.1.0 | 23 to 24 Oct | Eyes mode, its cloud backup, the hard test, measured feedback |
| 2.2.0 | 27 Oct | One learning path; new type and the chapter rail on large screens |
| 2.3.0 | 28 Oct | The first real search page; new sections in chapters 7 to 10 |
| 2.4.0 | 30 Oct | The Search window with live counts and pictures; additions to chapters 9, 10 and 14; this page |
| 2.5.0 | 30 Oct | The Search window opens with "What the search found": a plain verdict, a funnel and lead cards; the sealed search result |
| 2.6.0 | 31 Oct | A field note on the research after the sealed search; the Read, Hunt and Reference tabs stay visible when you scroll on a PC |
| 2.6.1 | 2 Nov | A refresh now brings the newest book when you are online (it used to keep showing the old copy until you tapped Reload); offline reading works as before |
| 2.7.0 | 2 Nov | A new page, Rehearsal: the real-candidate layout (three panels, six answers, lock then truth) with fake planets hidden in real light, eight sessions of 20 and a written pass line; the Eyes page points to it |
| 2.8.0 | 2 Nov | A field note for 2 Nov; a fifth row in the first lesson of chapter 15 (a baseline made under different conditions); a fourth check after level 6 in the learning track (track 1.4); the field notes index now lists 31 Oct |
| 2.8.1 | 2 Nov | Fixes: the header keeps the site name while you scroll; the Search window no longer piles up refresh timers or shows blank after a revisit, and refreshes every 90 s instead of 60 |
| 2.8.2 | 2 Nov | The "Updated. Reload" line can be dismissed and no longer covers the last text |
| 2.8.3 | 2 Nov | The six cells of the home-page status panel now show where the project stands (sealed search done, G3 listed, Vesper 0.8.0, your eye test) |
| 2.8.4 | 3 Nov | Fix: no readable text is smaller than 14 px on the phone (labels, table headings, chips, captions, footer and search results were 12 to 13 px); Vesper 0.8.1 added to the table |
| 2.9.0 | 3 Nov | A field note for 3 Nov; a sentence on the refused freeze in chapter 8; a fifth check after level 6 in the learning track (track 1.5) |
| 2.9.1 | 3 Nov | The home-page status panel shows Vesper 0.8.1 and that the G3 search waits for your word |
| 2.9.2 | 3 Nov | Uncertainty audit: ten facts-page claims confirmed against the sources (85 verified, 12 likely, 1 unverified), the momentum-dump interval corrected from "every 2 to 6 days" to 2 to 8 days in most sectors, and a pointer on the eclipse-length line of the 3 Nov field note |
| 2.9.3 | 3 Nov | A section in the 3 Nov field note on what a public amateur planet-candidate package teaches us (six practices, none built yet); a sixth check after level 6 in the learning track (track 1.6) |
| 2.9.4 | 3 Nov | The home-page two-minute recap brought up to date (it was from 28 Oct) and a short section in the 3 Nov field note on what the learning-track problems taught us; the recap is now refreshed at the end of each day |
| 2.9.5 | 4 Nov | The Search window can show a campaign that is prepared and not started (G3), a counts-only blind mode with no pictures or star list, and a link to the finished G2 sealed run; wording fixed: the page lists eight safety checks, not nine, and says the rows are first-listed-flag counts; one more check in level 5 (track 1.7) |

## Learning track

| Version | Date | Change |
|---|---|---|
| 1.0 | 20 Oct | Levels 0 to 6 |
| 1.1 | 27 Oct | One path through the levels; chapter 3 moved into level 0; a last step after level 6 |
| 1.2 | 28 Oct | Checks added for the first real search |
| 1.3 | 30 Oct | Two checks in level 5 and three in level 6 |
| 1.4 | 2 Nov | One check after level 6: a baseline must be made under the same conditions as what it is compared with |
| 1.5 | 3 Nov | One more check after level 6: what to do when a freeze refuses |
| 1.6 | 3 Nov | One more check after level 6: what makes a later test of a post hoc candidate fair |
| 1.11 | 11 Nov | One more check after level 6: how to test new stars against a measured imbalance, and say how big an excess the test could see |

From now on, when a level is marked done, the track version is written next to the date.

## Eyes mode

| Version | Date | Change |
|---|---|---|
| 1.0 | 23 Oct | Answers saved at once, the truth banner, the official test |
| 1.1 | 24 Oct | The hard test with its own pass line |
| 1.2 | 24 Oct | Measured three-line feedback, the twin drill |
| 1.3 | 27 Oct | Calibrated results screen, layout for large screens |

Each saved round carries a date, the name of its deck and a data-format number, so the version a round used can be read from its date.

The rehearsal (step three of the ladder, 2 Nov 2026) is a separate page with its own deck, named rehearsal-v1; its rounds carry that name and are counted apart from the Eyes rounds above.
| 2.9.11 | 4 Nov | Correction: the G3 download's 21 hours were about 20 hours of unnoticed stall and about an hour and a quarter of work (field note, check 11); the TESS camera fact verified from the mission paper |
| 2.9.12 | 4 Nov | Dip-shape test added to the field note (a physical shape lowers kept share by about 3 points; claim F-098) and the source note on F-017 |
| 2.9.13 | 4 Nov | Claims F-030 and F-042 verified against the opened abstracts (F-042 narrowed to what the abstract says); recap mentions the dip-shape result |
| 2.9.14 | 6 Nov | Geometry numbers corrected after an independent audit (tilt rule and per-star widths withdrawn, new rule, re-run); evening addition to the 4 Nov field note; claim F-095 and check 10 reworded; recap |
| 2.9.15 | 6 Nov | Range fixed in the 4 Nov field note (four searches: 4% to 23% chance of finding none); claims F-002, F-017, F-051 and F-096 verified from opened papers and saved outputs; browser test prints the worst margin note when it fails; recap |
| 2.10.0 | 10 Nov | New field note (the eclipse mask was deleting planets and our tests could not see it); correction banners on Chapters 8 and 9, Labs 6 and 9, three field notes and the learning track; claims F-015, F-029, F-048, F-088 and F-089 moved to LIKELY as upper limits; two sentences in Chapter 9 rewritten; home recap refreshed |
| 2.11.0 | 11 Nov | Learning screens, first quick wins: a Back button in the header on phones and in the installed app; the learning page opens with where you are (the lesson, where you stopped, lessons read and time left) and a state word for every level; the evidence tags no longer sit in the reading text (the same claims are listed folded at the end of each chapter). Tested at phone width in the preview pane only, not yet on your phone |
| 2.11.1 | 11 Nov | Vesper is now called Petrova (version 1.0.0, frozen 11 Nov); versions page and home status panel updated; the Search window shows the prepared Re-search 1 card |
| 2.11.2 | 11 Nov | New field note (Re-search 1: the hidden light searched again, nothing found, how to read a null); the Search window note and the home recap updated; a seventh check after level 6 in the learning track (track 1.11) |
| 2.11.3 | 13 Nov | Fixes: Vesper 0.8.1 is marked as used once, for the G3 search; the 11 Nov field note now gives the corrected G2 power (3.3 to 3.7) |
| 2.11.4 | 14 Nov | Fix: the 24 Oct field note now gives the Eyes test counts as they are (16 feedback checks, 18 mutations; it said 14 and 14) |
| 2.11.5 | 14 Nov | Home recap: the planet-level test (0.48 of planets reach the top list, just under the 0.50 bar) and the two real known planets |
| 2.11.7 | 14 Nov | Evening recap: the eclipse-mask result and the next step (own eclipse times, Fable on Monday) |
| 2.11.8 | 14 Nov | Night recap: known spacecraft events plus the dump-shape rule bring the planet score to 0.4998 with no extra upside-down alarms |
| 3.19.1 | 20 Dec | Petrova 1.6 on the versions page (frozen; bench equal to 1.5); recap: Census 2 finished on 1.6, no planet; 1.7 bench running. |
| 3.19.2 | 20 Dec | Petrova 1.7 and 1.8 on the versions page (1.7: bench 2 top-tier plants lost, 0 gained; 1.8: the fairness rule now in the search, bench unchanged); recap: Census 3 on 1.8 waits for the go. |
| 3.19.0 | 17 Dec | New Unit 7, Judging a dip: dips the spacecraft makes, dips the binary makes, too deep and too early, and a practice of 30 real closed dips with a score kept on your phone. |
| 3.18.5 | 16 Dec | Recap: Census 2 batches 101 to 142, all 29 lead stars checked, no planet; one fix adopted, three rejected with numbers. |
| 3.18.4 | 14 Dec | Recap: hunt mode, Census batches 1, 3 and 4 found nothing. New learning problem: a short dip measured with a 3 h box keeps 71% of its depth (Kepler-47 d: five of six transits under 3 h). |
| 3.18.3 | 14 Dec | Field note night section: a real planet's dip flagged because the filter assumes every second eclipse is halfway round (194 of 537 binaries affected); the fix adds no alarms. Two new learning problems (noise falls with brightness; distance to an eccentric second eclipse). |
| 3.18.2 | 14 Dec | Field note: five fresh binaries searched for the first time (found nothing; the one dip came from a neighbour 87 arcseconds away), the second clock test passed 28 of 28, and the shared-dip flag failed its ordinary-moment test. Two new learning problems (pixels off target; a rate needs its ordinary-moment twin). |
| 3.18.1 | 14 Dec | Field note: the clock passed a fair test (29 of 30), the two-dip idea gave a clean no, and an evening section on a loader bug that hid 2,482 sectors. New learning problem on the silent 30-minute skip (unit 5, lesson 2). |
| 3.18.0 | 14 Dec | New field note: the eclipses that came early (no planet, about 7 third stars, how main and second eclipses tell a third body from fakes). New learning problem on third-star timing (unit 4, lesson 1). Tree recap updated. |
| 3.17.1 | 10 Dec | The Search window is prepared for the G1 hunt (Petrova 1.0.0 on the 549 Kepler-field stars, blind, counts only); Re-search 1 kept as a finished card. Tree recap updated. |
| 3.17.0 | 4 Dec | New: a "Live now" box on the Tree home names what is running, by nickname. New: 32 training cards for the blind review, with the answer shown after each card (none of their stars is in the scored test). Small text in the Live now box made larger. Publishing is faster: heavy browser tests run only for the parts that changed. |
| 3.16.1 | 2 Dec | Field note for 2 December: the practice result and why the page was frozen. The Tree recap is up to date. |
| 3.16.0 | 2 Dec | The blind test is open: 120 items in 6 sittings of 20, with no answers shown. The page code was frozen after practice. Practice moved to its own page, where you can still see its answers. |
| 3.15.0 | 1 Dec | New page: Blind review. It starts with 20 practice items, and you see what they were only after all 20 are locked. The blind test of 120 items comes after practice. |
| 3.14.7 | 1 Dec | The 1 December field note now covers the test against mono-cbp (it doesn't count, and why), how many dips Petrova holds back, and the four old leads (no planet candidates). New example and problem in "Light from two stars". The Tree recap is up to date. |
| 3.14.6 | 1 Dec | New 1 December field note: what limits our faint stars. Better light would not remove most of the noise, which probably comes from the stars, so our own Eleanor is on hold. The Tree recap is up to date. |
| 3.14.5 | 30 Nov | The 30 November field note has the new plan (to 28 December) and its first clue: on brighter stars, Petrova most often sees a missed planet but does not trust it; on fainter stars, most missed planets do not reach our limit. The Tree recap is up to date. |
| 3.14.4 | 30 Nov | The 30 November field note now has D2's result: it caught more planets but failed one of its seven rules by 0.01 points, so Petrova has not changed. It also says why the stopped light-from-pixels test measured dips too deep, that Codex reviewed D2's fix, and that all 495 possible Census stars are 5 to 7 day pairs. The Tree recap is up to date. |
| 3.14.3 | 30 Nov | Updates to the 30 November field note: the pixel test could judge too few items, so it counts as a fail; turning off two checks that hold repeating dips is not worth its price; the cause of D2's first stop is confirmed; the light-from-pixels idea stopped before any real star; and the near-miss with the pixel test's answer key. The Tree recap and the book's old status lines are up to date. |
| 3.14.2 | 30 Nov | More corrections to lessons 4.3, 5.1 and 6.1: the two sector 46 eclipses are both the shallower kind, 19.66 days apart, and the old mask also removed 864 good measurements. 5.1's noise numbers, plot and the 14% smoothing effect, 6.1's table (now 16 places) and its practice answer (2,400 ppm) follow the corrected run. In 6.1, a 13-hour dip of 1,000 ppm keeps 73% of its depth with a 2-day window (the 3.14.1 row says 72%). The 30 November field note now has the night's results: D1 failed, better linear filters stopped, D2 restarted, and the pixel test prepared. |
| 3.14.1 | 30 Nov | Corrections to lessons 4.3, 4.4, 4.5, 5.1, 5.3, 5.4 and 6.1 (FIX 105). Our own tests replaced two wrong explanations: short eclipse lengths (4.3) come mainly from the shape of two round discs, not limb darkening, and part of the quieter long averages (5.1) comes from our own smoothing. Lesson 6.1 now shows that small dips lose much more than a deep eclipse: with a 2-day window, a 13-hour dip of 1,000 ppm keeps 72% of its depth, not 100%. Lesson 4.5 now gives the 10% rate with its conditions, and its plot stops at 0.7, the end of the published rule's stated range. The 3.12.0, 3.13.0 and 3.14.0 rows describe what was first published or built; where they disagree, this row is right. Field note for 30 November. |
| 3.14.0 | 24 Nov | Twinlight Unit 6 opens: lesson 6.1 Smoothing out slow changes (a running median eats a 13-hour eclipse: 17% kept with a 6-hour window, 100% with 2 days, measured on our star). Lesson 5.2 notes that in sector 46 the deeper eclipse fell inside the data-sending hole. |
| 3.13.0 | 24 Nov | (Never published: its checks stopped it on two lesson defects, a plot too sparse to read by touch and a too-loose answer tolerance, both fixed in 3.14.0.) Twinlight Unit 5 complete: lesson 5.1 Telescopes: collecting light (our star's photons and measured noise, about 1.4 times the photon limit from 2 minutes to 2 hours), 5.2 How TESS watches the sky , 5.3 From pixels to light curves (the aperture, background and two corrections read from our own file, checked to 0.001%) and 5.4 What goes wrong (the quality flags of one real sector: 14.5% flagged, scattered light twelve times the usual sky) (one real sector with its data-sending hole; cameras, cadences and hemispheres from our own files). Unit 4 complete: lesson 4.5 The stability limit, and why they are rare (the closest safe orbit around two stars, drawn from Holman and Wiegert 1999 and checked against Kostov et al. 2021: our planet sits 1.34 times outside it; none found around pairs faster than 7 days; about 10% around slower ones). Also fixes from the outside check of lessons 3.4 to 4.4 (FIX 104): answers typed as fractions (1/2) are now accepted; four lessons say more exactly what their numbers assume (TESS sees red light only; a planet treated as a point; when a long eclipse means slow stars; eclipse timing can also weigh a planet). |
| 3.12.0 | 24 Nov | Twinlight lesson 4.3 Measuring stars from their eclipses: both eclipses of our two-sun pair, hour by hour, give the same minimum size (2.35 Sun radii), which shows the orbit is almost exactly edge-on (checked against Kostov et al. 2021: 2.70 Sun radii, 89.42 degrees). Field note 24 Nov: every public eclipsing-binary list merged. |
| 3.11.0 | 23 Nov | Twinlight Unit 4 opens: lesson 4.1 Eclipsing binaries, on our published two-sun system folded over four sectors (two eclipses 43.5% and 35.8% deep, the second 11.88 days after the first because the orbit is stretched; checked against Kostov et al. 2021); lesson 4.2 How two stars orbit each other (the distance between the stars through one orbit, 0.106 to 0.278 AU, with the orbit direction read from our own eclipse lengths); lesson 4.4 Planets around two suns (why the two sector-21 dips differ in length, and why our search judges single dips); field note 23 Nov. Before release, the five teaching errors an outside check found in 4.1, 4.2 and 4.4 were corrected (FIX 103). |
| 3.10.0 | 23 Nov | Twinlight lesson 3.4 Doppler, with 354 real Lick speed measurements of 51 Pegasi (period, swing and planet mass checked against the published orbit). Touching a plot whose axis does not start at zero (spectra) now reads the point under your finger (FIX 102); a new browser check guards it |
| 3.9.1 | 22 Nov | Field note 22 Nov, second part: the notch's 18 Nov gain corrected (2.9, not 7.7), three more noes, new estimate 51 to 55 |
| 3.9.0 | 22 Nov | New field note: back to work; one learned score for held-back planets does not help (+0.5 real, +3.4 upside-down); D1 and a window test running. Recap updated |
| 3.8.2 | 18 Nov | Recap: the notch test is done and does not pass (T156 fell from 34 to 32; fresh planets +2.1; fewer false alarms); the 18 Nov field note gains a third part |
| 3.8.1 | 18 Nov | Restart: Tree "Now" line says Second Sun restarted with P as the only focus; the 18 Nov field note gains a second part (the tool is not at its limit; the fair notch score; bystander stars as a second false-alarm meter) |
| 3.8.0 | 18 Nov | Second Sun on hold: new field note "Second Sun pauses" with the null so far (three hunts, no excess, what the silence means); Tree "Now" line says the project is paused and preserved |
| 3.7.1 | 17 Nov | Tree "Now" line: Fable's leftover jobs done (X5, X11 by Opus; X9 orbit search by Codex adds 0 planets); the new-real-alarm rule sinks Fable's candidate; best safe change C3 is +1.6 on fresh planets, under the +2.0 bar |
| 3.7.0 | 17 Nov | Unit 3 grows: lesson 3.2 "Hot things glow" (blackbody glow, Wien's law, why red dwarfs peak inside TESS's band, two glow plots drawn from Planck's law) and lesson 3.3 "Fingerprints" (the electron ladder, hydrogen's Balmer lines predicted by a formula and matched to a real star's spectrum within 0.05 nm) |
| 3.6.1 | 16 Nov | Tree "Now" line: Fable's big run done (Petrova 1.1 candidate +3.9 points confirmed on fresh planets), Codex 025 merged, 026 running |
| 3.6.0 | 15 Nov | Unit 3 opens: lesson 3.1 "What light is": waves, wavelength and frequency (c = lambda f), the spectrum from radio to gamma rays, and the real TESS response curve (which colours TESS's camera counts, best near 720 nm, blind below about 580 nm), with why TESS was built to see red |
| 3.5.2 | 15 Nov | Lessons 2.3 to 2.5 corrected after Codex's independent fact-check (all 23 answers were right): Kepler's constant is 1.00004 in years, AU and Suns, not exactly 1; no claim that the stars kept one beat for 3 billion years; the dilution rule now says what it assumes; the 8% gap is called unexplained, with possible causes; arcsecond and SI explained; one hint value fixed. Three more Tree fixes from Codex's audit: phone links open the right branch, the phone sheet closes with a swipe down again, and the Claims chips have a full 44 px tap area |
| 3.5.1 | 15 Nov | Two fixes from Codex's audit: opening the old Book 2 no longer wipes Book 3's offline copy, and on a PC the Tree's side panel and its Close button now always stay on screen below the header. Lesson plots can now also show graphs that are not light curves |
| 3.5.0 | 15 Nov | Twinlight grows into a real course: 47 lessons planned in 11 units (Units 1 to 7 for the big exam, 8 to 11 on the Sun, stars, black holes, galaxies, the Big Bang and life). Three new lessons: 2.3 why stars differ (size, heat and light), 2.4 light from two stars at once (dilution), 2.5 gravity from scratch (Kepler's law worked out from Newton). New in lessons: a short 'Think it through' set before the worked example |
| 3.4.0 | 15 Nov | The Tree rebuilt to the design Ahmed chose: a golden vine up the middle, the four branches as cards on both sides, a side panel (PC) or a sheet from the bottom (phone) for each branch, no zoom or pan, and the Journey in one column. Light mode is a soft sky blue with white cards. The old Book 2 labs now live only in the frozen Book 2. Pages load faster: the Eyes, rehearsal and Search window code (about 200 KB) now loads only on those pages |
| 3.3.0 | 15 Nov | Fixes from the full bug audit (32 found): the phone menu works on every page; the light-mode header is readable; the Tree's toolbar scrolls away instead of covering the cards; the tour holds the page still and its ring stays on target; minus answers can be typed on an iPhone; notes save; answers with units and commas are read correctly; sheets keep focus and hold the page; Back and Forward reopen cards; labels fit their boxes; small text is readable in both themes; a page-not-found page with links home; no opening logo for readers who ask for less motion. Every publish now runs reader checks in Chrome and Safari's engine first |
| 3.2.1 | 15 Nov | Lessons 1.4, 2.1 and 2.2 corrected after Codex's second fact-check (one point of this planet would already stand out; the 10-hour estimate uses the smaller star it crosses; the short dip may come from an off-centre path as well as the moving star; faster points do not cut photon noise; radii, not widths; softer V-shape and flat-bottom wording); the Tree opens at a readable size on PC (FIX 98) |
| 3.2.0 | 15 Nov | Lessons 2.1 (orbits and periods, Kepler's third law) and 2.2 (how long a dip lasts); a four-step guided tour on the first open of the Tree (Show the tour again is on the Shelf); answer checker fix: a problem with an exact allowance no longer also accepts answers 2% off |
| 3.1.0 | 15 Nov | Lesson 1.4 (what a dip looks like, on the planet's real dips); lessons 1.1 to 1.3 corrected after Codex's independent fact-check (plain averages instead of medians in the plots, so the noise numbers are now 357 and 233 ppm; the pair's combined light; bell-shaped noise; the drift's size; claims that were too strong); phone fix for long formulas; Tree search box 44 px |
| 3.0.0 | 15 Nov | Book 3.0: the Tree is the home page (mission and journey views, built from the drop box); Twinlight, the new textbook app, with its first three lessons on real TESS light; night observatory look in blue, new logo and opening; the menu is Tree, Learning and the Shelf; Book 2 kept whole at /v2/ and old links redirect |
| 2.12.0 | 14 Nov | New field note (14 Nov: momentum dumps and the fairness check's blind spot), glossary word 'aperture loss', late-night recap |
| 2.11.6 | 14 Nov | Three wording fixes from the number audit: 32 (not 34) against 13 on 11 Nov; the 0.58 against 0.95 sizes on 10 Nov; the slow-binary sentence in the correction box (8 pages) |
| 2.9.10 | 4 Nov | Wording corrected after a tilt test (our nulls are consistent with Kepler's rate in most, not all, of the cases tried); two claims upgraded to verified (STANLEY, Planet Hunters PH1 b) |
| 2.9.9 | 4 Nov | Seven new facts on the claims page (target-list counts, the 10% occurrence rate, the transit-geometry formula, Gaia counts, the geometry probe, the fetch speed test, the pooled false-alarm rate), each with its label and source |
| 2.9.8 | 4 Nov | Field note 4 Nov extended (the transit-geometry probe: the null is consistent with Kepler's rate; fetching the light is cheaper than G3 suggested); recap refreshed; an eleventh check after level 5 and a longer tenth (track 1.10) |
| 2.9.7 | 4 Nov | Night addition to the 4 Nov field note (unlisted two-minute stars after sector 26, why 16% of reads were lost, the reach map is too generous); home recap refreshed; a tenth check after level 5 in the learning track (track 1.9) |
| 2.9.6 | 4 Nov | The G3 search is finished and scored (no excess of real dips over noise); new 4 Nov field note, home recap refreshed, Search window text for a finished counts-only campaign; a ninth check after level 5 in the learning track (track 1.8) |
