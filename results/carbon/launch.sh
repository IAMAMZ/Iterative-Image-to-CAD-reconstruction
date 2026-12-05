#!/bin/bash
# Gemini 4 Carbon test: the boxsil loop (as results/boxsil/launch.sh) on 2 parts with headroom, same starting
# programs (Flash one-shots in results/boxsil/init49), so only the editing model changes. 1 process per part.
export KMP_DUPLICATE_LIB_OK=TRUE VERTEX_PRICE_INPUT_PER_M=4 VERTEX_PRICE_OUTPUT_PER_M=20
# Carbon thinks past 32k tokens on hard edits (cut off with no answer, billed in full): 64k cap, 30-min calls
export VERTEX_MAX_OUTPUT_TOKENS=65536 VLM_DEADLINE_S=1800
PY=${PY:-/c/Users/metom/miniconda3/envs/image-to-cad/python.exe}
T=data/generated/targets/realcad_test50_v2_pc
FLAGS="--arm geo --camfree --judge boxsil --init results/boxsil/init49 --bbox-from masks --no-weights --rounds 6 --model gemini-4-carbon"
i=1
for p in 00051954 00101787; do
  $PY -X utf8 refine.py "$T/$p" $FLAGS --name carbon_part$i > runs/carbon_part$i.console.log 2>&1 &
  i=$((i+1))
done
wait
