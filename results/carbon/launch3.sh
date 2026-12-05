#!/bin/bash
# One part at a time (2nd try). Continue the Carbon test after the 8-minute call timeouts (vlm.py deadline now 900 s). 00051954: fresh, from the
# Flash one-shot, 6 rounds. 00101787: from Carbon's kept round-1 program (aln 0.922; runs/2026-12-04_carbon_part2),
# the remaining 5 rounds. Starting programs in results/carbon/init_cont.
export KMP_DUPLICATE_LIB_OK=TRUE VERTEX_PRICE_INPUT_PER_M=4 VERTEX_PRICE_OUTPUT_PER_M=20
# Carbon thinks past 32k tokens on hard edits (cut off with no answer, billed in full): 64k cap, 30-min calls
export VERTEX_MAX_OUTPUT_TOKENS=65536 VLM_DEADLINE_S=1800
PY=${PY:-/c/Users/metom/miniconda3/envs/image-to-cad/python.exe}
T=data/generated/targets/realcad_test50_v2_pc
FLAGS="--arm geo --camfree --judge boxsil --init results/carbon/init_cont --bbox-from masks --no-weights --model gemini-4-carbon"
$PY -X utf8 refine.py "$T/00051954" $FLAGS --rounds 6 --name carbon3_part1 > runs/carbon3_part1.console.log 2>&1
$PY -X utf8 refine.py "$T/00101787" $FLAGS --rounds 5 --name carbon3_part2 > runs/carbon3_part2.console.log 2>&1
wait
