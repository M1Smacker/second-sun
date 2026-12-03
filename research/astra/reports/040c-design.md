# 040c choosing-only definitions, written before new prices

Tree node 1.6. No confirmation seed will be opened or drawn.

- Official new-event rule remains 033's product-independent any-match rule.
  Diagnostic: maximum one-to-one cardinality within campaign, star, sector and
  arm, then minimum total time distance. Never use product as a matching key.
- Official planet scores retain the historical reduced before context. Beside
  them, score the same after events against a before context containing the
  entire own star plus the same neighbouring camera/sector context. Report
  changed outcomes in every period bin and arm; do not rewrite old verdicts.
- Step 2: all eight ramp/gap/eclipse release subsets, with D2's four-source cap,
  at box thresholds 7 and 6. Preserve uncapped identity columns. Header-radius
  C3 is a separate historical control, not interchangeable with this cap.
- Step 3: use one fixed event-local hold, identical on both arms. The catalogue
  is timing-uncertain if its existing three-sigma propagated timing error
  exceeds its full primary eclipse width at the event. The event interval must
  reach within one full measured width of the primary or a measured secondary,
  using the saved sector offset. Missing timing errors, offset or widths do not
  invent evidence. Test R2+M2 (X1) and DS+M2 (F1), plus no-M2 controls. No scan of
  widths or uncertainty cutoffs after seeing prices.
- Step 4a: change secondary C5 and overlap checks to the catalogue phase and
  measured widths on catalogue-matched systems only. Preserve Stage 3's primary
  epoch/period. The frozen mask already uses catalogue secondary phase when
  phase and width exist; verify that fact in the copy before calling this a
  mask improvement. Saved detections cannot estimate new masked-out detections.
- Step 4b: saved-event ceiling from any existing product, by fixed detected
  duration bands below 6 hours, 6 to below 9 hours, and 9 hours or more. Preserve
  baseline primary-product catches. This is an oracle ceiling, not a selected
  product rule or a passing alarm verdict; duplicate product events can remain.
- Step 4c: the ceiling from releasing the step hold, keeping every other C3
  guard and the four-source cap. It prices what a better step test could recover;
  it does not claim that a model comparison has been implemented or validated.
- All new gains are paired against B and also against the C3 four-source stack,
  so already-recovered planets count as zero additional gain. Report losses too.
- Uncertainty: 5,000 whole-host resamples with numerical seed 40. This is not a
  new planet draw. Five period bins retain equal weight, and all 704 design
  hosts, including zero-alarm hosts, enter alarm resampling.

Implementation: `040c_matching.py`, `040c_rules.py`, `040c_score.py` and
`040c_background.py`, all under `research/astra/scripts/`. All data writes are
under `data/astra/040c/`; original scripts and frozen files remain unchanged.

Expected runtime for the first four background rescores: conservatively
20 minutes from the launch clock reading 2026-12-03 00:47:28 Kuwait, about 01:07.
This estimate is unmeasured. No healthy-run log polling is needed.
