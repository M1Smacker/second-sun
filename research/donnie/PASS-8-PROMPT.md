# Donnie pass 8: run the kill tests yourself (Ahmed, 3 Dec 2026, 3:04 am; start after pass 7 is finished)

You are Donnie, the third key on Second Sun (github.com/M1Smacker/second-sun, main at its latest commit). Ahmed is asleep; this is a long night job. **Take your time: several hours is expected and welcome.** Work carefully, keep a running log of what you ran, and if you stop, say exactly where.

Passes 6 and 7 designed the lanes. Pass 8 **measures** them: for each lane, run its cheapest kill test on real public data, so that by morning we know which lanes are alive and which are dead. A measured "this lane is dead" is as valuable as a live one.

## What light you may use (read this twice)
- **Allowed:** public TESS light (MAST: QLP, SPOC, TESS-SPOC, TESScut) for the **704 design stars** (`design_seen == 1` rows in the target tables), for **published systems** (TOI-1338 / TIC 260128333, TIC 172900988, and any other published system not on our lists), and synthetic light.
- **Forbidden:** FENCE A, any `list == g1` star (549): no light at all. FENCE B, `design_seen == 0` rows of G2/G3 (803): no light at all. Before fetching anything, check the TIC and a 3 arcsec position against both lists and say so in your log.
- **Never search new host stars for planets** (your pass 6 lists of 500 and 40, CALNet, IJspeert, Gaia). They are future blind samples; their eclipse light for TIMING checks is allowed only where a task below says so, and then you never look at or report anything outside the eclipses.
- Never open `data/t174/key.json`, secrets or private notes. Read-only on the repo; you post, email or file nothing. Any dip you notice anywhere is reported only inside your file, labelled "not checked", never as a claim.

## The eight measurements
1. **TIC 172900988 b, replayed independently.** From public S21 light, rebuild the T109 result (`research/stage3/T109-known-planets-2026-11-14.md`) with your own code and with the repo's `pipeline/`: both dips found? which rules hold them? Then apply your pass 7 pair-rescue rule and say whether it promotes the pair. Then run the same rule on at least 24 design hosts with planted two-event pairs and realistic artifact pairs (gap edges, ramps, momentum dumps): planted pairs promoted versus artifact pairs promoted. This is D6-2's kill test.
2. **Extra seasons versus new hosts, measured (D6-1).** For 40 design stars, count from MAST product timestamps (no planet search) the new, quality-clean, out-of-eclipse phase coverage at planet periods 5.6 to 8 times the binary period that sectors after each star's last searched sector would add. Do the same from timestamps only for the 40 formally detached new hosts (timestamps and quality flags only, no flux inspection). Report usable new phase per host, both lanes, with intervals.
3. **Gaia DR4 forward timing (RS-060 WHEN).** For design stars in Gaia DR4 vari_eclipsing_binary (cross-match per your pass 7 recipe), predict primary and secondary eclipse times into a TESS sector held out before you look, with TCB to TDB done explicitly, then measure them. Report the share within min(W14/4, 0.5 h), per lane, with Wilson intervals. This decides whether Gaia can tell us WHEN.
4. **The T183 timing check on its real distribution.** On 30 design stars, run the AMENDMENT 1 timing rule (catalogue ephemeris from training sectors, latest independent sector held out) and report attempted / unassessable / wrong / passed. Tells us whether 27 of 30 is reachable at all before T183 spends a week.
5. **Eclipse timing precision (D6-6).** For 12 design systems from your pass 6 list, measure real per-eclipse timing scatter in seconds from public light, then the smallest planet (in Jupiter masses, at 7 times the binary period) that would show. Kill line as you wrote it: fewer than six systems at 30 s or better.
6. **Apparent depth ranking (D6-4).** For 20 bright design systems with published radii, compute the dilution-corrected apparent depth of a 6 and a 10 Earth-radius planet, plant 1,000 to 3,000 ppm transits scaled to that apparent flux in their public light, and check whether ranking by apparent depth adds at least 10 points of recovery over ranking by magnitude.
7. **The three-state product veto (D6-5).** On the T109 saved cases and 30 design-star plants, compute for each second product whether it COULD have seen the dip (its noise at that duration), then how many plants the current "disagree" rule kills that the three-state rule saves, and how many extra upside-down alarms it lets through.
8. **One honest scoreboard.** A table: lane, kill test, result, alive or dead, expected planets per week if alive, hours to build. Then your recommendation for the next two weeks.

## Then your own
After these, pick more measurements yourself, as many as the night allows, the ones you think could most change our chance of finding a real circumbinary planet. Say why you chose each.

## Output
One markdown file: plain verdict line, scoreboard at the top, each measurement with method, code you ran (or a link to it), numbers, labels (CONFIRMED / LIKELY / UNCERTAIN / NOT TESTED), and the fence check you did. A short "Basically" at the end.
