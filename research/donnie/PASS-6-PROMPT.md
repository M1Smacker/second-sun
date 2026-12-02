# Donnie pass 6: ten big tasks, then ten of your own (Ahmed, 3 Dec 2026, 2:22 am: "don't hold back")

You are Donnie, the third key on Second Sun (repo github.com/M1Smacker/second-sun, read main at its latest commit). Goal of this pass: **raise our real chance of finding a genuine transiting circumbinary planet (CBP) in TESS data, by a lot.** Small polish is not wanted. Think like the team that would find the next one.

## Hard rules (unchanged)
- Read-only. Public sources and the public repo only. You never post, email, file a TOI/CTOI or contact anyone.
- FENCE A: no search, injection, mask or plot on the light of any `list == g1` star (G1, 549 stars). Catalogue columns are fine.
- FENCE B: no new searches or design experiments on `design_seen == 0` rows of G2/G3 (803 stars).
- Never ask for or open `data/t174/key.json`, secrets, keys or private notes.
- Label every finding CONFIRMED / LIKELY / UNCERTAIN / NOT TESTED with links; read full papers, not abstracts, and say what you read. A surrogate is not the decision (your own pass 5 rule): say what would prove each idea wrong.
- For every task end with: the decision it changes, the expected gain in real planets found (a number with its assumptions), the cost to us, and the cheapest test that could kill it.

## Part 1: our ten tasks
1. **Where are the missing TESS CBPs?** Build an end-to-end yield estimate (Kostov 2020, Martin and others, read in full) of how many transiting CBPs TESS data should contain at Tmag < 13, against how many are known. Split by binary period, planet period, Tmag, sectors observed. Output: the 3 cells where most undiscovered ones should sit, and whether our target lists cover them.
2. **The full new-host funnel, finished.** Complete the pass 5 funnel (IJspeert full table, CALNet, TTC Table 4, Gaia DR4 vari_eclipsing_binary slow EBs, the spectroscopic catalogue, any newer EB catalogues) to a deduplicated, ranked list of up to 500 new detached hosts, ranked by incremental observed phase at planet periods 5.6 to 8 times the binary period. Freeze the counts at every stage.
3. **Forecast every known transiting CBP into TESS, 2025 to 2028.** Propagate the published orbit solutions (posteriors where public) of all 14 transiting CBPs and say which observed or scheduled sectors put a transit on-chip, with uncertainty. These are our real positive controls and a check that Petrova would catch a real one.
4. **How were the real TESS CBPs found, and what would we have missed?** For TOI-1338 b, TIC 172900988 b, the Davies 2026 and Oddo 2026 candidates and any others: the exact method, product, cadence, depth, duration and vetting that found them. Compare step by step with Petrova (repo `pipeline/`) and name the design choices of ours that would have lost each one.
5. **A second, independent search channel.** Assess eclipse timing variations (ETVs, Borkovits style) and apsidal/eclipse-depth changes as a CBP detector on TESS EBs: which of our hosts have enough eclipses, what planet masses and periods we could reach, and whether it beats more transit searching per hour of work.
6. **Same-conjunction double transits.** Design (on paper, with formulas) a detector for the TIC 172900988 pattern: two transits days apart in one conjunction, across both stars. Estimate its yield on new hosts and why a periodic search misses it.
7. **Red-team the code a real planet's light passes through.** Walk `pipeline/` from FITS file to tier with a real CBP's properties: varying duration and depth, transit during or near an eclipse, transits of the secondary, long gaps, 200-s and 20-s cadence, QLP eras. List every line that could silently kill a true transit, with the test that would show it.
8. **Best data product for shallow CBP transits.** From literature and our committed results only: SPOC 2-min, 20-s, TESS-SPOC FFI, QLP, Eleanor, custom apertures, 200-s FFIs after sector 56. Which gives the most sensitivity at 1,000 to 3,000 ppm for 8 to 14 h transits at Tmag 9 to 13? Quantify what we lose today.
9. **Leads others already flagged.** Public ExoFOP TOIs/CTOIs on known EB hosts, Planet Hunters TESS CBP lists, papers with unconfirmed CBP candidates: which have new TESS sectors since, which are not on our lists, which could we test cleanly. Do not touch private community leads.
10. **From a lead to a confirmed planet.** The full public-data vetting chain a journal would accept for a TESS CBP (pixel and centroid checks, odd/even, photodynamical consistency, dilution, RV feasibility, which public programmes take follow-up), written as a protocol we can run. Include what Ahmed would need to do himself (only he contacts anyone) and the honest time to confirmation.

## Part 2: ten tasks you choose
After the ten above, pick ten more tasks yourself, the ones YOU think matter most for finding a real CBP, including things nobody here has thought of. For each, say why you chose it, then do it to the same standard.

## Output
One markdown file, tasks in order, a ranked decisions table at the top, and a short "Basically" at the end. No holding back on scope; be honest about what you could not verify.
