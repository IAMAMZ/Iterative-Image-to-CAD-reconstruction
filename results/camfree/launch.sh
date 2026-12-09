#!/bin/bash
# Camera-free loop on the v2 picked-camera targets: same 8 parts, Gemini's round-0 programs from init_r0/
# (launch_init.sh). --camfree: per-view free poses for what Gemini sees and for the keep decision,
# silhouettes only, no mask fit, text feedback. 4 processes, 2 parts each.
export KMP_DUPLICATE_LIB_OK=TRUE
PY=${PY:-python}
T=data/generated/targets/realcad_test50_v2_pc
FLAGS="--arm geo --camfree --init results/camfree/init_r0 --bbox-from masks --no-weights --rounds 6 --model gemini-3.8-flash"
mapfile -t P < <(tr -d '\r' < results/camfree/parts8.txt)
for i in 0 1 2 3; do
  a=${P[$((2*i))]}; b=${P[$((2*i+1))]}
  $PY -X utf8 refine.py $T/$a $T/$b $FLAGS --name camfree_part$((i+1)) > runs/camfree_part$((i+1)).console.log 2>&1 &
done
wait
