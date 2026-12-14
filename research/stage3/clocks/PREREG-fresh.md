# Clock builder v1: fresh 30-star test, MASK gate (preregistered by Claude, 14 Dec 2026, 2:10 pm, before any fresh light is downloaded)

Ahmed's decision, 14 Dec 2026, 2:00 pm (question round): "Mask test (Recommended)". This replaces the timing gate for the FRESH test only; the v0 and v1 design-gate verdicts (FAILED 14/20 and 17/20) stand as filed.
Stars: data/clocks/fresh/selection.csv (30 TTC table-3 binaries, P 5 to 40 d, Tmag < 13, not in any targets list, not fence B, not the fenced star, not Donnie's post-G1 hosts or reserve; order sha256; held-out sector = latest sector with a predicted primary). Chosen 13 Dec from metadata only.
Protocol (fresh_run.py):
1. Download every listed sector EXCEPT the held-out one (best product SPOC 2-min > TESS-SPOC > QLP) into data/clocks/fresh/lc/<tic>/.
2. predict: clockbuild1.build on all training sectors with the TTC prior (P, T0, wp = dur_h/24; no secondary prior). Clock used = builder clock if status OK, else the TTC catalogue clock (eT0 = eP = 0). For each predicted primary in the held-out sector's time range (from the MAST product list): predicted time and mask half-width = petrova_mask PADF x wp/2 + 3 sqrt(eT0^2 + (n eP)^2). Write predictions.csv, its sha256 into PREDICTIONS-HASH.txt, and commit BEFORE step 3.
3. Download held-out sectors; time held-out primaries around the prediction (same timer as the design runs).
4. A star PASSES if its median held-out primary is FULLY masked: |measured - predicted| + wp/2 <= half-width (wp = width of the clock used). No measured primary in the held-out sector = "UNTESTABLE" (excluded from both numerator and denominator, reported). Builder refusal falls back to the catalogue clock and is scored like any other star.
**Gate: at least 90% of testable stars pass (for 30 testable: 27).** Also reported, not gating: the same rule for the catalogue clock on every star; centre-inside rate; median |error|.
If it passes: the builder (with catalogue fallback) is accepted for Census masks and becomes a Petrova 1.1 input, subject to the raw-light bench (Codex). If it fails: diagnosis only, no rerun on these 30.
