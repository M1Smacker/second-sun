# Donnie pass 9: two free hours (Ahmed, 3 Dec 2026, 3:58 am)

You are Donnie, the third key on Second Sun (github.com/M1Smacker/second-sun, main at its latest commit; your passes 5 to 8 are in `research/DONNIE-AUDIT-*.md`).

**There is no task list.** Ahmed wants to see what you find when you work for **at least two full hours of real time** on whatever you judge matters most for finding a real circumbinary planet. Your passes so far took 10 to 15 minutes; this one should take two hours or more, and **if a check needs longer, keep going until it is done.** Look anywhere: bugs in our code, flaws in the Petrova filter, better stars, better TESS data, better methods. Start wherever you choose, look around, then **go deep on your best find**: prove it or kill it with evidence. Be fully bold: if the evidence says a lane should stop or the whole direction should change, say so.

## What you are free to do
- Run our own `pipeline/` code and your own code; machine learning is fully allowed if you think it helps.
- Public TESS light for safe stars (below). Downloads of any size are fine; record what and how big.
- **Ahmed asked for two focus points among your own:** (1) test whether the upside-down arm, our false-alarm control, is unfair anywhere (arm symmetry by period, brightness, product, era), on design stars; (2) replay at least one rival published TESS circumbinary search method (mono-cbp, Oddo et al., Planet Hunters style, or another) on safe stars and compare it with Petrova.
- Replay any published circumbinary planet or candidate system that is not fenced, beyond TOI-1338 and TIC 172900988.
- Optional, your call: Claude's commits from 1 to 4 am on 3 Dec (T174 training cards, scorer fixes FIX 102 to 104, T183 rules), the T174 blind-test code and deck, your own past passes. Codex's latest work is on an unpushed branch, so you will not see it.

## The only rules
- **Light:** only the 704 design stars (`design_seen == 1`), published systems, and synthetic light. Check every star against FENCE A (all `list == g1`, 549) and FENCE B (`design_seen == 0` of G2/G3, 803) by TIC, 3 arcsec position and Gaia id before fetching, as in pass 8. TIC 1883519478 counts as fenced (your FIX 108 catch). For the 40 published-detached new hosts: timestamps and eclipse windows only, for timing work, never their out-of-eclipse light.
- **If you find a dip that could be a planet:** dig into it yourself with any checks you like, within the light rule. It stays a private lead in your file, labelled "not checked by the second key", never a claim.
- Never open `data/t174/key.json` (it does not exist in the public repo; never try to rebuild it), secrets or private notes. You post, email, file and contact nothing. Read-only on the repo.
- **If you find a bug:** give a proposed patch (a diff) plus a test that fails on today's code; Claude applies it after checking.
- Label findings CONFIRMED / LIKELY / UNCERTAIN / NOT TESTED with links; say what you read and ran. Every idea gets an expected number of real planets gained, its assumptions, and the cheapest test that could kill it.

## Output
One markdown file: a plain verdict line; a **timestamped work log** (start time, what you ran when, end time); your best finding in depth; everything else worth filing; your proposal for **your own next pass**; a short "Basically". Technical writing is fine; Claude explains it to Ahmed.
