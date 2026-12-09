#!/bin/bash
# Carbon, one part at a time, no retries of any kind (VERTEX_NO_RETRY=1, --repairs 0: a failed or cut-off call is
# billed and a re-send usually fails the same way), 64k output cap, 30-minute calls.
# 00101787: 5 rounds from Carbon's kept round 1 (0.922). 00051954: 3 rounds from Carbon's kept round 2 (0.891,
# runs/2026-12-04_carbon4_part1). Starting programs in results/carbon/init_cont2. A watcher creates
# results/carbon/STOP (and kills the run) if a call thinks up to the 64k cap without answering.
export KMP_DUPLICATE_LIB_OK=TRUE VERTEX_PRICE_INPUT_PER_M=4 VERTEX_PRICE_OUTPUT_PER_M=20
export VERTEX_MAX_OUTPUT_TOKENS=65536 VLM_DEADLINE_S=1800 VERTEX_NO_RETRY=1
PY=${PY:-/c/Users/metom/miniconda3/envs/image-to-cad/python.exe}
T=data/generated/targets/realcad_test50_v2_pc
FLAGS="--arm geo --camfree --judge boxsil --init results/carbon/init_cont2 --bbox-from masks --no-weights --repairs 0 --model gemini-4-carbon"
[ -f results/carbon/STOP ] || $PY -X utf8 refine.py "$T/00101787" $FLAGS --rounds 5 --name carbon7_part2 > runs/carbon7_part2.console.log 2>&1
[ -f results/carbon/STOP ] || $PY -X utf8 refine.py "$T/00051954" $FLAGS --rounds 3 --name carbon7_part1 > runs/carbon7_part1.console.log 2>&1
