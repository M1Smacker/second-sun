#!/bin/bash
# T173 real run, once (FAIR-RULES-2026-12-01.md). Each step starts only if the one before it succeeded; each real mode refuses to run twice.
cd /d/second-sun || exit 1
D=research/stage3/t173
export NUMBA_NUM_THREADS=2
PY=.venv/Scripts/python.exe
$PY -B -u -X utf8 $D/compare.py prep g2 && $PY -B -u -X utf8 $D/compare.py prep g3 &&
data/mono-cbp-venv/Scripts/python.exe -I -B -u -X utf8 $D/compare.py mono &&
$PY -B -X utf8 $D/compare.py report > $D/report.out.txt && echo "report saved" &&
$PY -B -X utf8 $D/recount.py real > $D/recount.out.txt; echo "chain ended with code $?, $(date '+%I:%M %p')"
