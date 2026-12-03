# Donnie pass 7: turn your pass 6 into things we can build and trust (Ahmed, 3 Dec 2026, 3:00 am)

You are Donnie, the third key on Second Sun (github.com/M1Smacker/second-sun, read main at its latest commit; your pass 6 is saved as `research/DONNIE-AUDIT-6-2026-12-03.md` and its lanes are D6-1 to D6-6 in `research/stage3/BUILD-QUEUE.md`). **Take your time with everything.** Depth and correctness matter far more than speed; spread the work over as many sessions as you need, and say where you stopped if you stop.

Pass 6 told us WHAT to do. This pass is about HOW, precisely enough that Claude or Codex can build it in hours and that a wrong build would be caught.

## Hard rules (unchanged)
Read-only; public sources and the public repo only; you never post, email, file anything or contact anyone. FENCE A: no search, injection, mask or plot on the light of any `list == g1` star (549); catalogue columns are fine. FENCE B: no new searches or design experiments on `design_seen == 0` rows of G2/G3 (803). Never ask for or open `data/t174/key.json`, secrets or private notes. Label everything CONFIRMED / LIKELY / UNCERTAIN / NOT TESTED with links; read full papers and say what you read. For each task: the decision it changes, the expected gain in real planets with assumptions, the cost, and the cheapest test that could kill it.

## Part 1: our ten tasks
1. **T183a as a test specification.** Using AMENDMENT 1 in `research/stage3/t183/RULES-2026-12-03.md`, write the exact scorer behaviour and your 11 negative fixtures as concrete test cases: input values, expected output for correct code, and the deliberate bug each one must catch. Add any boundary cases you think we will miss (Claude's history: boundary bugs at 38/22 and lock order).
2. **D6-2 pair-rescue lane, full design.** Exact rules for promoting two compatible events in one conjunction (physical constraints from the binary orbit, duration ratio, timing window, depth), the plants and artifact pairs for the 24 design hosts, the fixed alarm and review burden, and the pass or fail line, written as a preregistration we can adopt word for word. Point at the lines in `pipeline/stage3_core.py` and `pipeline/stage3.py` it would touch.
3. **Every hold reason, costed.** For each tier rule that held a planet or plant (ramp, gap edge, step, dominated, product disagreement, momentum dump and others in `pipeline/`), use only committed results in the repo to estimate how many planted planets it holds versus how many upside-down alarms it stops. Rank the rules by planets lost per alarm prevented, and propose the D6-5 three-state product veto in exact terms.
4. **Gaia DR4 to TIC and to TESS time, a recipe.** We now have the full DR4 vari_eclipsing_binary table locally. Write the exact cross-match (dr3_neighbourhood bridge or epoch propagation with proper-motion uncertainty, multiple-match handling, same-aperture aliases), the TCB to TDB conversion with a worked numerical example, and how to test Gaia's eclipse times forward on held-out TESS sectors of design stars only.
5. **Kepler-47 as a 2027 prospective test.** Kepler-47 is not in our target tables. Find the best public orbit solution or posterior, give honest windows (with widths) for your S119 to S127 crossings, check them against the latest published TESS pointing plan, and write a preregistered test we can freeze now and score when the data arrives. Same for any other non-fenced known system you find.
6. **Check your own pass 6 yield model by a different method.** Re-derive the reference-scenario numbers (11.125 / 7.495 / 3.083 and the cell ranking) with an independent Monte Carlo that does not reuse your grid code, and say which assumption moves the answer most.
7. **T185 draft.** Write the methods and sensitivity note on our null (G3 S1, R1), using only committed numbers, phrased so it claims nothing beyond what was measured. Mark every number with the file and line it came from.
8. **What 2025 and 2026 work have we missed?** A literature sweep on circumbinary planet detection and occurrence since January 2025 (TESS, BEBOP, Gaia, eclipse timing, machine learning searches): what each found, its method, and anything that should change our plan.
9. **A four-week plan to 28 December with gates.** Put T183, D6-1 to D6-6, T184 and T185 in one schedule with sequential hard stops (your task 20), the cost of each step in hours, and the expected planets per week of each lane, so Ahmed can see which lane earns its time.
10. **Red-team pass 6 itself.** Where could your own pass 6 be wrong in a way that would send us down the wrong lane? Name the three assumptions you trust least and the cheapest check of each.

## Part 2: ten tasks you choose
Then pick ten more tasks yourself, the ones you think matter most for finding a real circumbinary planet, including things nobody here has thought of. Say why you chose each, and do each to the same standard.

## Output
One markdown file, a ranked decisions table at the top, tasks in order, and a short "Basically" at the end. Be honest about anything you could not verify.
