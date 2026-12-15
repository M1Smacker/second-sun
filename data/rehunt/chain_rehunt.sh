# Re-hunt of seen G2+G3 (686 stars, 14 sets) on Census Petrova 1.1; waits for the Census chains; 6 workers
true
PY=.venv/Scripts/python.exe
echo "$(date '+%Y-%m-%d %H:%M') Re-hunt of 686 seen G2+G3 binaries on Census Petrova 1.1, 14 sets (Claude)" >> research/jobs.md
for k in $(seq 1 14); do
  S=c_rehunt$k
  [ -n "$(ls data/rehunt/r$k/lc 2>/dev/null)" ] || $PY research/stage3/census_runner/prep_set.py $S bylist data/rehunt/clocks_r$k.csv > data/rehunt/prep_r$k.log 2>&1
  $PY research/stage3/census_runner/run_set.py $S 6 > data/rehunt/run_r$k.log 2>&1
  $PY research/stage3/census_runner/check_run.py $(ls -d data/rehunt/r$k/runs/${S}_pinned_*) data/rehunt/r$k/audit/best_per_star_sector.csv | tail -1
  (cd research/stage3/census_runner/pinned_p11 && SS_SET=$S VESPER_OPTS=c6,p1 ../../../../$PY -W ignore ../../census/readout.py) > data/rehunt/readout_r$k.txt 2>&1
  echo "set $k: $(head -1 data/rehunt/readout_r$k.txt)"
done
