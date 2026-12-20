#!/bin/bash
# Census batch k end to end (lock: research/stage3/census/CENSUS-LOCK-2026-12-14.md). Stops at the first failure. Claude, 14 Dec 2026.
set -e
k=$1; cd /d/second-sun; [ -n "$CENSUS_LC" ] && export LCDIR="$CENSUS_LC"; export CENSUS_PIN=${CENSUS_PIN:-pinned_p13};  # Census Petrova 1.2 from batch 145 on (Ahmed, 17 Dec 2026, 3:14 am: switch anyway; T156 888 -> 886, both losses in the FIX 134 secondary mask)
 PY=.venv/Scripts/python.exe; S=c_census$k
DL=data/census/b$k/lc; [ -n "$CENSUS_LC" ] && DL="$(dirname "$CENSUS_LC")/batches/b$k/lc"   # FIX 152 (Codex 066 B2): Census 3 batch light on E: (hard links)
echo "{\"DATA\": \"$DL\", \"TARGETS\": \"data/census/b$k/chain_targets.csv\", \"AUDIT\": \"data/census/b$k/audit\", \"RUNS\": \"data/census/b$k/runs\", \"PREP\": \"data/census/b$k/prep\", \"TIC_LIST\": \"data/census/b$k/stars.csv\"}" > research/stage3/census_runner/sets/$S.json
$PY -W ignore research/stage3/census/fetch.py $k
[ -n "$REUSE_CLOCKS" ] && [ -s data/census/clocks_b$k.csv ] || $PY -W ignore research/stage3/census/clocks.py $k   # 18 Dec 2026: a Petrova rerun keeps the batch's clocks (REUSE_CLOCKS=1)
$PY research/stage3/census_runner/prep_set.py $S ${CENSUS_LC:-data/census/lc} data/census/clocks_b$k.csv   # 20 Dec 2026: CENSUS_LC; LCDIR follows it for lead checks
$PY research/stage3/census_runner/run_set.py $S ${W:-6}
$PY research/stage3/census_runner/check_run.py $(ls -d data/census/b$k/runs/${S}_pinned_${CENSUS_PIN#pinned_}_* 2>/dev/null | head -1 || true) data/census/b$k/audit/best_per_star_sector.csv || { echo "FIX 118 GUARD REFUSED"; exit 1; }
(cd research/stage3/census_runner/$CENSUS_PIN && SS_SET=$S VESPER_OPTS=c6,p1 ../../../../$PY -W ignore ../../census/readout.py) > data/census/readout_b$k.txt 2>&1
head -1 data/census/readout_b$k.txt
echo CENSUS_BATCH_${k}_DONE
# auto readout (15 Dec 2026, 5:31 am; Ahmed: results ready without Claude tokens): eclipse check both arms, trace every non-periodic real tier-1
(cd research/stage3/census_runner/$CENSUS_PIN && for A in real flip; do SS_SET=$S VESPER_OPTS=c6,p1 ../../../../$PY -W ignore ../../census/periodic_vet.py $k $A 2>&1 | grep "^{" | sed "s/^/$A /"; done) > data/census/vet_b$k.txt 2>&1 || true
$PY -c "
import pandas as pd, glob
for f in glob.glob('data/census/periodic_vet_b${k}_real*PRIVATE.csv'):
    d=pd.read_csv(f); [print(int(r.tic), r.center) for r in d[d.label.str.startswith('not periodic')].itertuples()]" 2>/dev/null | while read tic c; do echo "=== $tic $c"; $PY -W ignore research/stage3/census/lead_check.py $tic $c 2>&1 | grep -v -i warn | head -3; done > data/census/trace_b${k}_PRIVATE.txt 2>&1 || true
# auto survivor triage (15 Dec 2026, 2:25 pm; Ahmed: survivors checked; costs no Claude tokens): literature, published ephemerides, fold, eclipse-edge, picture sheet over all Census 2 batches so far
if [ ! -e data/census/triage.lock ]; then ( touch data/census/triage.lock; ( $PY research/stage3/census/survivors.py census > /dev/null 2>&1 && $PY -W ignore research/stage3/lead/lit_check.py data/survivors_census2_PRIVATE.csv data/survivors_census2_lit_PRIVATE.csv > data/census/lit_b$k.log 2>&1 && $PY -W ignore research/stage3/lead/ephem_match.py data/survivors_census2_PRIVATE.csv data/census2_ephem_PRIVATE.csv > /dev/null 2>&1 && SURV=survivors_census2 SURVOUT=census2 $PY -W ignore research/stage3/lead/survivor_fold.py > data/census/fold_b$k.txt 2>&1 && SURV=survivors_census2 SURVOUT=census2 $PY -W ignore research/stage3/lead/survivor_sheet.py > /dev/null 2>&1 ) || echo "triage step failed (b$k)" >> data/census/triage_errors.log; rm -f data/census/triage.lock ) > /dev/null 2>&1 & else echo "triage skipped (b$k): previous triage still running" >> data/census/triage_errors.log; fi   # 17 Dec 2026, 9:07 pm (Claude): triage in the background so slow catalogue servers never block the next batch (b152 waited 1.5 h); the lock stops two triages overlapping
