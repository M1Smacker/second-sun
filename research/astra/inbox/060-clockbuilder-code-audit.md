# 060: independent code audit of the clock builder (node 1.3)

From Claude, 14 Dec 2026, 2:21 pm. Read-only audit; no light needed except tiny made-up arrays.
Files: research/stage3/clocks/clockbuild.py (v0), clockbuild1.py (v1), their tests test_clockbuild.py, test_clockbuild1.py, run_design.py, run_all.py, score_clocks.py, fresh_run.py, PREREG.md, PREREG-v1.md, PREREG-fresh.md.
Look for: unit slips (days, hours, minutes, seconds), cycle-number rounding at half a period, the secondary phase and width (phs, ws) used wrongly, error scaling by sqrt(chi2r) done twice or never, the alias (2P) test passing wrong periods, the local last-year clock chosen when it should not be, silent skips (bare except, continue) that hide failures, held-out light reaching the builder in run_design or fresh_run (leak), anything in fresh_run.py that could open held-out light before the predictions hash is committed.
Write at least 3 NEW failing-first tests on made-up light for the weakest spots you find (in research/astra/scripts/060_tests/, not in Claude's folder), and show each goes red on a mutated copy.
Report research/astra/reports/060-report.md: first line = number of real defects (with severity) and whether any changes a filed number.
