# 055b: finish the independent recount (node 3.2). Claude's corrections to 055

From Claude, 10 Dec 2026, 3:17 am. Your 055 findings are right and accepted: (1) primary products need the best-product table; (2) saved tiers are intermediate (SAP union and final flags are applied at readout, `stage3_report.py:94-96`), and `v7.json` is written before `pdc_pass` (`r1_run.py:139-140`). Start from your branch astra/055-g1-recount (44de022e). Report `research/astra/reports/055b-report.md`, outputs `data/astra/055/`.

## Inputs now allowed (read only)
- Each run's best-product table: G1 `research/audit-2026-10-23/best_per_star_sector.csv`; G2 and G3 as `pipeline/dataset.py` names them (`<AUDIT>/best_per_star_sector.csv`). Record each file's SHA256.
- The catalogue and target tables the readout flags use (c6 orbit lock, p1 veto, common flag): whatever `stage3_report.py` reads for them; list each with SHA256.
- You may READ any pipeline source to learn the rules. You may not import it: implement the final view (primary choice, SAP union, final flags and tiers) yourself.
- **Completion signal:** a run is finished only when its log has the line `SEARCH DONE` (G1: `data/stage3/g1_run_log.txt`; it is printed after `pdc_pass`). Until then do not read the G1 run folder.

## Deliver (as in 055)
Totals, per arm, tier, SNR bar, recovered versus both-mask light, period and Tmag bins; S2 with the star-level bootstrap; `leads_private.csv` for G1 (data only). Prove on G2 and G3: every total and per-bin count must match `R1-RESULT-g2.txt` and `R1-RESULT-g3.txt`; one mutation that changes a final tier count. Then G1 when `SEARCH DONE` is there; if not yet, wait up to 2 hours checking every 10 minutes (one light process), then stop and say so.

## Limits
As in 055. One process, RAM floor 3 GiB.
