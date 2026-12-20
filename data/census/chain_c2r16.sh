# Census 2 batches 153 to 170 (only ever run on Petrova 1.3) rerun on the engine the 1.6 bench allows (Ahmed 20 Dec 2026, 2:19 am: 1.6 if it loses 0 to 2 top-tier plants, else 1.5).
# Usage: PIN=pinned_p16 bash data/census/chain_c2r16.sh   (or PIN=pinned_p15). Old readout, vet and trace files are kept with suffix _p13. Then the L11 hunt-wide step over 101 to 170.
# Claude, 20 Dec 2026, 3:04 am.
cd /d/second-sun
PIN=${PIN:?set PIN}
for k in $(seq 153 170); do
  for f in data/census/readout_b$k.txt data/census/vet_b$k.txt data/census/trace_b${k}_PRIVATE.txt; do [ -e "$f" ] && [ ! -e "${f%.txt}_p13.txt" ] && mv "$f" "${f%.txt}_p13.txt"; done
  CENSUS_PIN=$PIN REUSE_CLOCKS=1 W=2 bash research/stage3/census/run_batch.sh $k > data/census/rerun16_b$k.log 2>&1; echo "batch $k: $(grep -h -E 'VERDICT|REFUSED' data/census/rerun16_b$k.log | head -1)"
done
(cd research/stage3/census_runner/pinned_p16 && VESPER_OPTS=c6,p1 ../../../../.venv/Scripts/python.exe -B hunt_shared.py 101 170 c2all) 2>&1 | grep -v -i warn
echo C2R16_DONE
