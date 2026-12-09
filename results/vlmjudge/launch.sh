#!/bin/bash
# VLM-judge loop (--arm premise: Gemini 3.8 Flash edits from the renders, and Gemini itself picks old vs new
# render against the photos) on the 49 test parts, from the SAME one-shots as the boxsil / depth-box runs
# (results/boxsil/init49), 6 rounds, so it compares directly with results/boxsil. 00020942 left out (as boxsil).
# Renders use the targets' own (consistency-picked, GT-free) cameras. 5 processes.
cd "$(dirname "$0")/../.."
export KMP_DUPLICATE_LIB_OK=TRUE VERTEX_PRICE_INPUT_PER_M=0.75 VERTEX_PRICE_OUTPUT_PER_M=3.75
PY=${PY:-/c/Users/metom/miniconda3/envs/image-to-cad/python.exe}
T=data/generated/targets/realcad_test50_v2_pc
FLAGS="--arm premise --init results/boxsil/init49 --bbox-from masks --no-weights --rounds 6 --model gemini-3.8-flash"
mapfile -t P < <(tr -d '\r' < results/vlmjudge/parts49.txt)
for c in 0 1 2 3 4; do
  args=(); for ((k=c; k<${#P[@]}; k+=5)); do args+=("$T/${P[$k]}"); done
  $PY -X utf8 refine.py "${args[@]}" $FLAGS --name vlmjudge_part$((c+1)) > runs/vlmjudge_part$((c+1)).console.log 2>&1 &
done
wait
echo "all done $(date +%T)"
