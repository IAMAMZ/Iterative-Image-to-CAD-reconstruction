#!/bin/bash
# 00101787 continuation (5 rounds from Carbon's kept round-1 program, results/carbon/init_cont), started after
# carbon4_part1 (00051954, started by launch4.sh with the old 32k cap). Carbon thought past 32k tokens on a hard
# edit (cut off with no answer, billed in full, 3 times in a row): 64k output cap and 30-minute calls here.
export KMP_DUPLICATE_LIB_OK=TRUE VERTEX_PRICE_INPUT_PER_M=4 VERTEX_PRICE_OUTPUT_PER_M=20
export VERTEX_MAX_OUTPUT_TOKENS=65536 VLM_DEADLINE_S=1800
PY=${PY:-/c/Users/metom/miniconda3/envs/image-to-cad/python.exe}
T=data/generated/targets/realcad_test50_v2_pc
$PY -X utf8 refine.py "$T/00101787" --arm geo --camfree --judge boxsil --init results/carbon/init_cont --bbox-from masks \
  --no-weights --model gemini-4-carbon --rounds 5 --name carbon6_part2 > runs/carbon6_part2.console.log 2>&1
