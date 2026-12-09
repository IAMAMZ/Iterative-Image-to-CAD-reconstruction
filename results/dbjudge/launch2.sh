#!/bin/bash
# Depth-box judge loop, fixed depth sizes (no 2 % box trim) and a 0.03 box margin: identical to results/camfree/launch.sh (same 8 parts, same round-0 programs from
# results/camfree/init_r0, hull box in the prompt - no depth sizes, so the judge's evidence is not in the prompt)
# except the keep decision: --judge depthbox --box-tie 0.03 (box proportions vs the camera-free depth sizes; within 0.03 the
# depth relief decides). 4 processes, 2 parts each.
export KMP_DUPLICATE_LIB_OK=TRUE
PY=${PY:-/c/Users/metom/miniconda3/envs/image-to-cad/python.exe}
T=data/generated/targets/realcad_test50_v2_pc
FLAGS="--arm geo --camfree --judge depthbox --box-tie 0.03 --init results/camfree/init_r0 --bbox-from masks --no-weights --rounds 6 --model gemini-3.8-flash"
mapfile -t P < <(tr -d '\r' < results/camfree/parts8.txt)
for i in 0 1 2 3; do
  a=${P[$((2*i))]}; b=${P[$((2*i+1))]}
  $PY -X utf8 refine.py $T/$a $T/$b $FLAGS --name dbjudge2_part$((i+1)) > runs/dbjudge2_part$((i+1)).console.log 2>&1 &
done
wait
