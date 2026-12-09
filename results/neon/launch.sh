#!/bin/bash
# Gemini 4 Neon as the editing model: boxsil loop (as results/boxsil/launch.sh), same Flash one-shot starts,
# 6 rounds, on the 2 Carbon test parts. One process, parts one after the other (Neon is heavily rate-limited).
export KMP_DUPLICATE_LIB_OK=TRUE VERTEX_PRICE_INPUT_PER_M=3 VERTEX_PRICE_OUTPUT_PER_M=15
PY=${PY:-/c/Users/metom/miniconda3/envs/image-to-cad/python.exe}
T=data/generated/targets/realcad_test50_v2_pc
$PY -X utf8 refine.py "$T/00101787" "$T/00051954" --arm geo --camfree --judge boxsil --init results/boxsil/init49 \
  --bbox-from masks --no-weights --rounds 6 --model gemini-4-neon --name neon > runs/neon.console.log 2>&1
