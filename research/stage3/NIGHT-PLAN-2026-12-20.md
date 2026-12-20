# Night plan, 20 Dec 2026 (written 2:25 am; Ahmed: cap 85% Claude, Codex up to 25% weekly, "next 7 to 8 hours should be game changer")

## Standing rule for this night and after (Ahmed, 20 Dec 2026, 2:24 am, for Claude, Codex and Donnie)
- **No clock timings.** Tasks start when the step before them is done and finish when they are done; no "start at 3:15" or "stop at 5:00" for any AI. Times in this file are rough estimates only.
- **Never sit idle.** When everything you can do is done and you only wait on something (a run, another AI, Ahmed), do other useful work, your choice, for example:
  - hunt for bugs in Petrova (read the path a planet's light takes, write a script that could contradict the code);
  - try to raise P (a measured change on the T156 bench, more plants caught without more upside-down alarms);
  - research an important open question for the project (primary sources, full papers, labels).
  Say what you chose and log it.

## Claude
1. Write Donnie task 066 (A then B then C below); tell Ahmed "Donnie task 066 is ready: tell Donnie start". Set a 45-minute check (Donnie outbox, Codex logs, running jobs) and test that a wake fires. Read my 5-hour meter after every task; within about 10% of it, schedule a one-shot wake at reset plus 3 minutes.
2. Build Petrova 1.6 = 1.5 + L22 (deep-dip period second-eclipse test) + L11 (hunt-wide shared-time flag, automatic after a hunt) + FIX 144 (report crash with no SPOC). Copy of the pinned folder; 1.5 untouched. Known-answer tests (3 second-eclipse stars caught, a known planet kept, Sector 34 window flagged) and one mutation shown failing.
3. Brief Codex: C1, C2, C3 (below).
4. While Codex benches: re-score Census 2 batches 101 to 152 with the 1.6 rules (post-search rules, no new search).
5. Bench verdict decides the hunt engine for batches 153 to 170 (only ever run on Petrova 1.3, about 900 stars, about 2.5 h): 0 top-tier plants lost, or 1 to 2 lost with real alarms clearly down: 1.6. More than 2: 1.5, losses shown to Ahmed.
6. Every new tier-1 lead to a firm answer (lead_pix, star_deep, ADS API, Harvard VizieR; SIMBAD when back). Every false alarm mined for Petrova: register, test, adopt or reject with numbers.
7. Audit each Donnie report as it lands (outbox listed myself). Morning report (plain verdict first), recap, book publish, RESUME.

## Codex (5% used, stop at 25% weekly)
- C1: full T156 bench on 1.6, P computed exactly like the 48.4, second-key review of the 1.6 diff.
- C2: pixel-level injection bench for the pixel check (L21 / T207): plants live only in light curves, so today the pixel check would call every plant "not in pixels"; build injection into TESScut cutouts, then harm rate and real vs upside-down.
- C3: why L22 drops 5 lower-tier plants (trials 1181, 1753, 1277, 1583, 1996).
- Idle rule above applies.

## Donnie, task 066 (about 7 to 8 hours of ACTIVE work; active time logged separately from waits and machine time; does not stop until all three are done)
- A: Census 3 star list: EVERY eligible star, ranked (detached EBs most likely to host circumbinary planets: period, brightness, TESS sectors), from Gaia DR3 EB, TESS EB catalogues, TGV quadruples, minus the stars already searched; download size estimate; check known CBP hosts rank high.
- B: a better binary clock: how professional CBP searches handle long periods, eccentric orbits (second eclipse not at phase 0.5) and eclipse timing changes; design and test a period and eclipse module on our worst stars (the 7 of 21 own-eclipse leads of 19 Dec).
- C: Petrova on every known circumbinary planet with TESS light, positive controls only, never training data.
- Downloads up to 50 GB, into E:\second-sun-data\donnie\066\ (layout below), every one logged.
- Idle rule above applies.

## Drive E: (Seagate 4 TB, NTFS, checked healthy and empty 2:45 am)
One top folder only, `E:\second-sun-data\`, nothing loose at the top of E:.
```
E:\second-sun-data\
  README.md                 what lives here and the rules below
  catalogues\               shared star catalogues, one subfolder each (gaia-dr3-eb\, tess-eb-prsa2022\, tgv-kostov\ ...), downloaded once, used by everyone
  census3\
    lc\                     Census 3 light curves, one subfolder per batch (only after the ranked list and Ahmed's go)
  donnie\066\               Donnie's own downloads for task 066 (lc-known-cbp\, lc-clock-tests\)
  codex\c2-pixel-bench\     TESScut cutouts for the pixel injection bench (if Codex's sandbox can write to E:, else its astra data folder)
```
Rules: one folder per job; each job folder has a 3-line README (what, from where, date, size); temporary files never go on E: (scratchpad only); every download is a row in research/downloads.csv with its E: path; a shared catalogue is downloaded once into catalogues\ and reused, never copied per job.
What stays on D: (not moved tonight, so no path breaks): the repo, .venv, all existing data\ folders, and every lead list, event table and readout (real events stay in D:\second-sun\data\). E: holds raw downloaded data only.
The drive label reads `Seagate_4TB` (underscore); fine as is.

## Status
Ahmed said go at 2:47 am. Wake test fired at 2:55 am (one-shot wake works). The 2:54 am test stop was Ahmed changing the effort level, not the wake..
