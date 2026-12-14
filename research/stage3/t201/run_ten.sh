#!/bin/bash
# T201 other ten, end to end under LOCK REVISION 1 (Claude, 14 Dec 2026). Stops at the first failure.
set -e
cd /d/second-sun; PY=.venv/Scripts/python.exe
$PY -W ignore research/stage3/t201/step3_select10.py
(cd research/stage3/clocks && FRESH=t201g ../../../$PY -W ignore fresh_run.py predict)
git add -f data/clocks/t201g/predictions.csv data/clocks/t201g/selection.csv research/stage3/clocks/PREDICTIONS-HASH-t201g.txt
git commit -q -m "T201 other ten: held-out predictions locked before timing

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
git push -q
(cd research/stage3/clocks && FRESH=t201g ../../../$PY -W ignore fresh_run.py measure)
(cd research/stage3/t201 && ../../../$PY -W ignore step4_clocks10.py)
$PY research/stage3/census_runner/prep_set.py c_t201b data/t201/lc data/t201/clocks_final_ten.csv
$PY research/stage3/census_runner/run_set.py c_t201b 4
$PY research/stage3/census_runner/check_run.py $(ls -d data/t201/chain_b/runs/c_t201b_pinned_* | head -1) data/t201/chain_b/audit/best_per_star_sector.csv || { echo "FIX 118 GUARD REFUSED"; exit 1; }
echo T201_TEN_DONE
